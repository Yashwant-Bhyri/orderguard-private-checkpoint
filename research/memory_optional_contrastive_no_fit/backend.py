"""Isolated local worker: unchanged compact syntax and contrastive rubric."""
import json
import os
import sys

from ..memory_optional_action_fit import action_fit as verbose
from ..memory_optional_compact_coverage import backend as baseline
from ..memory_optional_context import router as r
from ..memory_optional_local_ranking import backend as local
from ..memory_optional_local_ranking import ranking as native


# One predeclared difference. No case-specific examples or hidden gold labels.
NEXT_CHECK = (
    "For each card separately, compare a with-card and a without-card next check. First identify the next check "
    "or decision the need actually calls for, without using that card. Then ask whether keeping this card "
    "would concretely change what to test, what result to look for, the order of checks, or whether an "
    "evidence-based check has already been met under the same scope and authority. "
    "The card must itself supply the observation or transferable control that causes the difference. "
    "If both paths lead to the same check with no additional supported distinction, effect is false, "
    "even when the card repeats the topic or describes a plausible concern. If the difference depends "
    "on an invented step, missing evidence or expanded authority, do not count it. "
    "When no candidate changes or verifies a concrete next check, an empty list is correct. "
    "Do not output the check comparison or any explanation. "
)
SYSTEM = baseline.SHARED + NEXT_CHECK + baseline.SYSTEM[len(baseline.SHARED):]


def chat_request(model, cards):
    request = baseline.chat_request(model, cards)
    request["messages"][0] = {"role": "system", "content": SYSTEM}
    return request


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
