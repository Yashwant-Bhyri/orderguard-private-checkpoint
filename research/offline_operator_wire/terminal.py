"""Trust the single fresh child's exit, not a synthesized wrapper display."""
import base64
import hashlib
import json
import unicodedata

from .boundary import BoundaryFailure

REFUSAL = {"authorizes_action": False, "status": "WITHHELD_UNVERIFIED"}
BASE = set("schema scope review job_id notice_id job_status status evidence_only authorizes_action".split())
IDENTITY = ("scope", "review", "job_id", "notice_id")
MAX_FRAME = 65536
MAX_CLIENT_INTEGER = 2**53 - 1


def _need(ok):
    if not ok:
        raise BoundaryFailure("TERMINAL_RESULT_UNVERIFIED")


def _sha(raw):
    return hashlib.sha256(raw).hexdigest()


def _uint(value):
    return type(value) is int and 0 <= value < 2**63


def _quote_ok(text):
    # The initial terminal surface renders literal ASCII only. Defer a wider
    # glyph policy; do not normalize/change accepted evidence or byte ranges.
    return type(text) is str and 0 < len(text) <= 4096 and all(
        32 <= ord(ch) <= 126 and unicodedata.category(ch) != "Cf" for ch in text
    )


def terminal_result(frame, run_id, enrollment, transport, *, require_raw=False):
    """Return (child bytes proven by recorded digest, public card).

    Call only with the actual receipt from the launcher-controlled transport
    and independently enrolled expectation; never accept a caller's receipt.
    This checks binding, not authenticity of an offered dict.
    """
    try:
        return _terminal(frame, run_id, enrollment, transport, require_raw)
    except (TypeError, ValueError, KeyError, UnicodeError, RecursionError, OverflowError):
        raise BoundaryFailure("TERMINAL_RESULT_UNVERIFIED") from None


def _terminal(frame, run_id, enrollment, transport, require_raw):
    _need(type(frame) is bytes and 0 < len(frame) <= MAX_FRAME and not frame.endswith(b"\n"))
    _need(type(run_id) is str and bool(run_id)
          and enrollment["run_id"] == transport["run_id"] == run_id)
    _need(transport["schema"] == "og.offline-opencode-view-transport/v1"
          and transport["mode"] == "deliver" and transport["kernel_loopback_denied"] is True
          and transport["native_calls"] == 1 and transport["sessions"] == 1)
    stage, = transport["stages"]
    ticket = stage["ticket"]
    _need(type(ticket) is str and bool(ticket)
          and stage["phase"] == "deliver" and stage["callbacks"] == 2
          and stage["new_native_calls"] == 1 and stage["retained_results_visible"] == 0
          and stage["native_call_ids"] == stage["callback_seen_tool_call_ids"] == [ticket]
          and stage["callback_role"] == "tool" and stage["callback_tool"] == "fixture_view")
    child = stage["recipient"]
    _need(type(child) is dict and child["run_id"] == run_id)
    ingress = child["ingress"]
    _need(ingress["run_id"] == run_id
          and stage["native_output_sha256"] == stage["callback_body_sha256"]
          == ingress["input_sha256"] == _sha(frame)
          and ingress["bytes_read"] == stage["callback_body_bytes"] == len(frame))
    display = child["display"]
    _need(type(display) is dict and stage["display"] == display)
    raw = json.dumps(display, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                     allow_nan=False).encode()
    if require_raw:
        encoded = child["raw_stdout_b64"]
        _need(type(encoded) is str and len(encoded) <= 4 * ((MAX_FRAME + 2) // 3)
              and child["ticket"] == ticket and _uint(child["pid"]) and child["pid"] > 0
              and _uint(child["stdout_bytes"]) and _uint(child["accepted_ingress_bytes"]))
        captured = base64.b64decode(encoded, validate=True)
        _need(captured == raw and len(captured) == child["stdout_bytes"])
        raw = captured
    _need(0 < len(raw) <= MAX_FRAME and child["stdout_sha256"] == _sha(raw))
    code = child["exit"]
    _need(type(code) is int)
    if code == 2 and display == REFUSAL and display["authorizes_action"] is False:
        _need(not require_raw or child["accepted_ingress_bytes"] == 0)
        return raw, {"headline": "Evidence withheld."}
    _need(code == 0 and child["accepted_ingress_equal"] is True
          and enrollment["wire_sha256"] == _sha(frame)
          and display["schema"] == "og.system-one-recipient.display/v1"
          and display["job_status"] == "pending" and display["evidence_only"] is True
          and display["authorizes_action"] is False
          and all(display[key] == enrollment[key] for key in IDENTITY)
          and display["status"] == enrollment["status"])
    _need(not require_raw or child["accepted_ingress_bytes"] == len(frame))
    if display["status"] == "CURRENT_EVIDENCE_UNAVAILABLE":
        _need(display.keys() == BASE | {"message"} and display["message"] == "current evidence unavailable")
        return raw, {"headline": "Pending · current evidence unavailable."}
    _need(display["status"] == "VERIFIED_PICKUP" and display.keys() == BASE | {"current_cut", "required"}
          and display["current_cut"] == enrollment["current_cut"] and display["required"] == enrollment["required"])
    cut, rows = display["current_cut"], display["required"]
    seq, tick = cut["committed_seq"], cut["effective_tick"]
    _need(_uint(seq) and 0 < seq <= MAX_CLIENT_INTEGER
          and _uint(tick) and tick <= MAX_CLIENT_INTEGER and type(rows) is list and len(rows) == 2)
    spans = []
    for row in rows:
        start, end, quote = row["start"], row["end"], row["quote"]
        _need(_quote_ok(quote) and _uint(start) and _uint(end) and end - start == len(quote.encode("utf-8")))
        spans.append({"start": start, "end": end, "quote": quote})
    return raw, {"headline": "Pending · verified current evidence.",
                 "committed_seq": seq, "effective_tick": tick, "required": spans}
