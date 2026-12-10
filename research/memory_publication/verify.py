"""One functional producer publish/reopen check with a real pre-replace process loss."""
import argparse
import fcntl
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

from ..memory_native_tool import server as native
from ..memory_source_intake.intake import Enrollment, Event, Intake, routes
from ..memory_source_intake.verify import selected
from .publisher import publish


LOST = 86


def need(ok, reason):
    if not ok:
        raise RuntimeError(reason)


def ack(publisher_result):
    need(publisher_result.status in ("PUBLISHED", "ALREADY_PUBLISHED") and publisher_result.publication_sha256,
         f"no publication acknowledgement: {publisher_result.status}")
    return publisher_result.publication_sha256


def crash(argv):
    db, file, pin, pointer, previous, seq, head = argv
    enrolled = native.load_enrollment(Path(file), pin)
    publish(Path(db), enrolled, Path(pointer), native.Frontier(int(seq), head), expected_previous_sha256=previous,
            before_replace=lambda: os._exit(LOST))
    return 1


def run(work):
    scope = routes.Scope("fictional-publication", "fern", "g1")
    producer = "fixture-writer"
    enrollment = Enrollment(scope, producer)

    def event(arrival, claim, kind, body, *, target=None, requires=()):
        return Event(scope, producer, arrival, claim, kind, body, selected(body, body),
                     target_arrival_id=target, requires=requires)

    stages = (
        (event("s1", "ceiling", "source", "25 g."),
         event("d1", "review", "decision", "Archived review.", requires=("s1",))),
        (event("s2", "ceiling", "revision", "15 g.", target="s1"),
         event("d2", "review", "decision", "Rebound review.", target="d1", requires=("s2",))),
    )

    def append(intake, entries):
        for e in entries:
            need(intake.ingest(e).status == "APPLIED", "fixture source append failed")
        cut = intake.store.capture(scope, 0)
        return native.Frontier(cut.committed_seq, cut.head_sha256)

    with Intake(work / "preflight.sqlite", enrollment) as preflight:
        low, high = (append(preflight, stage) for stage in stages)
    file = work / "enrollment.json"
    file.write_bytes(routes.raw_json({"schema": native.ENROLLMENT_SCHEMA, "scope": scope.__dict__,
                                      "producer": producer, "effective_tick": 0, "roots": ["review"],
                                      "query": "", "byte_budget": 16384, "optional_limit": 0,
                                      "publications": [low.__dict__, high.__dict__]}))
    pin, pointer, db = routes.sha(file.read_bytes()), work / "published.json", work / "writer.sqlite"
    enrolled = native.load_enrollment(file, pin)

    def reader():
        return native.read_current(db, enrolled, pointer)

    def real_publish(target, previous=None, initialize=False, before_replace=None):
        return publish(db, enrolled, pointer, target, expected_previous_sha256=previous, initialize=initialize,
                       lock_timeout=0.1, before_replace=before_replace)

    with Intake(db, enrollment) as writer:
        need(append(writer, stages[0]) == low, "wrong first recorded frontier")
    initial = real_publish(low, initialize=True)
    old_bytes = pointer.read_bytes()
    need(initial.status == "PUBLISHED" and routes.sha(old_bytes) == ack(initial), "initial pointer not exact")
    before = reader()
    need(before["status"] == "RESOLVED" and before["packet"]["required"][0]["quote"] == "25 g.",
         "initial publisher pointer was not usable")
    need(real_publish(high, ack(initial)).status == "FRONTIER_CHANGED" and pointer.read_bytes() == old_bytes,
         "ahead publication moved the pointer")
    with Intake(db, enrollment) as writer:
        need(append(writer, stages[1]) == high, "wrong correction frontier")
    db_before_publication = routes.sha(db.read_bytes())
    need(reader()["status"] == "PUBLICATION_LAG" and reader()["packet"] is None, "old publication served stale data")
    killed = subprocess.run([sys.executable, "-B", "-m", "research.memory_publication.verify", "--crash",
                             str(db), str(file), pin, str(pointer), ack(initial), str(high.committed_seq),
                             high.head_sha256], capture_output=True, timeout=20)
    pending = tuple(work.glob(".published.json.*.pending"))
    need(killed.returncode == LOST and len(pending) == 1 and pointer.read_bytes() == old_bytes
         and reader()["status"] == "PUBLICATION_LAG", "pre-replace process loss advanced pointer or failed injection")
    wrong_cas = real_publish(high, "8" * 64)
    need(wrong_cas.status == "PREVIOUS_PUBLICATION_MISMATCH" and pointer.read_bytes() == old_bytes,
         "wrong previous publication was accepted")

    observed = {}

    def at_replace():
        old_reader = reader()
        need(old_reader["status"] == "PUBLICATION_LAG" and old_reader["packet"] is None,
             "unpublished source was visible before replacement")
        other = real_publish(high, ack(initial))
        need(other.status == "PUBLISHER_BUSY", "competing publisher did not observe lock")
        observed["competing_publisher"] = other.status
        conn = sqlite3.connect(db.as_uri() + "?mode=rw", uri=True, isolation_level=None, timeout=0)
        try:
            try:
                conn.execute("BEGIN IMMEDIATE")
            except sqlite3.OperationalError as err:
                need(err.sqlite_errorcode & 0xFF == sqlite3.SQLITE_BUSY, "wrong writer lock outcome")
                observed["competing_sqlite_writer"] = "SQLITE_BUSY"
            else:
                conn.rollback()
                raise RuntimeError("current frontier could move before os.replace")
        finally:
            conn.close()

    with pointer.open("rb") as old_fd:
        current = real_publish(high, ack(initial), before_replace=at_replace)
        need(current.status == "PUBLISHED" and old_fd.read() == old_bytes,
             "publication rewrote the old file inode")
    high_bytes = pointer.read_bytes()
    need(routes.sha(high_bytes) == ack(current) and pending[0].read_bytes() == high_bytes
         and routes.sha(db.read_bytes()) == db_before_publication, "publisher wrote DB or activated a different pointer")
    reopened = reader()
    need(reopened["status"] == "RESOLVED" and reopened["packet"]["required"][0]["quote"] == "15 g.",
         "corrected native capture did not become readable")
    duplicate = real_publish(high, ack(initial))
    regress = real_publish(low, ack(current))
    need(duplicate.status == "ALREADY_PUBLISHED" and ack(duplicate) == ack(current)
         and regress.status == "PUBLICATION_REGRESSION" and pointer.read_bytes() == high_bytes,
         "idempotence or monotonicity failed")
    return {"schema": "og.memory-publication.dev-observation/v1", "initial_cut": low.committed_seq,
            "published_cut": high.committed_seq, "initial_quote": "25 g.", "during_wait": "PUBLICATION_LAG",
            "final_quote": "15 g.", "pre_replace_process_lost": True, "previous_inode_exact": True,
            "writer_db_exact_during_publication": True, "publication_reopen_unchanged": True,
            "duplicate": duplicate.status, "older_attempt": regress.status, "wrong_cas": wrong_cas.status,
            **observed}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--crash", nargs=7)
    a = p.parse_args()
    if a.crash:
        return crash(a.crash)
    with tempfile.TemporaryDirectory(prefix="og-publish-check-") as temp:
        print(json.dumps(run(Path(temp).resolve()), indent=2, sort_keys=True))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
