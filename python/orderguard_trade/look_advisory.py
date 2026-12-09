"""Opt-in, non-authorizing Look evidence read. No gateway, broker or remediation operations."""
from __future__ import annotations

from orderguard_memory import librarian
from .look import ASK, Look, iso

SCHEMA = "og.look-read-advisory/v1"


def _coverage(packet):
    # The librarian traces tool content actually presented. It does not trace
    # the entire prompt (e.g. owner preamble), authenticate claims or judge support.
    e = packet.get("citation_exposure") or {}
    raw = e.get("claims", [])
    rows = [{"index": r["index"], "claimed": r.get("claimed"), "exposure": r["exposure"]}
            for r in raw[:64]]
    return {"list_state": e.get("source_list", "unavailable"), "count": len(raw),
            "claims": rows, "omitted": len(raw)-len(rows),
            "scope": "tracked librarian tool output only; not all prompt text",
            "semantic_support": "not_assessed"}


def read_advisory(look: Look, text: str, now: float, symbol: str | None = None) -> dict:
    """Single Look/librarian pass; returns a readout, never advice to submit or release anything.

    Uses the native question, owner preamble, timestamp and search/open contract.
    Does not invoke Look.check as well: that would ask the model twice. As in the
    existing live Look, this is not itself an as-of reconstruction of today's DB.
    Use the separate closed-store historic reader for reconstructing past evidence.
    """
    def result(state, basis, reason=None, packet=None):
        return {"schema": SCHEMA, "status": state, "basis": basis, "reason_as_given": reason,
                "citations": _coverage(packet) if packet is not None else None, "permission": "not_assessed"}
    try:
        if symbol and look.news and now - look.fresh.get(symbol, 0) > 86400:
            return result("unavailable", "news_stale")
        if not look.mem.db.execute("SELECT 1 FROM log").fetchone():
            return result("unavailable", "empty_memory")
        said = look.owner_said()
        head = ("The owner has told the agent (the newest counts):\n" +
                "\n".join(f"- {x}" for x in said) + "\n\n") if said else ""
        packet = librarian.answer(look.ask, look.mem, ASK % (head, text), iso(now), use_tables=False)
    except Exception:
        # A failing backend or unreadable store is not a model no-objection;
        # do not record transport messages, paths, keys or private output.
        return result("unavailable", "read_failed")
    a = packet.get("answer")
    s = a.strip() if type(a) is str else ""
    if s.lower() == "go":
        return result("no_added_objection", "exact_no_objection", packet=packet)
    if (s[:5].lower() == "stop:" and len(s.splitlines()) == 1 and
            0 < len(s[5:].strip()) <= 1000 and all(c.isprintable() for c in s)):
        return result("hold_suggested", "explicit_objection", s[5:].strip(), packet)
    return result("unclear", "no_unambiguous_disposition", packet=packet)
