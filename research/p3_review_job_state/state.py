"""Exact-cut synthetic review-job state. No transport or production authority."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path
import sqlite3

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_native_tool import server as native
from ..memory_required_context import inbox

PIN_SCHEMA = "og.review-job.synthetic-pin/v1"
STATE_SCHEMA = "og.review-job.synthetic-state/v1"
APPLICATION = 0x4f474a42
ERRORS = (OSError, ValueError, KeyError, TypeError, OverflowError, sqlite3.Error, routes.Gap)


def need(ok):
    if not ok:
        raise ValueError("synthetic review binding unavailable")


def digest(data):
    return routes.sha(routes.raw_json(data))


def packet_leaf(packet, scope, root, dependency, frontier, tick):
    need(packet["schema"] == routes.SCHEMA and packet["status"] == "RESOLVED"
         and packet["authorizes_action"] is False and packet["roots"] == [root]
         and packet["cut"] == {"scope": asdict(scope), **asdict(frontier), "effective_tick": tick}
         and packet["receipt_sha256"] == digest({k: v for k, v in packet.items() if k != "receipt_sha256"}))
    leaf, root_span = packet["required"]
    need(leaf["claim_key"] == dependency and root_span["claim_key"] == root
         and leaf["arrival_id"] != root_span["arrival_id"]
         and leaf["source_sha256"] != root_span["source_sha256"]
         and leaf["kind"] in ("source", "revision") and root_span["kind"] == "decision"
         and type(leaf["seq"]) is int and type(root_span["seq"]) is int
         and 1 <= leaf["seq"] < root_span["seq"] <= frontier.committed_seq)
    for row in (leaf, root_span):
        quote = row["quote"].encode("utf-8")
        need(registry._proof(row["source_sha256"]) and routes.token(row["arrival_id"])
             and type(row["start"]) is int and type(row["end"]) is int and 0 <= row["start"] < row["end"]
             and len(quote) == row["end"] - row["start"] and routes.sha(quote) == row["span_sha256"])
    return leaf


def initialize(path, pin, pin_sha, completed_packet, sibling_receipt):
    """Fixture setup only; caller supplies an explicitly fictional job and sibling."""
    path = Path(path)
    need(not path.exists() and not path.is_symlink() and digest(pin) == pin_sha)
    need(pin["job_id"] != pin["sibling_id"] and registry._proof(pin_sha))
    need(completed_packet["receipt_sha256"] == pin["completed_receipt_sha256"])
    db = sqlite3.connect(path)
    try:
        db.executescript(f"""
            PRAGMA application_id={APPLICATION};
            CREATE TABLE binding (digest TEXT PRIMARY KEY);
            CREATE TABLE completion (job TEXT PRIMARY KEY, receipt BLOB NOT NULL);
            CREATE TABLE pending (job TEXT PRIMARY KEY, event TEXT NOT NULL UNIQUE,
                                  seq INTEGER NOT NULL, head TEXT NOT NULL, receipt TEXT NOT NULL);
            CREATE TRIGGER completion_no_update BEFORE UPDATE ON completion BEGIN
                SELECT RAISE(ABORT, 'immutable completion');
            END;
            CREATE TRIGGER completion_no_delete BEFORE DELETE ON completion BEGIN
                SELECT RAISE(ABORT, 'immutable completion');
            END;
        """)
        db.execute("INSERT INTO binding VALUES (?)", (pin_sha,))
        db.executemany("INSERT INTO completion VALUES (?, ?)",
                       [(pin["job_id"], routes.raw_json(completed_packet)),
                        (pin["sibling_id"], routes.raw_json(sibling_receipt))])
        db.commit()
    finally:
        db.close()


def open_state(path, pin_sha, *, write=False):
    registry._identity(path)
    mode = "rw" if write else "ro"
    db = sqlite3.connect(path.resolve(strict=True).as_uri() + "?mode=" + mode, uri=True, isolation_level=None)
    try:
        if not write:
            db.execute("PRAGMA query_only=ON")
        need(db.execute("PRAGMA application_id").fetchone()[0] == APPLICATION)
        need(db.execute("SELECT digest FROM binding").fetchall() == [(pin_sha,)])
        return db
    except BaseException:
        db.close()
        raise


def job_snapshot(db):
    return {"schema": STATE_SCHEMA, "completed": {
                job: {"sha256": routes.sha(raw), "receipt": json.loads(raw)}
                for job, raw in db.execute("SELECT job,receipt FROM completion ORDER BY job")},
            "pending": {job: {"notice_id": event, "sequence": seq, "writer_head": head,
                              "evidence_receipt_sha256": receipt}
                        for job, event, seq, head, receipt
                        in db.execute("SELECT job,event,seq,head,receipt FROM pending ORDER BY job")}}


def observe_state(path, pin_sha):
    db = open_state(path, pin_sha)
    try:
        return job_snapshot(db)
    finally:
        db.close()


def outcome(status, count=0):
    return {"status": status, "reopened": count, "new_jobs": 0, "authorizes_action": False}


def verify_older_supersession(layout, binding, subscription, c1, c2, tick, review, dependency):
    """Recompute the older reason against the exact C2-anchored writer history."""
    enrollment = binding.enrollment
    scope = enrollment.scope
    with native.ReadOnlyStore(binding.db_path) as store, store._transaction():
        need(registry.snapshot_validator(layout, binding)(store))
        prior = store._reopen(scope, subscription.prior_receipt_sha256, lambda seq: store._row(scope, seq))
        prior_spec = inbox.validate_prior(prior, enrollment, tick)
        original, roots, original_tick = prior_spec
        need(original.committed_seq < c1.committed_seq and roots == (review,))
        old_leaf = packet_leaf(prior, scope, review, dependency, original, original_tick)
        _, old_root = prior["required"]
        # Validate C2's full prefix, not just a numeric C1 row; C1 must be
        # part of the same exact completed history.
        rows = store._prefix(routes.Cut(scope, c2.committed_seq, tick, c2.head_sha256))[:c1.committed_seq]
        need(rows[-1]["head"] == c1.head_sha256)
        heads = store._heads(rows, tick)
        active_root = heads.get(review, [])
        active_leaf = heads.get(dependency, [])
        need(len(active_root) == len(active_leaf) == 1 and active_root[0]["seq"] == old_root["seq"]
             and json.loads(active_root[0]["deps"]) == [old_leaf["seq"]]
             and original.committed_seq < active_leaf[0]["seq"] <= c1.committed_seq)
        replacement = store._evidence(active_leaf[0])
        need(replacement["kind"] in ("source", "revision") and replacement["producer"] == enrollment.producer
             and replacement["arrival_id"] != old_leaf["arrival_id"]
             and replacement["source_sha256"] != old_leaf["source_sha256"])
        observed = inbox.compare_required(
            prior, prior_spec, c1, rows, tick,
            lambda prefix, keys, when: inbox._required(store, prefix, keys, when, enrollment.producer),
        )
        need(observed == inbox.Observation(c1, tick, "SUPERSEDED_REQUIRED_DEPENDENCY"))


def admit(args):
    pin, psha = native._json_file(args.pin, 8192)
    need(psha == args.pin_sha256 and pin["schema"] == PIN_SCHEMA)
    scope = routes.Scope(**pin["scope"])
    need(scope == routes.Scope(args.tenant, args.book, args.generation)
         and pin["review"] == args.review and pin["job_id"] == args.job_id
         and routes.token(pin["dependency"]) and pin["dependency"] != args.review)
    offered = native.Frontier(args.sequence, args.writer_head)
    c1, c2, c3 = [native.Frontier(**pin[label]["frontier"]) for label in ("c1", "c2", "c3")]
    need(c1.committed_seq < c2.committed_seq < c3.committed_seq)
    matched = next((label for label, cut in (("c1", c1), ("c2", c2), ("c3", c3)) if cut == offered), None)
    if matched is None:  # unmatched head is not a historical receipt or a duplicate
        return outcome("WITHHELD_UNVERIFIED")
    need(args.notice_id == pin[matched]["notice_id"])
    layout = registry.load_layout(args.layout, pin["layout_sha256"])
    binding = registry.resolve(layout, pin["shard"])
    sub = inbox.load_subscription(args.subscription, pin["subscription_sha256"])
    tick = pin["effective_tick"]
    need(sub.layout_sha256 == layout.sha256 and sub.shard == pin["shard"]
         and sub.prior_receipt_sha256 == pin["prior_receipt_sha256"] and sub.consumer == pin["consumer"]
         and binding.enrollment.scope == scope and binding.enrollment.effective_tick == tick
         and binding.enrollment.roots == (args.review,)
         and all(f in binding.enrollment.publications for f in (c1, c2, c3)))
    state_identity = registry._identity(args.jobs)
    for path in (args.inbox, args.subscription, args.layout, args.pin, binding.db_path, binding.publication_path):
        need(registry._identity(path) != state_identity)
    events = inbox.list_events(args.inbox, sub)["events"]
    event = next((e for e in events if e["event_id"] == args.notice_id), None)
    expected_id = digest({"schema": inbox.EVENT, "consumer": sub.consumer, "shard": sub.shard,
                          "prior_receipt_sha256": sub.prior_receipt_sha256,
                          "scope_layout_sha256": sub.layout_sha256, "frontier": asdict(offered)})
    need(event is not None and event["schema"] == inbox.EVENT and args.notice_id == expected_id
         and event["invalidated_frontier"] == asdict(offered) and event["observed_effective_tick"] == tick
         and event["delivery_state"] == "PENDING")
    reason = event["reason"]
    older_superseded = matched == "c1" and reason == "SUPERSEDED_REQUIRED_DEPENDENCY"
    need(reason == "REQUIRED_EVIDENCE_CHANGED" or older_superseded)

    def checked_state(s):
        completion = s["completed"][args.job_id]["receipt"]
        need(completion["receipt_sha256"] == pin["completed_receipt_sha256"])
        prior_leaf = packet_leaf(completion, scope, args.review, pin["dependency"], c2, tick)
        pending = s["pending"].get(args.job_id)
        if pending is not None:
            need(pending["notice_id"] == args.notice_id
                 and pending["sequence"] == c3.committed_seq and pending["writer_head"] == c3.head_sha256)
        return prior_leaf, pending

    saved_statement = observe_state(args.jobs, psha)
    # Historical and exact-completion duplicate do not rely on or alter pending state.
    if matched != "c3":
        completion = saved_statement["completed"][args.job_id]["receipt"]
        need(completion["receipt_sha256"] == pin["completed_receipt_sha256"])
        packet_leaf(completion, scope, args.review, pin["dependency"], c2, tick)
        if older_superseded:
            verify_older_supersession(layout, binding, sub, c1, c2, tick, args.review, pin["dependency"])
        return outcome("HISTORICAL_PENDING" if matched == "c1" else "DUPLICATE_COMPLETED")

    old_leaf, pending = checked_state(saved_statement)
    current = entrypoints.read_shard(layout, pin["shard"])
    need(current["schema"] == native.READ_SCHEMA and current["authorizes_action"] is False
         and current["status"] == "RESOLVED")
    proof = current["packet"]
    new_leaf = packet_leaf(proof, scope, args.review, pin["dependency"], c3, tick)
    need(new_leaf["seq"] > c2.committed_seq and new_leaf["arrival_id"] != old_leaf["arrival_id"]
         and new_leaf["source_sha256"] != old_leaf["source_sha256"])
    if pending is not None:
        need(pending["evidence_receipt_sha256"] == proof["receipt_sha256"])
        return outcome("DUPLICATE_PENDING")
    need(registry._identity(args.jobs) == state_identity)
    db = open_state(args.jobs, psha, write=True)
    try:
        db.execute("BEGIN IMMEDIATE")
        _, pending = checked_state(job_snapshot(db))
        if pending is not None:
            need(pending["evidence_receipt_sha256"] == proof["receipt_sha256"])
            db.execute("ROLLBACK")
            return outcome("DUPLICATE_PENDING")
        db.execute("INSERT INTO pending VALUES (?,?,?,?,?)",
                   (args.job_id, args.notice_id, c3.committed_seq, c3.head_sha256, proof["receipt_sha256"]))
        db.execute("COMMIT")
        return outcome("REOPENED_PENDING", 1)
    finally:
        db.close()


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    sub = parser.add_subparsers(dest="verb", required=True)
    show = sub.add_parser("read-jobs", allow_abbrev=False)
    apply = sub.add_parser("present", allow_abbrev=False)
    for cmd in (show, apply):
        cmd.add_argument("--jobs", type=Path, required=True)
        cmd.add_argument("--pin-sha256", required=True)
    for name in ("layout", "subscription", "inbox", "pin"):
        apply.add_argument("--" + name, type=Path, required=True)
    for name in ("tenant", "book", "generation", "review", "job-id", "notice-id", "writer-head"):
        apply.add_argument("--" + name, required=True)
    apply.add_argument("--sequence", required=True, type=int)
    args = parser.parse_args(argv)
    try:
        result = (observe_state(args.jobs, args.pin_sha256) if args.verb == "read-jobs" else admit(args))
    except ERRORS:
        result = outcome("WITHHELD_UNVERIFIED")
    print(routes.raw_json(result).decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
