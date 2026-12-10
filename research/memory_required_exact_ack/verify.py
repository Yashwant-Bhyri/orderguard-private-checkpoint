"""Witness the existing exact-ID acknowledgement CLI against fresh synthetic inboxes."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_native_tool import server as native
from ..memory_required_cohort_restart.verify import raw_inbox
from ..memory_required_context import inbox
from ..memory_source_intake.intake import Enrollment, Event, Intake, Span

SCOPE = routes.Scope("fictional-theatre", "curtain", "r7")
PRODUCER = "fictional-stagekeeper"
TARGET, SIBLING = "stage-keeper", "floor-keeper"
ROLES = TARGET, SIBLING
TICK = 41
ROOTS = ("review",)
CHANGED = "SUPERSEDED_REQUIRED_DEPENDENCY"
CLI = "research.memory_required_context.cli"


def check(ok, message):
    if not ok:
        raise RuntimeError(message)


def append(writer, arrival, key, kind, quote, *, prior=None, deps=()):
    raw = quote.encode("utf-8")
    event = Event(SCOPE, PRODUCER, arrival, key, kind, quote, Span(0, len(raw), routes.sha(raw)),
                  target_arrival_id=prior, requires=deps)
    check(writer.ingest(event).status == "APPLIED", "fictional source did not commit")


def frontier(writer):
    cut = writer.store.capture(SCOPE, TICK)
    return native.Frontier(cut.committed_seq, cut.head_sha256)


def seed(db, archive=False):
    with Intake(db, Enrollment(SCOPE, PRODUCER)) as writer:
        append(writer, "start", "curtain-depth", "source", "Červená stage mark: 31 spans.")
        append(writer, "stage", "review", "decision", "Stage notebook entry.", deps=("start",))
        packet = writer.read_current(TICK, ROOTS, "", byte_budget=4096, optional_limit=0, archive=True) if archive else None
        if archive:
            check(packet["status"] == "RESOLVED" and [x["arrival_id"] for x in packet["required"]] == ["start", "stage"],
                  "historical receipt does not bind the intended original source")
        return frontier(writer), packet


def revise(db, number):
    check(number in (1, 2), "unsupported fixture cut")
    with Intake(db, Enrollment(SCOPE, PRODUCER)) as writer:
        arrival, prior, quote = (
            ("mark-one", "start", "Červená measure corrected: 27 spans.") if number == 1 else
            ("mark-two", "mark-one", "Červená measure now 22 spans."))
        append(writer, arrival, "curtain-depth", "revision", quote, prior=prior)
        return frontier(writer)


def pinned(path, obj):
    wire = routes.raw_json(obj)
    path.write_bytes(wire)
    return routes.sha(wire)


def activate(layout, selected, previous):
    answer = entrypoints.publish_shard(layout, SCOPE.book, selected, expected_previous_sha256=previous,
                                       initialize=previous is None)
    check(answer.status == "PUBLISHED" and answer.publication_sha256, "scoped frontier was not published")
    return answer.publication_sha256


def events_at(local, selected, prior, lp):
    cut = asdict(selected)
    event_id = routes.sha(routes.raw_json({
        "schema": inbox.EVENT, "consumer": local, "shard": SCOPE.book,
        "prior_receipt_sha256": prior, "scope_layout_sha256": lp, "frontier": cut,
    }))
    return {"schema": inbox.EVENT, "event_id": event_id, "reason": CHANGED,
            "invalidated_frontier": cut, "observed_effective_tick": TICK, "delivery_state": "PENDING"}


def raw_row(event):
    cut = event["invalidated_frontier"]
    return (event["event_id"], cut["committed_seq"], cut["head_sha256"], event["observed_effective_tick"],
            event["reason"], int(event["delivery_state"] == "ACKNOWLEDGED"))


def raw_cursor(cut):
    return cut.committed_seq, cut.head_sha256, TICK


def run(work):
    forecast = work / "forecast.sqlite"
    seed(forecast)
    first, second = revise(forecast, 1), revise(forecast, 2)
    check(first.committed_seq + 1 == second.committed_seq and first.head_sha256 != second.head_sha256,
          "revisions did not bind distinct cuts")
    live, host = work / "live", work / "host"
    live.mkdir()
    host.mkdir(mode=0o700)
    book = live / SCOPE.book
    book.mkdir()
    writer, pointer = book / registry.WRITER, book / registry.PUBLICATION
    original, archived = seed(writer, archive=True)
    spec = {"schema": native.ENROLLMENT_SCHEMA, "scope": asdict(SCOPE), "producer": PRODUCER,
            "effective_tick": TICK, "roots": list(ROOTS), "query": "", "optional_limit": 0, "byte_budget": 4096,
            "publications": [asdict(c) for c in (original, first, second)]}
    enrolled = pinned(book / registry.ENROLLMENT, spec)
    (book / registry.LOCK).touch(mode=0o600)
    layout_path = live / "layout.json"
    lp = pinned(layout_path, registry.make_layout(live, {SCOPE.book: (SCOPE.book, enrolled)}))
    layout = registry.load_layout(layout_path, lp)
    cursor = activate(layout, original, None)
    prior = archived["receipt_sha256"]
    flags, storage = {}, {}
    for role in ROLES:
        sub, storage[role] = host / (role + ".json"), host / (role + ".sqlite")
        sp = pinned(sub, {"schema": inbox.SUBSCRIPTION, "consumer": role, "shard": SCOPE.book,
                          "layout_sha256": lp, "prior_receipt_sha256": prior})
        flags[role] = ["--subscription", str(sub), "--subscription-sha256", sp, "--inbox", str(storage[role])]

    def call(action, role, *extra, expected_rc=0):
        proc = subprocess.run([sys.executable, "-B", "-m", CLI, action, *flags[role], *extra],
                              stdin=subprocess.DEVNULL, capture_output=True, timeout=12, check=False)
        check(proc.returncode == expected_rc and not proc.stderr and proc.stdout, "unexpected stock CLI process result")
        value = json.loads(proc.stdout)
        check(value.get("authorizes_action") is value.get("authorizes_reuse") is False
              and all(s not in proc.stdout for s in (b'"quote"', b'"packet"', b"measure")),
              "inbox operation gave authority or revealed source bytes")
        return value

    def observe(role, status, expect):
        value = call("observe", role, "--layout", str(layout_path), "--effective-tick", str(TICK))
        check(value["status"] == status and value["event"] == expect, "unexpected enrolled individual observation")

    def raw():
        return {role: raw_inbox(storage[role]) for role in ROLES}

    def images():
        return {role: storage[role].read_bytes() for role in ROLES}

    def reads(target, sibling):
        for role, goal in ((TARGET, target), (SIBLING, sibling)):
            result = call("inbox", role)
            check(result["status"] == "INBOX" and result["events"] == goal, "fresh inbox differs from exact notice set")

    for role in ROLES:
        observe(role, "REQUIRED_UNCHANGED", None)
    reads([], [])
    check(revise(writer, 1) == first, "actual first cut did not match enrolled preflight")
    cursor = activate(layout, first, cursor)
    old = events_at(TARGET, first, prior, lp)
    observe(TARGET, "INVALIDATION_QUEUED", old)
    reads([old], [])
    check(revise(writer, 2) == second, "actual second cut did not match enrolled preflight")
    _ = activate(layout, second, cursor)
    recent, sibling = (events_at(role, second, prior, lp) for role in ROLES)
    check(len({old["event_id"], recent["event_id"], sibling["event_id"]}) == 3, "subscriber or cut ID collision")
    observe(TARGET, "INVALIDATION_QUEUED", recent)
    observe(SIBLING, "INVALIDATION_QUEUED", sibling)
    reads([old, recent], [sibling])
    before = images()
    writer_boundary = (writer.read_bytes(), pointer.read_bytes(), layout_path.read_bytes(),
                       (book / registry.ENROLLMENT).read_bytes())

    def current_invalidated():
        current = entrypoints.read_shard(layout, SCOPE.book)
        check(current["status"] == "REQUIRED_UNAVAILABLE" and current["authorizes_action"] is False
              and current["packet"]["reason"] == CHANGED and current["packet"]["required"] == []
              and current["packet"]["cut"]["head_sha256"] == second.head_sha256,
              "ACK step affected current proof or compared an unverified cut")

    current_invalidated()
    acked = {**recent, "delivery_state": "ACKNOWLEDGED"}
    shape = inbox._result("INVALIDATION_ACKNOWLEDGED", event=acked)
    yes = call("ack", TARGET, "--event-id", recent["event_id"])
    check(yes == shape, "exact newest ID did not produce its own ACK")
    reads([old, acked], [sibling])
    after = images()
    expected_rows = {TARGET: (raw_cursor(second), [raw_row(old), raw_row(acked)]),
                     SIBLING: (raw_cursor(second), [raw_row(sibling)])}
    check(raw() == expected_rows and before[TARGET] != after[TARGET] and before[SIBLING] == after[SIBLING],
          "ACK did not isolate the one exact pending edge")

    again = call("ack", TARGET, "--event-id", recent["event_id"])
    check(again == yes and images() == after and raw() == expected_rows, "repeat ACK was not byte-idempotent")
    missing = routes.sha(b"fictional-never-queued-notice")
    check(missing not in {old["event_id"], recent["event_id"], sibling["event_id"]}, "absent ID control collided")
    for wrong in (missing, sibling["event_id"]):
        refused = call("ack", TARGET, "--event-id", wrong, expected_rc=2)
        check(refused == inbox._result("REFUSED") and images() == after and raw() == expected_rows,
              "wrong event did not fail closed with exact state preserved")
    reads([old, acked], [sibling])
    current_invalidated()
    with native.ReadOnlyStore(writer) as store:
        check(routes.raw_json(store.reopen(SCOPE, prior)) == routes.raw_json(archived), "archived receipt changed")
    check(writer_boundary == (writer.read_bytes(), pointer.read_bytes(), layout_path.read_bytes(),
                              (book / registry.ENROLLMENT).read_bytes()),
          "acknowledgement touched the writer, publication, layout or enrollment")

    return {"schema": "og.memory-required-exact-ack.portable-observation/v1", "synthetic_only": True,
            "target_cut_sequences_older_newest": [first.committed_seq, second.committed_seq],
            "target_notices_older_newest": ["PENDING", "ACKNOWLEDGED"], "sibling_notice": "PENDING",
            "same_newest_id_repeat_byte_idempotent": True, "missing_and_sibling_id_refusals_byte_exact": 2,
            "distinct_consumer_and_cut_event_ids_verified": True, "current_proof_unavailable_before_and_after": True,
            "archived_receipt_source_and_enrollment_unchanged": True,
            "authorizes_action": False, "authorizes_reuse": False}


def main():
    argparse.ArgumentParser(description=__doc__, allow_abbrev=False).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-exact-inbox-ack-") as temp:
        result = run(Path(temp).resolve())
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
