"""Read-only local witness. No gateway, feeds, prices, broker, service, or model."""
from __future__ import annotations

import json
from contextlib import ExitStack
from datetime import datetime, timezone
from pathlib import Path
from unittest.mock import patch

from orderguard_memory import Memory
from orderguard_trade import look

SOURCE = "paper-museum-archive"
SOURCE_TEXT = "The blue archive shelf is unavailable on Tuesday for inventory."
NOW = datetime(2026, 3, 17, 12, tzinfo=timezone.utc).timestamp()


def shadow(packet):
    """Scope format only; never classify the merits of a substantive explanation."""
    a = packet.get("answer")
    text = a.strip() if type(a) is str else ""
    kind, reason = "unclear_review", None
    if text.casefold() == "go":
        kind = "no_hold_suggested"
    elif text[:5].lower() == "stop:" and 0 < len(text[5:].strip()) <= 1000 and len(text.splitlines()) == 1:
        kind, reason = "hold_suggested", text[5:].strip()
    e = packet.get("citation_exposure", {})
    return {"outcome": kind, "reason_as_given": reason,
            "source_claims": packet.get("sources"), "source_list": e.get("source_list"),
            "source_exposures": [v.get("exposure") for v in e.get("claims", [])],
            "semantic_support": "not_assessed", "permission": "not_assessed"}


def witness():
    def refuse(*a, **kw):
        raise AssertionError("unexpected external or model path")
    db = Memory(); db.add(SOURCE, "2026-03-16T11:00:00Z", "archive", "museum desk", "Archive note", SOURCE_TEXT)
    original_answer = look.L.answer
    out = []
    with ExitStack() as guard:
        guard.callback(db.db.close)
        for path in ("socket.socket.connect", "httpx.post", "httpx.get", "httpx.Client.send"):
            guard.enter_context(patch(path, side_effect=refuse))
        for name, reply, sources in (
            ("canonical_no_objection", "go", []),
            ("explicit_advisory_objection", "stop: The shelf is unavailable on Tuesday.", [SOURCE]),
            ("same_wording_without_source_claim", "stop: The shelf is unavailable on Tuesday.", []),
            ("no_assessment", "indeterminate", []),
        ):
            call = []; packets = []
            def ask(prompt):
                call.append("ask")
                if len(call) == 1: return json.dumps({"open": SOURCE})
                if len(call) == 2:
                    assert SOURCE_TEXT in prompt
                    return json.dumps({"answer": reply, "sources": sources})
                raise AssertionError("unexpected librarian turn")
            def capture(*args, **kwargs):
                packet = original_answer(*args, **kwargs)
                packets.append(packet)
                return packet
            with patch.object(look.L, "answer", side_effect=capture):
                try:
                    v = look.Look(db, ask, news=None).check("Review the proposed museum shelving task for Tuesday.", NOW)
                    result = {"return": v, "exception": None}
                except RuntimeError as e:
                    result = {"return": None, "exception": type(e).__name__}
            assert len(packets) == 1 and len(call) == 2
            out.append({"case": name, "native_look_check": result, "separate_shadow_read": shadow(packets[0])})
    return {"purpose": "closed-synthetic advisory syntax and source exposure only", "cases": out,
            "gateway_calls": 0, "providers": 0, "model_generations": 0, "no_permission_or_dispatch": True}


if __name__ == "__main__": print(json.dumps(witness(), ensure_ascii=False, indent=2, sort_keys=True))
