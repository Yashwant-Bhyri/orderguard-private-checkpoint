"""Drive the stock cohort and two real source revisions through a C1 process fault."""
import argparse
from dataclasses import asdict
import json
import os
from pathlib import Path
import selectors
import signal
import subprocess
import sys
import tempfile

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_context_cohort import cohort
from ..memory_native_tool import server as native
from ..memory_required_cohort_restart.barrier import MARKER
from ..memory_required_cohort_restart.verify import raw_inbox
from ..memory_required_context import inbox
from ..memory_source_intake.intake import Enrollment, Event, Intake, Span

FIRST, MISSED, OPTIONAL, FOREIGN = "library-direct", "library-chain", "library-optional", "studio-control"
ROSTER = (FIRST, MISSED, OPTIONAL, FOREIGN)
MAIN, PEER = (routes.Scope("fictional-collective", k, "r2") for k in ("library", "studio"))
PRODUCER = "fictional-cataloguer"
C1_TICK, C2_TICK, BACK_TICK = 11, 13, 12
REASON = "SUPERSEDED_REQUIRED_DEPENDENCY"
COHORT = "research.memory_context_cohort.cli"
INBOX = "research.memory_required_context.cli"
BARRIER = "research.memory_required_cohort_restart.barrier"
PENDING, QUEUED = "INVALIDATION_PENDING", "INVALIDATION_QUEUED"
UNCHANGED, UNAVAILABLE = "REQUIRED_UNCHANGED", "OBSERVATION_UNAVAILABLE"


def require(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def head(writer, scope):
    cut = writer.store.capture(scope, C1_TICK)
    return native.Frontier(cut.committed_seq, cut.head_sha256)


def add(writer, scope, arrival, key, kind, quote, *, depends=(), target=None):
    raw = quote.encode("utf-8")
    event = Event(scope, PRODUCER, arrival, key, kind, quote, Span(0, len(raw), routes.sha(raw)),
                  requires=depends, target_arrival_id=target)
    require(writer.ingest(event).status == "APPLIED", f"fixture could not append {arrival}")


def seed(path, scope, save):
    amount = 17 if scope == MAIN else 37
    with Intake(path, Enrollment(scope, PRODUCER)) as writer:
        add(writer, scope, "original", "cutlery", "source", f"Café catalogue: {amount} forks.")
        add(writer, scope, "handle", "handle", "source", "Independent handle inventory.")
        add(writer, scope, "one", "review-one", "decision", "First inventory note.", depends=("original",))
        roles = ((FOREIGN, "review-one"),)
        if scope == MAIN:
            add(writer, scope, "two", "review-two", "decision", "Second inventory note.", depends=("one",))
            add(writer, scope, "three", "review-three", "decision", "Handle review.", depends=("handle",))
            roles = ((FIRST, "review-one"), (MISSED, "review-two"), (OPTIONAL, "review-three"))
        receipts = {}
        if save:
            for name, root in roles:
                optional = name == OPTIONAL
                receipt = writer.read_current(C1_TICK, (root,), "forks" if optional else "", byte_budget=4096,
                                              optional_limit=int(optional), archive=True)
                required = {r["arrival_id"] for r in receipt["required"]}
                require(receipt["status"] == "RESOLVED", "prior receipt did not resolve")
                if optional:
                    require("original" not in required and [r["arrival_id"] for r in receipt["optional"]] == ["original"],
                            "optional control did not archive the exact source solely as optional")
                else:
                    require("original" in required, "required control did not archive the target occurrence")
                if name == MISSED:
                    require("one" in required, "transitive reader did not archive its intermediary basis")
                receipts[name] = receipt
        return head(writer, scope), receipts


def revise(path, index):
    require(index in (1, 2), "unknown fixture correction")
    with Intake(path, Enrollment(MAIN, PRODUCER)) as writer:
        target, amount = ("original", 19) if index == 1 else ("correction-one", 23)
        add(writer, MAIN, "correction-one" if index == 1 else "correction-two", "cutlery", "revision",
            f"Café catalogue: {amount} forks.", target=target)
        return head(writer, MAIN)


def write(path, value):
    raw = routes.raw_json(value)
    path.write_bytes(raw)
    return routes.sha(raw)


def prepare(work):
    shadow = work / "preflight.sqlite"
    seed(shadow, MAIN, False)
    c1, c2 = revise(shadow, 1), revise(shadow, 2)
    require(c1.committed_seq + 1 == c2.committed_seq and c1.head_sha256 != c2.head_sha256,
            "preflight corrections are not distinct writer frontiers")
    live, host = work / "live", work / "host"
    live.mkdir()
    host.mkdir(mode=0o700)
    books, old, receipts, files = {}, {}, {}, {}
    for scope in (MAIN, PEER):
        book = live / scope.book
        book.mkdir()
        writer, pub = book / registry.WRITER, book / registry.PUBLICATION
        old[scope], current = seed(writer, scope, True)
        receipts.update(current)
        pinned = [old[scope], c1, c2] if scope == MAIN else [old[scope]]
        cfg = {"schema": native.ENROLLMENT_SCHEMA, "scope": asdict(scope), "producer": PRODUCER,
               "effective_tick": C1_TICK, "roots": ["review-one"], "query": "", "optional_limit": 0,
               "byte_budget": 4096, "publications": [asdict(frontier) for frontier in pinned]}
        books[scope.book] = scope.book, write(book / registry.ENROLLMENT, cfg)
        files[scope] = writer, pub
        (book / registry.LOCK).touch(mode=0o600)
    layout_path = live / "layout.json"
    layout_pin = write(layout_path, registry.make_layout(live, books))
    bound = registry.load_layout(layout_path, layout_pin)
    pub = {scope: publish(bound, scope, old[scope], None) for scope in (MAIN, PEER)}
    people, flags = [], {}
    for name in ROSTER:
        sub, db = host / (name + ".json"), host / (name + ".sqlite")
        pin = write(sub, {"schema": inbox.SUBSCRIPTION, "consumer": name,
                          "shard": (PEER if name == FOREIGN else MAIN).book, "layout_sha256": layout_pin,
                          "prior_receipt_sha256": receipts[name]["receipt_sha256"]})
        people.append({"subscription": sub.name, "subscription_sha256": pin, "inbox": db.name})
        flags[name] = ["--subscription", str(sub), "--subscription-sha256", pin, "--inbox", str(db)]
    roster_path = host / "roster.json"
    cp = write(roster_path, {"schema": cohort.ENROLLMENT, "layout_sha256": layout_pin, "consumers": people})
    args = ["--layout", str(layout_path), "--cohort", str(roster_path), "--cohort-sha256", cp]
    return bound, layout_pin, c1, c2, old, pub, receipts, files, args, flags


def publish(layout, scope, frontier, predecessor):
    result = entrypoints.publish_shard(layout, scope.book, frontier, expected_previous_sha256=predecessor,
                                      initialize=predecessor is None)
    require(result.status == "PUBLISHED" and result.publication_sha256, "enrolled active pointer did not publish")
    return result.publication_sha256


def run_cli(flags, code=0):
    child = subprocess.run([sys.executable, "-B", "-m", *flags], capture_output=True, timeout=15, check=False)
    require(child.returncode == code and not child.stderr and child.stdout, "stock path returned an invalid envelope")
    value = json.loads(child.stdout)
    require(value.get("authorizes_action") is value.get("authorizes_reuse") is False
            and all(x not in child.stdout for x in (b'"packet"', b'"quote"', b"catalogue")),
            "cohort or inbox emitted evidence or authority")
    return value


def cut_flags(args, tick):
    return [*args, "--effective-tick", str(tick)]


def hold_and_kill(args, witness):
    rd, wr = os.pipe()
    child = None
    try:
        try:
            child = subprocess.Popen([sys.executable, "-B", "-m", BARRIER, "--barrier-fd", str(wr),
                                      "--expect-consumer", FIRST, "--", *args], pass_fds=(wr,),
                                     stdin=subprocess.DEVNULL, stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        finally:
            os.close(wr)
        with selectors.DefaultSelector() as selector:
            selector.register(rd, selectors.EVENT_READ)
            require(selector.select(12) and os.read(rd, 64) == MARKER and child.poll() is None,
                    "child did not reach a first completed C1 inbox commit")
        witness()
        child.kill()
        output, error = child.communicate(timeout=12)
        require(child.returncode == -signal.SIGKILL and output == error == b"", "fault returned success or a non-kill")
    finally:
        os.close(rd)
        if child is not None and child.poll() is None:
            child.kill()
            child.communicate(timeout=12)


def expected_event(who, frontier, tick, receipt, pin):
    cut = asdict(frontier)
    eid = routes.sha(routes.raw_json({"schema": inbox.EVENT, "consumer": who, "shard": MAIN.book,
                                     "prior_receipt_sha256": receipt["receipt_sha256"],
                                     "scope_layout_sha256": pin, "frontier": cut}))
    return {"schema": inbox.EVENT, "event_id": eid, "reason": REASON, "invalidated_frontier": cut,
            "observed_effective_tick": tick, "delivery_state": "PENDING"}


def raw_event(value):
    cut = value["invalidated_frontier"]
    return (value["event_id"], cut["committed_seq"], cut["head_sha256"],
            value["observed_effective_tick"], value["reason"], 0)


def obs_tuple(frontier, tick):
    return frontier.committed_seq, frontier.head_sha256, tick


def no_operative(layout, status):
    value = entrypoints.read_shard(layout, MAIN.book)
    require(value["status"] == status and value["authorizes_action"] is False, "wrong source publication boundary")
    if status == "PUBLICATION_LAG":
        require(value["packet"] is None, "lag exposed a proof packet")
    else:
        require(value["packet"]["reason"] == REASON and value["packet"]["required"] == [],
                "correction did not keep the original directly-bound Memory evidence invalidated")


def run(work):
    layout, lp, c1, c2, old, pub, receipts, files, args, flags = prepare(work)

    def cohort_at(tick, code=0):
        return run_cli([COHORT, "observe", *cut_flags(args, tick)], code)

    def inbox_at(name):
        status = run_cli([INBOX, "inbox", *flags[name]])
        require(status["status"] == "INBOX", "fresh stock inbox read failed")
        return status["events"]

    def read_inboxes():
        return {name: raw_inbox(flags[name][-1]) for name in ROSTER}

    def hash_inboxes():
        return {name: routes.sha(Path(flags[name][-1]).read_bytes()) for name in ROSTER}

    def hash_sources():
        return [routes.sha(f.read_bytes()) for files_ in files.values() for f in files_]

    base = cohort_at(C1_TICK)
    require(base["status"] == "COHORT_OBSERVED" and base["prefix_scans"] == 2
            and all(item["status"] == UNCHANGED and item["event"] is None for item in base["consumers"]),
            "initial cohort observation was not settled")
    raw0 = read_inboxes()
    require(all(v == (obs_tuple(old[PEER if n == FOREIGN else MAIN], C1_TICK), []) for n, v in raw0.items()),
            "unexpected initial inbox rows/cursors")
    writer, pointer = files[MAIN]
    peer_bytes = [f.read_bytes() for f in files[PEER]]
    require(revise(writer, 1) == c1, "genuine C1 differs from enrolled preflight")
    first_pin = publish(layout, MAIN, c1, pub[MAIN])
    no_operative(layout, "REQUIRED_UNAVAILABLE")
    done_at_kill = expected_event(FIRST, c1, C1_TICK, receipts[FIRST], lp)
    want1 = {**raw0, FIRST: (obs_tuple(c1, C1_TICK), [raw_event(done_at_kill)])}
    before_child_sources = hash_sources()

    def before_kill():
        require(read_inboxes() == want1 and inbox_at(FIRST) == [done_at_kill],
                "partial C1 witness doesn't show exactly one durable pending event")

    hold_and_kill(cut_flags(args, C1_TICK), before_kill)
    before_kill()
    require(hash_sources() == before_child_sources, "C1 observation altered producer files")
    c1_pointer = pointer.read_bytes()
    require(revise(writer, 2) == c2 and pointer.read_bytes() == c1_pointer,
            "genuine C2 differs from enrolled preflight or writer changed C1 pointer")
    no_operative(layout, "PUBLICATION_LAG")
    lag_sources = hash_sources()
    held_main = {name: routes.sha(Path(flags[name][-1]).read_bytes()) for name in ROSTER[0:3]}
    lag = cohort_at(C2_TICK, 2)
    groups = {group["shard"]: group for group in lag["groups"]}
    require(lag["status"] == "COHORT_PARTIAL" and lag["prefix_scans"] == 1
            and groups[MAIN.book]["status"] == "GROUP_UNAVAILABLE" and groups[MAIN.book]["prefix_scans"] == 0
            and groups[PEER.book]["status"] == "GROUP_OBSERVED" and groups[PEER.book]["prefix_scans"] == 1
            and [m["status"] for m in lag["consumers"]] == [UNAVAILABLE] * 3 + [UNCHANGED]
            and all(m.get("event") is None for m in lag["consumers"]), "lag did not withhold old or new notices")
    require(read_inboxes() == {**want1, FOREIGN: (obs_tuple(old[PEER], C2_TICK), [])}
            and all(routes.sha(Path(flags[n][-1]).read_bytes()) == digest for n, digest in held_main.items())
            and hash_sources() == lag_sources, "lag observer mutated a main inbox or producer state")

    c2_writer = writer.read_bytes()
    publish(layout, MAIN, c2, first_pin)
    require(writer.read_bytes() == c2_writer and pointer.read_bytes() != c1_pointer,
            "publisher wrote source data or did not activate a different exact pointer")
    no_operative(layout, "REQUIRED_UNAVAILABLE")
    source2 = hash_sources()
    new = {name: expected_event(name, c2, C2_TICK, receipts[name], lp) for name in (FIRST, MISSED)}
    require(len({done_at_kill["event_id"], *(ev["event_id"] for ev in new.values())}) == 3,
            "C1/C2 notice identities were not distinct")
    expected_raw = {
        FIRST: (obs_tuple(c2, C2_TICK), [raw_event(done_at_kill), raw_event(new[FIRST])]),
        MISSED: (obs_tuple(c2, C2_TICK), [raw_event(new[MISSED])]),
        OPTIONAL: (obs_tuple(c2, C2_TICK), []),
        FOREIGN: (obs_tuple(old[PEER], C2_TICK), []),
    }

    def validate_pass(expected):
        value = cohort_at(C2_TICK)
        require(value["status"] == "COHORT_OBSERVED" and value["prefix_scans"] == 2
                and [m["consumer"] for m in value["consumers"]] == list(ROSTER)
                and [m["status"] for m in value["consumers"]] == [expected, expected, UNCHANGED, UNCHANGED]
                and [m["event"] for m in value["consumers"]] == [new[FIRST], new[MISSED], None, None]
                and read_inboxes() == expected_raw, "bad catch-up or retry, including old-cut backfill")

    validate_pass(QUEUED)
    validate_pass(PENDING)
    snapshot = hash_inboxes()
    backward = cohort_at(BACK_TICK, 2)
    require(backward["status"] == "COHORT_PARTIAL" and backward["prefix_scans"] == 2
            and all(m["status"] == UNAVAILABLE and "event" not in m for m in backward["consumers"])
            and all(x["status"] == "GROUP_PARTIAL" for x in backward["groups"])
            and read_inboxes() == expected_raw and hash_inboxes() == snapshot,
            "clock rollback altered inbox state or falsely observed the cohort")
    require(inbox_at(FIRST) == [done_at_kill, new[FIRST]] and inbox_at(MISSED) == [new[MISSED]]
            and inbox_at(OPTIONAL) == inbox_at(FOREIGN) == [] and hash_sources() == source2
            and [f.read_bytes() for f in files[PEER]] == peer_bytes,
            "fresh inbox output contradicted raw SQLite or source files changed")
    for scope, (db, _) in files.items():
        with native.ReadOnlyStore(db) as store:
            for name, receipt in receipts.items():
                if (scope == PEER) == (name == FOREIGN):
                    archived = store.reopen(scope, receipt["receipt_sha256"])
                    require(routes.raw_json(archived) == routes.raw_json(receipt), "archived receipt changed")
    return {"schema": "og.memory-required-cohort-advanced-cut.portable-observation/v1", "synthetic_only": True,
            "unacknowledged_c1_notice_survived_real_kill": True, "killed_observer_stdout_and_stderr_empty": True,
            "same_c1_frontier_not_retried": True, "source_boundary": ["C1 superseded", "C2 publication lag", "C2 superseded"],
            "c1_frontier": asdict(c1), "c2_frontier": asdict(c2),
            "verified_pending_notice_counts_by_consumer_and_cut": [[1, 1], [0, 1], [0, 0], [0, 0]],
            "lag_main_prefix_scans": 0, "lag_main_inbox_bytes_unchanged": True,
            "same_c2_retry_preserved_exact_pending_rows": True, "stale_clock_preserved_exact_inbox_bytes": True,
            "archive_and_producer_checks_passed": True, "explicit_acks": 0,
            "authorizes_action": False, "authorizes_reuse": False}


def main():
    argparse.ArgumentParser(description=__doc__, allow_abbrev=False).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-recovery-two-cuts-") as tmp:
        value = run(Path(tmp).resolve())
    print(json.dumps(value, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
