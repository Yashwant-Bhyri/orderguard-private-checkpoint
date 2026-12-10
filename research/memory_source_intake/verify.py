"""One recorded synthetic producer → SQLite → decision read/restore outcome check."""
from dataclasses import replace
import hashlib
import json
from pathlib import Path
import tempfile

if __package__:
    from .intake import Enrollment, Event, Intake, Span, routes
else:
    from intake import Enrollment, Event, Intake, Span, routes


def require(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def selected(body, literal, *, earliest=False):
    raw, quote = body.encode("utf-8"), literal.encode("utf-8")
    offset = raw.index(quote) if earliest else raw.rindex(quote)
    return Span(offset, offset + len(quote), hashlib.sha256(quote).hexdigest())


def scenario(db):
    scope = routes.Scope("fictional-herbarium", "north", "g1")
    foreign = routes.Scope(scope.tenant, "south", scope.generation)
    producer = "owner-local-publisher"
    enrollment = Enrollment(scope, producer)

    def e(arrival, claim, kind, body, quote=None, target=None, deps=(), active_until=50):
        return Event(scope, producer, arrival, claim, kind, body, selected(body, quote or body),
                     effective_until=active_until, target_arrival_id=target, requires=deps)

    original = e("origin-1", "sample-cap", "source", "Café quote 25 g. Mandate clause: 25 g.", "25 g.")
    same_bytes_earlier = replace(original, span=selected(original.body, "25 g.", earliest=True))
    older = e("review-1", "decision", "decision", "Catalogue review archived.", deps=("origin-1",))
    revised = e("origin-2", "sample-cap", "revision", "Correction: cap 15 g.", "15 g.", target="origin-1")
    newer = e("review-2", "decision", "decision", "Catalogue review reread.", target="review-1", deps=("origin-2",))
    withdraw = e("origin-3", "sample-cap", "withdrawal", "Notice: cap withdrawn.", target="origin-2")
    sibling = e("sibling-source", "sibling", "source", "Independent tray: 91 seeds.")
    sibling_review = e("sibling-review", "sibling-decision", "decision", "Independent review.", deps=("sibling-source",))
    controls = {}

    def applied(service, event):
        got = service.ingest(event)
        require(got.status == "APPLIED" and got.ref is not None, f"{event.arrival_id} missing application")
        return got.ref

    def read(service, *roots, tick=9, remember=False):
        return service.read_current(tick, roots, "cap withdrawn decision", archive=remember)

    def withheld(packet, reason):
        require((packet["status"], packet["reason"], packet["required"], packet["optional"])
                == ("REQUIRED_UNAVAILABLE", reason, [], []) and packet["authorizes_action"] is False,
                f"incorrect withholding: {reason}")
        return packet["cut"]["committed_seq"]

    with Intake(db, None) as service:
        controls["no_local_enrollment"] = service.ingest(original).status
        require(controls["no_local_enrollment"] == "UNSUPPORTED_PRODUCER"
                and service.store.capture(scope, 9).committed_seq == 0, "unenrolled write")

    with Intake(db, enrollment) as service:
        ref = applied(service, original)
        require(service.ingest(original).ref == ref and service.ingest(original).status == "REPLAY",
                "exact retry did not retain the first occurrence")
        controls["alternate_equal_bytes_not_a_retry"] = service.ingest(same_bytes_earlier).status
        controls["out_of_scope"] = service.ingest(replace(original, scope=foreign)).status
        require(controls["alternate_equal_bytes_not_a_retry"] == "REJECTED"
                and controls["out_of_scope"] == "UNSUPPORTED_PRODUCER"
                and service.store.capture(scope, 9).committed_seq == 1, "unbound occurrence or cross-scope write")
        # Mid-code-point start, correctly hashed bytes for part of a character.
        raw = original.body.encode("utf-8")
        continuation = raw.index("é".encode("utf-8")) + 1
        mid = replace(original, arrival_id="invalid-byte", claim_key="isolated",
                      span=Span(continuation, continuation+1, hashlib.sha256(raw[continuation:continuation+1]).hexdigest()))
        controls["invalid_utf8_span"] = service.ingest(mid).status
        require(controls["invalid_utf8_span"] == "REJECTED", "UTF-8 byte boundary not validated")
        applied(service, older)
        applied(service, sibling)
        applied(service, sibling_review)
        archived = read(service, "decision", remember=True)
        independent = read(service, "sibling-decision")
        require(archived["status"] == "RESOLVED" and len(archived["required"]) == 2, "original closure not served")
        leaf = archived["required"][0]
        require(leaf["quote"] == "25 g." and leaf["start"] == original.span.start
                and leaf["span_sha256"] == original.span.sha256 and leaf["arrival_id"] == original.arrival_id,
                "intended second UTF-8 span not served")
        applied(service, revised)
        stale_cut = withheld(read(service, "decision"), "SUPERSEDED_REQUIRED_DEPENDENCY")
        controls["changed_effective_interval"] = service.ingest(replace(withdraw, effective_until=51)).status
        controls["stale_lineage_target"] = service.ingest(replace(withdraw, target_arrival_id="origin-1")).status
        require(controls["changed_effective_interval"] == controls["stale_lineage_target"] == "REJECTED",
                "invalid lineage accepted")
        applied(service, newer)
        corrected = read(service, "decision", remember=True)
        require(corrected["status"] == "RESOLVED" and corrected["required"][0]["quote"] == "15 g.",
                "corrected prerequisite missing after rebinding")
        applied(service, withdraw)
        withdrawal_cut = withheld(read(service, "decision"), "WITHDRAWN_REQUIRED_CLAIM")
        absent_cut = withheld(read(service, "unknown-claim"), "MISSING_REQUIRED_CLAIM")
        require(withdrawal_cut == absent_cut, "read changed the committed head")
        permitted = read(service, "sibling-decision")
        require(permitted["required"] == independent["required"]
                and not any(x["claim_key"] == "sample-cap" for x in permitted["optional"]),
                "tombstone or retired evidence leaked through optional retrieval")
        retry = service.ingest(revised)
        require(retry.status == "REPLAY" and retry.ref.seq == stale_cut, "old exact retry attempted to revive older version")
    with Intake(db, Enrollment(scope, "not-the-enrolled-publisher")) as wrong:
        handoff_claim = replace(sibling, producer="not-the-enrolled-publisher", arrival_id="drift",
                                claim_key="drift")
        controls["restart_producer_mismatch"] = wrong.ingest(handoff_claim).status
        require(controls["restart_producer_mismatch"] == "UNSUPPORTED_PRODUCER"
                and read(wrong, "decision")["status"] == "UNSUPPORTED_PRODUCER"
                and wrong.store.capture(scope, 9).committed_seq == withdrawal_cut, "scope enrolled a second writer")
    with Intake(db, enrollment) as resumed:
        require(withheld(read(resumed, "decision"), "WITHDRAWN_REQUIRED_CLAIM") == withdrawal_cut,
                "withdrawal did not survive cold restart")
        require(withheld(read(resumed, "decision", tick=50), "MISSING_REQUIRED_CLAIM") == withdrawal_cut,
                "ancestor revived or clock-only expiry rewrote history")
        for archived_packet in (archived, corrected):
            require(routes.raw_json(resumed.store.reopen(scope, archived_packet["receipt_sha256"]))
                    == routes.raw_json(archived_packet), "historical receipt changed")
        require(resumed.store.reopen(foreign, archived["receipt_sha256"]) is None
                and resumed.store.capture(foreign, 9).committed_seq == 0, "foreign scope changed or receipt escaped")
        final = read(resumed, "sibling-decision")
        require(final["required"] == independent["required"], "unrelated dependant did not survive")
    return {"schema": "og.source-intake.dev-observation/v1", "authority": "local_fixture_enrollment_only",
            "other_scope_unchanged": True, "controls": controls, "writer_rows": withdrawal_cut,
            "decisions": [{"cut": archived["cut"]["committed_seq"], "current": "25 g.",
                           "span_start_utf8": original.span.start, "ends_at_first_occurrence": False},
                          {"cut": stale_cut, "current": None, "reason": "SUPERSEDED_REQUIRED_DEPENDENCY"},
                          {"cut": corrected["cut"]["committed_seq"], "current": "15 g."},
                          {"cut": withdrawal_cut, "current": None, "reason": "WITHDRAWN_REQUIRED_CLAIM"}],
            "separate_absence": "MISSING_REQUIRED_CLAIM", "expiry_cannot_resurrect": True,
            "reopened_archives_byte_identical": 2, "same_scope_independent_root_unchanged": True}


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="og-producer-intake-") as work:
        print(json.dumps(scenario(Path(work) / "fictional.sqlite"), indent=2, sort_keys=True))
