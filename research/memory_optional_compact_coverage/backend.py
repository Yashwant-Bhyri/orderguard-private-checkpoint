"""Private isolated local worker: exact old rubric, compact reply syntax."""
import json
import os
import sys

from ..memory_optional_action_fit import action_fit as verbose
from ..memory_optional_action_fit import backend as old_backend
from ..memory_optional_context import router as r
from ..memory_optional_local_ranking import backend as local
from ..memory_optional_local_ranking import ranking as native
from . import coverage as c


SHARED, SEPARATOR, _ = old_backend.SYSTEM.partition("List every candidate in reviews once. ")
if not SEPARATOR:
    raise RuntimeError("previously pinned semantic rubric boundary changed")
SYSTEM = SHARED + (
    "Use compact response version v=1. The eligibility object must contain every exact candidate ID once as a key, "
    "and no other keys. Each value is a three-character code: first letter D=direct, T=transfer, N=none, "
    "U=uncertain; second digit 1=true, 0=false for support; third digit 1=true, 0=false for effect. "
    "Return ranked_ids with exactly the IDs coded D11 or T11, most useful first. "
    "If nothing satisfies all gates, an empty ranked_ids list is the right answer. "
    "Return only the requested JSON, no prose."
)


def response_schema(ids):
    keys = {key: {"type": "string", "enum": list(c.CODES)} for key in ids}
    return {"type": "object", "properties": {
        "v": {"type": "integer", "enum": [c.VERSION]},
        "eligibility": {"type": "object", "properties": keys, "required": ids, "additionalProperties": False},
        "ranked_ids": {"type": "array", "items": {"type": "string", "enum": ids},
                       "maxItems": len(ids), "uniqueItems": True},
    }, "required": ["v", "eligibility", "ranked_ids"], "additionalProperties": False}


def chat_request(model, cards):
    # Retain the native model, input data, seed, context and token budget.
    body = old_backend.chat_request(model, cards)
    body["messages"][0] = {"role": "system", "content": SYSTEM}
    body["format"] = response_schema([item["id"] for item in cards["candidates"]])
    return body


def review(model, cards):
    verified = False
    try:
        if not local.verify_local(model):
            return local._report("MODEL_UNVERIFIED")
        verified = True
        response = local.fetch(model.port, "POST", "/api/chat", chat_request(model, cards),
                               timeout=model.timeout_seconds)
    except local.HTTP_ERRORS:
        return local._report("BACKEND_UNREACHABLE", verified)
    if (response is None or response.get("model") != model.name or response.get("done") is not True
            or response.get("done_reason") != "stop"):
        return local._report("INVALID_REPLY", True)
    msg = response.get("message")
    if (type(msg) is not dict or msg.get("role") != "assistant" or type(msg.get("content")) is not str
            or set(msg) - {"role", "content", "thinking"}
            or len(msg["content"].encode("utf-8")) > verbose.MAX_REVIEW):
        return local._report("INVALID_REPLY", True)
    return local._report("REPLY", True, msg["content"])


def main():
    try:
        wire = sys.stdin.buffer.read(8193)
        if not 0 < len(wire) <= 8192:
            raise r.Refused("bounded request required")
        payload = json.loads(wire.decode("utf-8"), object_pairs_hook=r._pairs)
        r._fields(payload, "model cards")
        model = native.model_config(payload["model"])
        if (os.environ.get("OG_OPTIONAL_RANKING_ISOLATED") != "1"
                or os.environ.get("OG_LOCAL_RANK_PORT") != str(model.port)
                or os.environ.get("OG_LOCAL_RANK_MODEL") != model.name):
            raise r.Refused("isolated fixture context required")
        cards = payload["cards"]
        r._fields(cards, "need candidates")
        r._text(cards["need"], 1024)
        if len(r.raw_json(cards)) > native.MAX_INPUT:
            raise r.Refused("card request too large")
        seen = set()
        for item in r._list(cards["candidates"], native.MAX_CARDS, 1):
            r._fields(item, "id topic summary")
            key = r._match(item["id"])
            if key in seen:
                raise r.Refused("duplicate request card")
            seen.add(key)
            r._text(item["topic"], 256)
            r._text(item["summary"], 1024)
        result = review(model, cards)
    except (ValueError, TypeError, KeyError, RecursionError):
        result = local._report("INVALID_INPUT")
    print(r.raw_json(result).decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
