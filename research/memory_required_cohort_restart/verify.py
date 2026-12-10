"""Recover a partially written required-context cohort after local process loss."""
import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import selectors
import signal
import sqlite3
import subprocess
import sys
import tempfile

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_context_cohort import cohort
from ..memory_native_tool import server as native
from ..memory_required_context import inbox
from ..memory_source_intake.intake import Enrollment, Event, Intake, Span
from . import barrier

ROOT = "research.memory_required_cohort_restart.barrier"
COHORT = "research.memory_context_cohort.cli"
INBOX = "research.memory_required_context.cli"
SCOPE = routes.Scope("fictional-museum", "amber", "initial")
PEER = routes.Scope(SCOPE.tenant, "cobalt", SCOPE.generation)
PRODUCER = "fictional-curator"
FIRST, SECOND, OPTIONAL, OTHER_BOOK = "amber-direct", "amber-transitive", "amber-optional", "cobalt-reader"
ALL = (FIRST, SECOND, OPTIONAL, OTHER_BOOK)
WHEN = 5
REASON = "SUPERSEDED_REQUIRED_DEPENDENCY"


def need(ok, why):
    if not ok:
        raise RuntimeError(why)


def event(scope, key, claim, kind, body, *, requires=(), target=None):
    raw = body.encode("utf-8")
    return Event(scope, PRODUCER, key, claim, kind, body, Span(0, len(raw), routes.sha(raw)),
                 requires=requires, target_arrival_id=target)


def advanced(writer, scope):
    cut = writer.store.capture(scope, WHEN)
    return native.Frontier(cut.committed_seq, cut.head_sha256)


def seed(writer_path, scope, *, save):
    """Both scopes intentionally contain the same claim and arrival IDs."""
    names = (FIRST, SECOND, OPTIONAL) if scope == SCOPE else (OTHER_BOOK,)
    amount = "twelve" if scope == SCOPE else "forty"
    events = [
        event(scope, "cap-original", "lantern-cap", "source", f"Atelier — lantern limit: {amount} candles."),
        event(scope, "badge", "badge-rule", "source", "Wear the welcome badge."),
        event(scope, "direct", "direct-review", "decision", "Direct handling entry.", requires=("cap-original",)),
    ]
    if scope == SCOPE:
        events.extend((
            event(scope, "indirect", "indirect-review", "decision", "Second handling entry.", requires=("direct",)),
            event(scope, "optional", "optional-review", "decision", "Welcome-hall entry.", requires=("badge",)),
        ))
    with Intake(writer_path, Enrollment(scope, PRODUCER)) as writer:
        for row in events:
            need(writer.ingest(row).status == "APPLIED", "synthetic event could not be applied")
        receipts = {}
        for name, root in zip(names, ("direct-review", "indirect-review", "optional-review")):
            if not save:
                continue
            optional = name == OPTIONAL
            packet = writer.read_current(WHEN, (root,), "lantern" if optional else "", byte_budget=4096,
                                         optional_limit=int(optional), archive=True)
            need(packet["status"] == "RESOLVED", "exact prior receipt not available")
            required = {x["arrival_id"] for x in packet["required"]}
            if optional:
                need("cap-original" not in required
                     and [x["arrival_id"] for x in packet["optional"]] == ["cap-original"],
                     "same-scope optional control did not use corrected source exclusively as optional")
            else:
                need("cap-original" in required and (name != SECOND or "direct" in required),
                     "required receipt did not contain the intended direct or transitive leaf")
            receipts[name] = packet
        return advanced(writer, scope), receipts


def correct(path):
    with Intake(path, Enrollment(SCOPE, PRODUCER)) as writer:
        row = event(SCOPE, "cap-correction", "lantern-cap", "revision", "Atelier — lantern limit: nine candles.",
                    target="cap-original")
        need(writer.ingest(row).status == "APPLIED", "fixture correction not applied")
        return advanced(writer, SCOPE)


def put(path, value):
    raw = routes.raw_json(value)
    path.write_bytes(raw)
    return routes.sha(raw)


def prepare(root):
    host, live = root / "host", root / "live"
    host.mkdir(mode=0o700)
    live.mkdir()
    forecast = root / "forecast.sqlite"
    seed(forecast, SCOPE, save=False)
    expected = correct(forecast)
    layout_path = live / "layout.json"
    books, frontiers, receipts, source_paths = {}, {}, {}, []
    for scope in (SCOPE, PEER):
        folder = live / scope.book
        folder.mkdir()
        writer = folder / registry.WRITER
        initial, history = seed(writer, scope, save=True)
        frontiers[scope.book] = initial
        receipts.update(history)
        enrolled = {"schema": native.ENROLLMENT_SCHEMA, "scope": asdict(scope), "producer": PRODUCER,
                    "effective_tick": WHEN, "roots": ["direct-review"], "query": "", "optional_limit": 0,
                    "byte_budget": 4096, "publications": [asdict(initial)] + (
                        [asdict(expected)] if scope == SCOPE else [])}
        books[scope.book] = scope.book, put(folder / registry.ENROLLMENT, enrolled)
        (folder / registry.LOCK).touch(mode=0o600)
        source_paths.extend((writer, folder / registry.PUBLICATION))
    layout_pin = put(layout_path, registry.make_layout(live, books))
    layout = registry.load_layout(layout_path, layout_pin)
    previous = {}
    for scope in (SCOPE, PEER):
        result = entrypoints.publish_shard(layout, scope.book, frontiers[scope.book],
                                          expected_previous_sha256=None, initialize=True)
        need(result.status == "PUBLISHED", "initial scoped publication failed")
        previous[scope.book] = result.publication_sha256
    flags, members = {}, []
    for name in ALL:
        scope = SCOPE if name != OTHER_BOOK else PEER
        sub, storage = host / (name + ".json"), host / (name + ".sqlite")
        pin = put(sub, {"schema": inbox.SUBSCRIPTION, "consumer": name, "shard": scope.book,
                        "layout_sha256": layout_pin, "prior_receipt_sha256": receipts[name]["receipt_sha256"]})
        members.append({"subscription": sub.name, "subscription_sha256": pin, "inbox": storage.name})
        flags[name] = ["--subscription", str(sub), "--subscription-sha256", pin, "--inbox", str(storage)]
    roster = host / "roster.json"
    roster_pin = put(roster, {"schema": cohort.ENROLLMENT, "layout_sha256": layout_pin, "consumers": members})
    args = ["--layout", str(layout_path), "--cohort", str(roster), "--cohort-sha256", roster_pin,
            "--effective-tick", str(WHEN)]
    return layout, layout_pin, source_paths, previous, expected, frontiers, flags, args, receipts


def output(flags):
    run = subprocess.run([sys.executable, "-B", "-m", *flags], capture_output=True, timeout=12, check=False)
    need(run.returncode == 0 and not run.stderr, "fresh stock subprocess failed")
    value = json.loads(run.stdout)
    need(value.get("authorizes_action") is value.get("authorizes_reuse") is False
         and all(x not in run.stdout for x in (b'"packet"', b'"quote"', b"Atelier")),
         "observation emitted source content or authority")
    return value


def raw_inbox(path):
    """Independent physical witness. The producer's cohort stdout is not used."""
    conn = sqlite3.connect(Path(path).as_uri() + "?mode=ro", uri=True, timeout=2)
    try:
        conn.execute("PRAGMA query_only=ON")
        cursor = conn.execute("SELECT last_seq, last_head, last_tick FROM subscription").fetchall()
        rows = conn.execute("SELECT event_id, seq, head, tick, reason, acknowledged FROM events ORDER BY seq").fetchall()
    finally:
        conn.close()
    need(len(cursor) == 1, "invalid private subscription storage")
    return cursor[0], rows


def run(root):
    layout, lp, paths, previous, revised, initial, flags, args, receipts = prepare(root)
    snapshot = output([COHORT, "observe", *args])
    need(snapshot["status"] == "COHORT_OBSERVED"
         and snapshot["prefix_scans"] == 2
         and all(x["status"] == "REQUIRED_UNCHANGED" and x["event"] is None for x in snapshot["consumers"]),
         "baseline didn't establish the same enrollment before correction")
    stock_before = {name: raw_inbox(flags[name][-1]) for name in ALL}
    need(all(not entry[1] for entry in stock_before.values()), "baseline already queued a notice")
    need(correct(paths[0]) == revised, "real correction disagreed with exact registered frontier")
    publication = entrypoints.publish_shard(layout, SCOPE.book, revised,
                                             expected_previous_sha256=previous[SCOPE.book])
    need(publication.status == "PUBLISHED", "corrected frontier was not actually published")
    source_hashes = [routes.sha(path.read_bytes()) for path in paths]

    def observe(name):
        value = output([INBOX, "inbox", *flags[name]])
        need(value["status"] == "INBOX", "fresh inbox read failed")
        return value["events"]

    def notice(name):
        receipt = receipts[name]
        frontier = asdict(revised)
        exact_id = routes.sha(routes.raw_json({
            "schema": inbox.EVENT, "consumer": name, "shard": SCOPE.book,
            "prior_receipt_sha256": receipt["receipt_sha256"], "scope_layout_sha256": lp,
            "frontier": frontier}))
        return {"schema": inbox.EVENT, "event_id": exact_id, "reason": REASON, "invalidated_frontier": frontier,
                "observed_effective_tick": WHEN, "delivery_state": "PENDING"}

    first, second = notice(FIRST), notice(SECOND)
    read_fd, write_fd = os.pipe()
    child = None
    try:
        try:
            child = subprocess.Popen([sys.executable, "-B", "-m", ROOT, "--barrier-fd", str(write_fd),
                                      "--expect-consumer", FIRST, "--", *args],
                                     pass_fds=(write_fd,), stdin=subprocess.DEVNULL,
                                     stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        finally:
            os.close(write_fd)
        with selectors.DefaultSelector() as wake:
            wake.register(read_fd, selectors.EVENT_READ)
            need(bool(wake.select(timeout=12)) and os.read(read_fd, 64) == barrier.MARKER,
                 "child never entered the post-commit witness barrier")
        need(child.poll() is None and observe(FIRST) == [first], "committed first event not visible to fresh reader")
        witnessed = raw_inbox(flags[FIRST][-1])
        need(witnessed == ((revised.committed_seq, revised.head_sha256, WHEN),
                           [(first["event_id"], revised.committed_seq, revised.head_sha256, WHEN, REASON, 0)])
             and all(raw_inbox(flags[name][-1]) == stock_before[name] for name in ALL[1:]),
             "physical write did not isolate just the first queued event")
        child.kill()
        child_stdout, child_stderr = child.communicate(timeout=12)
        need(child.returncode == -signal.SIGKILL and child_stdout == child_stderr == b"",
             "interrupted cohort emitted output or was not killed by SIGKILL")
    finally:
        os.close(read_fd)
        if child is not None and child.poll() is None:
            child.kill()
            child.communicate(timeout=12)

    need(raw_inbox(flags[FIRST][-1]) == witnessed and observe(FIRST) == [first]
         and all(raw_inbox(flags[name][-1]) == stock_before[name] for name in ALL[1:]),
         "termination changed durable inbox state or a later consumer had already advanced")

    def poll(second_status):
        value = output([COHORT, "observe", *args])
        expected = {FIRST: ("INVALIDATION_PENDING", first), SECOND: (second_status, second),
                    OPTIONAL: ("REQUIRED_UNCHANGED", None), OTHER_BOOK: ("REQUIRED_UNCHANGED", None)}
        members = value["consumers"]
        need(value["status"] == "COHORT_OBSERVED" and value["prefix_scans"] == 2
             and [m["consumer"] for m in members] == list(ALL), "fresh cohort result incomplete or malformed")
        for member in members:
            name = member["consumer"]
            scope = PEER if name == OTHER_BOOK else SCOPE
            frontier = initial[scope.book] if scope == PEER else revised
            need((member["status"], member["event"]) == expected[name]
                 and member["shard"] == scope.book and member["observed_frontier"] == asdict(frontier),
                 "retry changed scope, state, or exact notice")
        return [item["status"] for item in members]

    catch_up = poll("INVALIDATION_QUEUED")
    settled = poll("INVALIDATION_PENDING")
    need(first["event_id"] != second["event_id"] and observe(FIRST) == [first] and observe(SECOND) == [second]
         and observe(OPTIONAL) == observe(OTHER_BOOK) == []
         and raw_inbox(flags[FIRST][-1]) == witnessed
         and raw_inbox(flags[SECOND][-1]) == ((revised.committed_seq, revised.head_sha256, WHEN),
                                              [(second["event_id"], revised.committed_seq, revised.head_sha256,
                                                WHEN, REASON, 0)]),
         "retry duplicated, erased, acknowledged or misrouted an inbox notice")
    for scope in (SCOPE, PEER):
        db = paths[0] if scope == SCOPE else paths[2]
        with native.ReadOnlyStore(db) as store:
            for name, old in receipts.items():
                if (name == OTHER_BOOK) == (scope == PEER):
                    need(routes.raw_json(store.reopen(scope, old["receipt_sha256"])) == routes.raw_json(old),
                         "old archive receipts changed")
    need([routes.sha(path.read_bytes()) for path in paths] == source_hashes,
         "inbox observation altered a source or publication")
    return {"schema": "og.memory-required-cohort-restart.portable-observation/v1", "synthetic_only": True,
            "fault": "SIGKILL_AFTER_FIRST_DURABLE_INBOX_COMMIT_BEFORE_COHORT_OUTPUT",
            "required_consumers": 2, "controls": ["same-book-optional", "other-book"],
            # The independent layout pin includes fresh inode identity, so
            # compare exact event IDs inside the run, not between fresh setups.
            "events_at_cut": [{k: v for k, v in event_.items() if k != "event_id"} for event_ in (first, second)],
            "distinct_exact_event_ids_verified_within_fixture": True,
            "stage_statuses_in_roster_order": {"caught_up": catch_up, "settled": settled},
            "first_pending_verified_before_and_after_kill": True, "rest_of_roster_unadvanced_at_crash": True,
            "killed_child_returned_cohort_success": False, "receipts_and_source_publications_unchanged": True,
            "optional_or_foreign_notices": 0, "acknowledged_notices": 0,
            "authorizes_action": False, "authorizes_reuse": False}


def main():
    argparse.ArgumentParser(description=__doc__, allow_abbrev=False).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-required-cohort-restart-") as folder:
        result = run(Path(folder).resolve())
    print(json.dumps(result, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
