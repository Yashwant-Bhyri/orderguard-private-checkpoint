"""Join independently pinned stock historical identity to fictional Memory context.

The runner observes actual local Python MCP stdio. It does not execute the
stock ledger reader, inspect or change paper orders, or prove economic state.
The host must independently witness the stock reader, identity and ledger head.
"""

import argparse
import os
from base64 import b64decode
import binascii
import json
from pathlib import Path
import re
import sqlite3
import sys
import tempfile

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
sys.path.insert(0, str(HERE.parent / "memory_architecture" / "w1_native_held_review_acceptance"))
sys.path.insert(0, str(ROOT / "python"))
import accept as gate
from stock_binding import adapt_stock_read
from synthetic_fixture import EFFECTIVE, publisher, ref, writer

PIN = re.compile(r"[a-f0-9]{40}")
CLAIM = "fictional/joined-review/context"
SIBLING_CLAIM = "fictional/joined-review/stable-control"
PRIOR = "Fictional context limit = 25 cartons."
CORRECTION = "Fictional context limit = 15 cartons."
SIBLING = "Independent fictional context remains unchanged."


def _stock_binding(capture, label, expected=None):
    entry = capture["accepted"][label]
    # Path 3's trusted observer, not the lookup's stdout, supplies the pins.
    return adapt_stock_read(
        stdout=b64decode(entry["stdout_base64"], validate=True),
        exit_code=entry["exit_code"],
        stdout_sha256=entry["stdout_sha256"],
        expected_identity=entry["expected"] if expected is None else expected,
    )


def _scope(binding):
    ident = binding["identity"]
    return {**binding["stock_enrollment"], **gate.scope(ident)}


def _digest(binding):
    return gate.sha(gate.wire(binding))


def _fictional_source(root, filename, binding, claim, quote, revision, previous=None):
    # This host-provisioned association is not evidence from the paper producer.
    # Preserve literal quote separately from the digest of the exact native binding.
    prefix = f"虚構 document. Stock historical binding SHA-256: {_digest(binding)}\n"
    source_path = root / (filename + ".utf8")
    source_path.write_bytes((prefix + quote + "\n").encode("utf-8"))
    start = len(prefix.encode("utf-8"))
    return {
        "id": "joined-fictional-source/" + revision,
        "key": claim,
        "text": prefix + quote + "\n",
        "start": start, "end": start + len(quote.encode("utf-8")),
        "revision": revision, "previous": previous,
        "source": ref(root, source_path),
    }


def _phase(root, scope, stream, source, writer_path, frontier, pub, export, known_from, gap=False):
    return {
        "scope": scope, "stream": stream, "writer": ref(root, writer_path),
        "publication": pub, "export": export, "expected_frontier": frontier,
        "query": {"claim_key": source["key"], "valid_at": EFFECTIVE},
        "proof": None if gap else {
            "source": source["source"], "source_id": source["id"], "revision": source["revision"],
            "known_from": known_from, "start": source["start"], "end": source["end"],
        },
    }


def _scope_name(binding):
    return "fictional/joined-paper-memory/" + gate.sha(gate.wire(_scope(binding)))


def _read_capture(path, pin):
    return gate.decode(gate.pinned(path, pin).decode("utf-8"))


def _config(root, a, b, sibling):
    a_scope, b_scope, s_scope = map(_scope_name, (a, b, sibling))
    a_stream, b_stream, s_stream = ("fixture/joined-paper-memory/" + s for s in ("target", "foreign", "sibling"))
    first = _fictional_source(root, "target-original", a, CLAIM, PRIOR, "r1")
    later = _fictional_source(root, "target-corrected", a, CLAIM, CORRECTION, "r2", "r1")
    foreign = _fictional_source(root, "foreign-original", b, CLAIM, PRIOR, "r1")
    sibling_note = _fictional_source(root, "sibling-stable", sibling, SIBLING_CLAIM, SIBLING, "s1")

    aw1, ah1 = writer(root / "target-1.sqlite", a_scope, a_stream, [first])
    aw2, ah2 = writer(root / "target-2.sqlite", a_scope, a_stream, [later], base=aw1)
    bw, bh = writer(root / "foreign.sqlite", b_scope, b_stream, [foreign])
    sw, sh = writer(root / "sibling.sqlite", s_scope, s_stream, [sibling_note])
    ap1, ae1 = publisher(root, "target-publication-1", a_scope, a_stream, [first], ah1)
    ap2, ae2 = publisher(root, "target-publication-2", a_scope, a_stream, [first, later], ah2)
    bp, be = publisher(root, "foreign-publication", b_scope, b_stream, [foreign], bh)
    sp, se = publisher(root, "sibling-publication", s_scope, s_stream, [sibling_note], sh)

    prior = _phase(root, a_scope, a_stream, first, aw1, ah1, ap1, ae1, 2)
    lag = _phase(root, a_scope, a_stream, first, aw2, ah2, ap1, ae1, 2, gap=True)
    corrected = _phase(root, a_scope, a_stream, later, aw2, ah2, ap2, ae2, 3)
    lookalike = _phase(root, b_scope, b_stream, foreign, bw, bh, bp, be, 2)
    stable = _phase(root, s_scope, s_stream, sibling_note, sw, sh, sp, se, 2)
    return (
        ("prior", a, prior, "EVIDENCE_RESOLVED", a),
        ("sibling_prior", sibling, stable, "EVIDENCE_RESOLVED", sibling),
        ("lag", a, lag, "PUBLICATION_LAG", a),
        ("foreign_same_order", b, lookalike, "EVIDENCE_RESOLVED", a),
        ("sibling_during_lag", sibling, stable, "EVIDENCE_RESOLVED", sibling),
        ("corrected", a, corrected, "EVIDENCE_RESOLVED", a),
        ("sibling_after", sibling, stable, "EVIDENCE_RESOLVED", sibling),
    )


def _transplant_observation(own_read, against_target, calls):
    gate.need(not calls and own_read["status"] == "STOCK_HISTORICAL_BINDING_MATCH"
              and against_target["binding"] is None and against_target["reason"] == "STOCK_SCOPE_PIN_MISMATCH",
              "STOCK_TRANSPLANT_NOT_WITHHELD_BEFORE_MCP")
    return {
        "own_scope_status": own_read["status"],
        "target_scope_status": against_target["status"],
        "target_scope_reason": against_target["reason"],
        "target_binding": None,
        "mcp_invocations_attempted_before_refusal": len(calls),
    }


def run_journey(repo, capture, foreign_capture, calls, *, separate_capture=False, mcp=None, observer_urls=None):
    # Every stock-binding check happens before building any Memory fixture or
    # invoking MCP, so a mismatched origin response cannot acquire evidence.
    a_read = _stock_binding(capture, "A")
    gate.need(a_read["status"] == "STOCK_HISTORICAL_BINDING_MATCH", "TARGET_STOCK_BINDING_WITHHELD")
    b_read = _stock_binding(foreign_capture, "B")
    gate.need(b_read["status"] == "STOCK_HISTORICAL_BINDING_MATCH", "FOREIGN_CONTROL_NOT_VALID_IN_OWN_SCOPE")
    a, b = a_read["binding"], b_read["binding"]
    gate.need(a["identity"]["book"] != b["identity"]["book"]
              and a["identity"]["order_id"] == b["identity"]["order_id"],
              "FOREIGN_CONTROL_REQUIRES_SAME_ORDER_ID_IN_OTHER_BOOK")
    withheld = _stock_binding(foreign_capture, "B", capture["accepted"]["A"]["expected"])
    transplant = {"same_order_foreign_book": _transplant_observation(b_read, withheld, calls)}
    if separate_capture:
        other_a = _stock_binding(foreign_capture, "A")
        gate.need(other_a["status"] == "STOCK_HISTORICAL_BINDING_MATCH",
                  "SECOND_CAPTURE_ORIGIN_NOT_VALID_IN_OWN_SCOPE")
        orig, alternate = a["identity"], other_a["binding"]["identity"]
        gate.need(all(orig[k] == alternate[k] for k in ("tenant", "book", "order_id"))
                  and orig["ledger_generation"] != alternate["ledger_generation"],
                  "SEPARATE_CAPTURE_REQUIRES_SAME_BOOK_ORDER_AND_DISTINCT_LEDGER_GENERATION")
        cross_generation = _stock_binding(foreign_capture, "A", capture["accepted"]["A"]["expected"])
        transplant["same_order_same_book_other_generation"] = _transplant_observation(other_a, cross_generation, calls)

    if "C" in capture["accepted"]:
        s_read = _stock_binding(capture, "C")
        gate.need(s_read["status"] == "STOCK_HISTORICAL_BINDING_MATCH", "SIBLING_STOCK_BINDING_WITHHELD")
        sibling = s_read["binding"]
        gate.need(_scope(sibling) == _scope(a) and sibling["exact_native_head"] == a["exact_native_head"]
                  and sibling["identity"]["review_id"] != a["identity"]["review_id"]
                  and sibling["identity"]["order_id"] != a["identity"]["order_id"],
                  "SAME_BOOK_SIBLING_REQUIRES_DISTINCT_REVIEW_AT_SAME_NATIVE_HEAD")
        sibling_kind = "SAME_BOOK_INDEPENDENT_MEMORY_WRITER"
    else:
        sibling = b
        sibling_kind = "FOREIGN_BOOK_INDEPENDENT_MEMORY_WRITER"

    mcp = gate.mcp if mcp is None else mcp
    observed = {}
    observer_calls = {"first": 0, "second": 0}
    with tempfile.TemporaryDirectory(prefix="og-joined-memory-") as temp:
        root = Path(temp).resolve()
        observations = _config(root, a, b, sibling)
        for name, enrolled, phase, want, requested in observations:
            home = root / ("home-" + name)
            home.mkdir()
            calls.append(name)
            if observer_urls is None:
                payload, receipt = mcp(repo, home, root, phase)
            else:
                endpoint = "second" if name == "foreign_same_order" else "first"
                payload, receipt = mcp(repo, home, root, phase, receiver_url=observer_urls[endpoint])
                observer_calls[endpoint] += 1
            proof = gate.proof_on_wire(root, phase, payload, want)
            if enrolled != requested:
                gate.need(name == "foreign_same_order" and proof is not None, "FOREIGN_SCOPE_CONTROL_MISSING")
                attached, consumer = None, "WITHHELD_WRONG_STOCK_BINDING"
            else:
                attached, consumer = proof, want
            observed[name] = {
                "reader_status": want,
                "consumer_status": consumer,
                "reader_quote": proof["quote"] if proof else None,
                "attached_proof": attached, "observed_memory_frontier": payload["sampled_writer_frontier"],
                "stock_binding_sha256": _digest(enrolled),
                "wire_response_sha256": receipt["wire_response_sha256"],
                "child_pid": receipt["child_pid"],
            }

    prior, lag, corrected, other = (observed[k] for k in ("prior", "lag", "corrected", "foreign_same_order"))
    gate.need(prior["reader_quote"] == other["reader_quote"] == PRIOR
              and other["attached_proof"] is None and lag["attached_proof"] is None
              and corrected["reader_quote"] == CORRECTION and corrected["attached_proof"] is not None
              and prior["observed_memory_frontier"]["sequence"] < lag["observed_memory_frontier"]["sequence"]
              and lag["observed_memory_frontier"] == corrected["observed_memory_frontier"],
              "OBSERVED_CORRECTION_OR_SCOPE_DISCRIMINATION_MISSING")
    stable = [observed[k] for k in ("sibling_prior", "sibling_during_lag", "sibling_after")]
    gate.need(all(item["reader_quote"] == SIBLING and item["attached_proof"] == stable[0]["attached_proof"]
                  and item["observed_memory_frontier"] == stable[0]["observed_memory_frontier"] for item in stable),
              "SIBLING_NOT_POSITIVELY_UNCHANGED")
    gate.need(len({item["child_pid"] for item in observed.values()}) == len(observed), "FRESH_MCP_CHILD_NOT_OBSERVED")
    return {
        "status": "JOINED_STOCK_HISTORICAL_IDENTITY_AND_FICTIONAL_MEMORY",
        "target_exact_native_head": a["exact_native_head"], "foreign_exact_native_head": b["exact_native_head"],
        "foreign_stock_binding_refusal": withheld["reason"], "sibling_kind": sibling_kind,
        "stock_transplant_control": transplant,
        "mcp_phase_count": len(calls), "observed": observed,
        "mcp_calls_configured_for_monitored_endpoints": observer_calls,
        "memory_source_origin": "SYNTHETIC_HOST_ENROLLED_CONTEXT",
        "authorizes_action": False, "proves_current_hold_or_economics": False, "proves_model_receipt": False,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--capture", type=Path, required=True)
    parser.add_argument("--sha256", required=True)
    parser.add_argument("--foreign-capture", type=Path)
    parser.add_argument("--foreign-sha256")
    parser.add_argument("--producer-pin")
    args = parser.parse_args()
    calls = []
    try:
        gate.need((args.foreign_capture is None) == (args.foreign_sha256 is None), "FOREIGN_CAPTURE_PAIR_REQUIRED")
        capture = _read_capture(args.capture, args.sha256)
        separate_capture = args.foreign_capture is not None
        if separate_capture:
            gate.need(args.foreign_sha256 != args.sha256, "SEPARATE_STOCK_CAPTURE_PIN_REQUIRED")
        foreign = _read_capture(args.foreign_capture, args.foreign_sha256) if separate_capture else capture
        producer = args.producer_pin or capture.get("producer_commit")
        gate.need(isinstance(producer, str) and PIN.fullmatch(producer), "PRODUCER_COMMIT_PIN_REQUIRED")
        gate.need(all(item.get("producer_commit", producer) == producer for item in (capture, foreign)),
                  "PRODUCER_COMMIT_PIN_MISMATCH")
        pair = {"first": os.environ.get("OG_JOINED_OBSERVER_FIRST"), "second": os.environ.get("OG_JOINED_OBSERVER_SECOND")}
        gate.need(all(pair.values()) or not any(pair.values()), "TWO_MONITORED_ENDPOINTS_REQUIRED")
        result = run_journey(args.repo.resolve(), capture, foreign, calls, separate_capture=separate_capture,
                             observer_urls=pair if all(pair.values()) else None)
        result["producer_commit_from_host"] = producer
    except gate.Blocked as exc:
        result = {"status": "JOINED_MEMORY_BLOCKED", "reason": str(exc),
                  "mcp_invocations_attempted": len(calls), "authorizes_action": False}
        print(json.dumps(result, sort_keys=True))
        return 3
    except (ValueError, binascii.Error, KeyError, TypeError, AttributeError, OSError, sqlite3.Error, RecursionError) as exc:
        result = {"status": "JOINED_MEMORY_WITHHELD", "reason": str(exc) if isinstance(exc, gate.Invalid)
                  else "INPUT_OR_OBSERVATION_INVALID",
                  "mcp_invocations_attempted": len(calls), "authorizes_action": False}
        print(json.dumps(result, sort_keys=True))
        return 1
    print(json.dumps(result, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
