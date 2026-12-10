"""Read-only pickup of one enrolled fictional pending review; no action authority."""
import argparse
from dataclasses import asdict
import json
from pathlib import Path

from ..decision_memory_routes import routes
from ..memory_book_shards import entrypoints, registry
from ..memory_native_tool import server as native
from ..memory_required_context import inbox
from ..p3_review_job_state.state import ERRORS, digest, need, open_state, packet_leaf

ENROLLMENT = "og.review-job-pickup.enrollment/v1"
FRONTIER = "og.review-job-pickup.frontier/v1"
REFUSAL = {"status": "WITHHELD_UNVERIFIED", "authorizes_action": False}


def pinned(path, expected, schema, fields, limit=8192):
    value, actual = native._json_file(path, limit)
    native._fields(value, "schema " + fields)
    need(registry._proof(expected) and actual == expected and value["schema"] == schema)
    return value


def enrolled_path(root, relative):
    need(type(relative) is str)
    rel = Path(relative)
    need(not rel.is_absolute() and all(routes.token(part) and part not in (".", "..") for part in rel.parts)
         and 1 <= len(rel.parts) <= 6 and str(rel) == relative)
    p = root
    for component in rel.parts[:-1]:
        p = p / component
        registry._identity(p, directory=True)
    return root / rel


def sample(path, identity, storage_pin, job_id):
    need(registry._identity(path) == identity
         and not any(path.with_name(path.name + suffix).exists() for suffix in ("-wal", "-shm")))
    db = open_state(path, storage_pin)
    try:
        need(db.execute("PRAGMA journal_mode").fetchone() == ("delete",))
        db.execute("BEGIN")
        row = db.execute("SELECT event,seq,head,receipt FROM pending WHERE job=?", (job_id,)).fetchone()
        completion = db.execute("SELECT receipt FROM completion WHERE job=?", (job_id,)).fetchone()
        need(row is not None and completion is not None and type(completion[0]) is bytes
             and 0 < len(completion[0]) <= 16384 and registry._identity(path) == identity)
        return row, completion[0]
    finally:
        db.close()


def verify_notice(path, sub, event_id, frontier, tick):
    expected = digest({"schema": inbox.EVENT, "consumer": sub.consumer, "shard": sub.shard,
                       "prior_receipt_sha256": sub.prior_receipt_sha256,
                       "scope_layout_sha256": sub.layout_sha256, "frontier": asdict(frontier)})
    need(event_id == expected)
    db = inbox._connect(inbox._checked_path(path), sub)
    try:
        row = db.execute(
            "SELECT event_id,seq,head,tick,reason,acknowledged FROM events WHERE event_id=?",
            (event_id,),
        ).fetchone()
        need(row is not None and tuple(row) == (event_id, frontier.committed_seq,
            frontier.head_sha256, tick, "REQUIRED_EVIDENCE_CHANGED", 0))
    finally:
        db.close()


def fresh(root, pin, frontier_digest, scope, pending, old_cut, old_leaf):
    tick, review = pin["effective_tick"], pin["review"]
    current = pinned(enrolled_path(root, pin["frontier_path"]), frontier_digest, FRONTIER,
                     "scope shard layout_sha256 committed_seq head_sha256 effective_tick")
    need(current["scope"] == asdict(scope) and current["shard"] == pin["shard"]
         and current["layout_sha256"] == pin["layout_sha256"] and current["effective_tick"] == tick)
    actual = native.Frontier(current["committed_seq"], current["head_sha256"])
    # Identical wording at a newer cut does not bind this pending job.
    need(actual == pending)
    layout = registry.load_layout(enrolled_path(root, pin["layout_path"]), pin["layout_sha256"])
    binding = registry.resolve(layout, pin["shard"])
    enrollment = binding.enrollment
    need(enrollment.scope == scope and enrollment.effective_tick == tick
         and enrollment.roots == (review,) and enrollment.optional_limit == 0
         and old_cut in enrollment.publications and actual in enrollment.publications)
    envelope = entrypoints.read_shard(layout, pin["shard"])
    need(envelope["schema"] == native.READ_SCHEMA and envelope["status"] == "RESOLVED"
         and envelope["authorizes_action"] is False)
    proof = envelope["packet"]
    leaf = packet_leaf(proof, scope, review, pin["dependency"], actual, tick)
    need(proof["receipt_sha256"] == pin["evidence_receipt_sha256"] and proof["optional"] == []
         and all(row["producer"] == enrollment.producer for row in proof["required"])
         and leaf["seq"] > old_cut.committed_seq and leaf["arrival_id"] != old_leaf["arrival_id"]
         and leaf["source_sha256"] != old_leaf["source_sha256"])
    return proof, leaf


def pickup(args):
    pin = pinned(args.enrollment, args.enrollment_sha256, ENROLLMENT,
                 "scope review job_id shard dependency layout_path layout_sha256 subscription_path "
                 "subscription_sha256 inbox_path jobs_path jobs_binding_sha256 frontier_path "
                 "effective_tick notice_id pending completion completed_receipt_sha256 "
                 "evidence_receipt_sha256")
    scope = routes.Scope(args.tenant, args.book, args.generation)
    need(pin["scope"] == asdict(scope) and pin["review"] == args.review and pin["job_id"] == args.job_id
         and all(routes.token(pin[k]) for k in ("review", "job_id", "shard", "dependency"))
         and pin["dependency"] != pin["review"] and routes.valid_tick(pin["effective_tick"])
         and all(registry._proof(pin[k]) for k in ("notice_id", "layout_sha256", "subscription_sha256",
                 "jobs_binding_sha256", "completed_receipt_sha256", "evidence_receipt_sha256")))
    tick = pin["effective_tick"]
    native._fields(pin["pending"], "committed_seq head_sha256")
    native._fields(pin["completion"], "committed_seq head_sha256")
    pending, old_cut = (native.Frontier(**pin[k]) for k in ("pending", "completion"))
    need(pending.committed_seq > old_cut.committed_seq)
    root = args.enrollment.parent.resolve(strict=True)
    jobs = enrolled_path(root, pin["jobs_path"])
    identity = registry._identity(jobs)
    row, raw = initial = sample(jobs, identity, pin["jobs_binding_sha256"], args.job_id)
    event_id = pin["notice_id"]
    need(row == (event_id, pending.committed_seq, pending.head_sha256, pin["evidence_receipt_sha256"]))
    history = json.loads(raw, object_pairs_hook=native._pairs)
    old_leaf = packet_leaf(history, scope, args.review, pin["dependency"], old_cut, tick)
    need(history["receipt_sha256"] == pin["completed_receipt_sha256"] and history["optional"] == []
         and raw == routes.raw_json(history))
    sub = inbox.load_subscription(enrolled_path(root, pin["subscription_path"]), pin["subscription_sha256"])
    need(sub.shard == pin["shard"] and sub.layout_sha256 == pin["layout_sha256"])
    notice = enrolled_path(root, pin["inbox_path"])
    verify_notice(notice, sub, event_id, pending, tick)
    bound = {"job_id": args.job_id, "notice_id": event_id, "job_status": "pending",
             "authorizes_action": False}
    try:
        proof, change = fresh(root, pin, args.frontier_sha256, scope, pending, old_cut, old_leaf)
    except ERRORS:
        proof = change = None
    # A new connection and transaction, not a reread inside the first snapshot.
    # Later transitions after this sample and cross-store atomicity are not proved.
    need(sample(jobs, identity, pin["jobs_binding_sha256"], args.job_id) == initial)
    verify_notice(notice, sub, event_id, pending, tick)
    if proof is None:
        return {**bound, "status": "CURRENT_EVIDENCE_UNAVAILABLE", "message": "current evidence unavailable"}
    return {**bound, "status": "VERIFIED_PICKUP",
            "historical_completion": {"status": "historical", "receipt": history},
            "current_cut": proof["cut"], "current_proof": proof, "changed_source": change}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--enrollment", type=Path, required=True, help="fixture runner only: pinned enrollment")
    parser.add_argument("--enrollment-sha256", required=True, help="fixture runner's independent expected pin")
    parser.add_argument("--frontier-sha256", required=True, help="fixture runner's independent expected pin")
    for item in ("tenant", "book", "generation", "review", "job-id"):
        parser.add_argument("--" + item, required=True)
    try:
        result = pickup(parser.parse_args(argv))
    except ERRORS:
        result = REFUSAL
    print(routes.raw_json(result).decode("utf-8"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
