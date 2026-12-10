"""A scoped, fictional long Memory handoff; no provider, order, or action route."""

import argparse
from contextlib import closing
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent / name) for name in ("memory_source_intake", "decision_memory_routes")]

from intake import Enrollment, Event, Intake, Span
from routes import Scope


ROOT = "transfer-basis"
QUERY = "parcel morning progress transfer"
MAIN = Scope("fictional-review", "east-desk", "g1")
PEER = Scope("fictional-review", "west-desk", "g1")
PRODUCER = "fictional-bulletin"
EFFECTIVE = 80
BUDGET = 2048
WORKERS = {"original": "reader-a", "replacement": "reader-b", "successor": "reader-c"}
EXPECTED = HERE / "expected.json"


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def digest(content):
    return hashlib.sha256(content).hexdigest()


def need(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def add(svc, scope, arrival, key, body, kind="source", target=None, deps=()):
    b = body.encode()
    result = svc.ingest(Event(scope=scope, producer=PRODUCER, arrival_id=arrival, claim_key=key,
                              body=body, kind=kind, span=Span(0, len(b), digest(b)),
                              target_arrival_id=target, requires=deps))
    need(result.status == "APPLIED" and result.ref is not None, f"intake refused {arrival}: {result}")
    return result.ref


def publish(path, cut):
    """Test-harness publication pointer, not implementation of host publication."""
    path.write_bytes(wire(asdict(cut)))


def read_current(svc, path, want_archive=False):
    head = svc.store.capture(MAIN, EFFECTIVE)
    if path.read_bytes() != wire(asdict(head)):
        return {"schema": "og.local-publication-gate/v1", "cut": asdict(head),
                "roots": [ROOT], "authorizes_action": False, "status": "REQUIRED_UNAVAILABLE",
                "reason": "PUBLICATION_LAG", "required": [], "optional": []}
    packet = svc.read_current(EFFECTIVE, (ROOT,), QUERY, byte_budget=BUDGET,
                              optional_limit=0, archive=want_archive)
    need(packet["cut"] == asdict(head), "a concurrent source change is outside this sequential fixture")
    return packet


class Journal:
    """Actual local source reads at the named cut; receipts never become evidence."""

    def __init__(self, db, path, sources):
        self.db, self.path, self.sources = db, path, sources
        self.hash = hashlib.sha256()
        self.counts = {}
        self.scope_reads = {"east-desk": 0, "west-desk": 0}

    def record(self, phase, cut, n=400):
        need(phase not in self.counts, "duplicate phase")
        with closing(sqlite3.connect(self.db.as_uri() + "?mode=ro", uri=True)) as con, self.path.open("ab") as log:
            con.execute("PRAGMA query_only=ON")
            for i in range(n):
                scope = PEER if i % 7 == 0 else MAIN
                refs = self.sources[scope]
                expect_arrival, expect_body, seq = refs[(i * 37 + len(phase)) % len(refs)]
                row = con.execute("SELECT arrival_id, body, body_sha256 FROM occurrences WHERE scope=? AND seq=?",
                                  (scope.sql, seq)).fetchone()
                need(row == (expect_arrival, expect_body, digest(expect_body)), "lookup receipt differs from input")
                self.scope_reads[scope.book] += 1
                line = wire({"phase": phase, "ordinal": i, "book": scope.book, "seq": seq,
                             "arrival": row[0], "tool": "read_exact_occurrence", "output_sha256": row[2],
                             "observed_east_cut": cut.committed_seq}) + b"\n"
                log.write(line)
                self.hash.update(line)
        self.counts[phase] = n

    def summary(self):
        need(digest(self.path.read_bytes()) == self.hash.hexdigest(), "journal written != journal observed")
        return {"execution": "instrumented local SQLite read-only lookups; not native MCP or model-emitted calls",
                "lookups": sum(self.counts.values()), "by_phase": self.counts, "by_book": self.scope_reads,
                "journal_sha256": self.hash.hexdigest()}


def compact_summary(path, archive, last_proven, ceiling, journal):
    """Project only the historical resume pointers and the real observation prefix."""
    observed = journal.summary()
    capsule = {"mode": "modeled-summary", "historical_only": True,
               "archive_receipt": archive["receipt_sha256"],
               "last_proven_receipt": last_proven["receipt_sha256"], "last_proven_ceiling": ceiling,
               "observations_through": observed["lookups"], "observations_prefix_sha256": observed["journal_sha256"]}
    raw = wire(capsule)
    path.write_bytes(raw)
    return digest(raw)


def stage_boundary(tmp, name, archive, current, expected_cut, worker, summary=None, summary_pin=None,
                   current_receipt=None):
    spec_path = tmp / "enrollment.json"
    spec_path.write_bytes(wire({"current_cut": asdict(expected_cut), "scope": asdict(MAIN),
                                "root": ROOT, "worker": worker,
                                "archive_receipt": archive["receipt_sha256"], "planned_parcels": 20,
                                "summary_sha256": summary_pin, "current_receipt": current_receipt}))
    message = wire({"stage": name, "archive": archive, "current": current, "compacted": summary})
    proc = subprocess.run([sys.executable, "-I", "-S", "-B", str(HERE / "worker.py"), str(spec_path)],
                          input=message, capture_output=True, check=False, timeout=15)
    need(proc.returncode == 0 and not proc.stderr, f"fresh worker failed ({name}): {proc.stderr.decode()}")
    received = json.loads(proc.stdout)
    need(received.pop("input_sha256") == digest(message), "delivered bytes differ from worker receipt")
    return {**received, "input_sha256": digest(message), "input_bytes": len(message),
            "current_packet_bytes": len(wire(current)), "worker_output_sha256": digest(proc.stdout),
            "cut": expected_cut.committed_seq,
            "current_status": current["status"], "current_reason": current.get("reason")}


def run(root):
    db = root / "journey.sqlite"
    publication = root / "publication.json"
    sources = {MAIN: [], PEER: []}
    journal = Journal(db, root / "tool.ndjson", sources)
    summary_path = root / "resume-summary.json"
    stages = {}
    with Intake(db, Enrollment(MAIN, PRODUCER)) as main:
        add(main, MAIN, "appendix-v1", "parcel-ceiling", "Café bulletin: verified ceiling 25 parcels.")
        add(main, MAIN, "rule-v1", "prior-condition", "Keep the night courier exception attached.")
        add(main, MAIN, "root-v1", ROOT, "Transfer review, revision one.", "decision",
            deps=("appendix-v1", "rule-v1"))
        for scope, count in ((MAIN, 480), (PEER, 160)):
            with Intake(db, Enrollment(scope, PRODUCER)) as writer:
                for i in range(count):
                    arrival = f"doc-{i:04d}"
                    body = f"Parcel morning progress transfer note {i:04d} from {scope.book}."
                    ref = add(writer, scope, arrival, arrival, body)
                    sources[scope].append((arrival, body.encode(), ref.seq))
        prior = main.store.capture(MAIN, EFFECTIVE)
        publish(publication, prior)
        archive = read_current(main, publication, want_archive=True)
        need(archive["status"] == "RESOLVED" and len(wire(archive)) <= BUDGET, "prior route invalid")
        journal.record("original", prior)
        stages["original"] = stage_boundary(root, "original", archive, archive, prior, WORKERS["original"],
                                              current_receipt=archive["receipt_sha256"])
        archived_bytes = wire(archive)
        summary_pin = compact_summary(summary_path, archive, archive,
                                      stages["original"]["current_proof"]["ceiling"], journal)

    # A new reader reopens the store. The short summary is explicitly historical and cannot authorize anything.
    with Intake(db, Enrollment(MAIN, PRODUCER)) as main:
        compacted = json.loads(summary_path.read_bytes())
        archive = main.store.reopen(MAIN, compacted["archive_receipt"])
        need(wire(archive) == archived_bytes, "resume archive changed")
        add(main, MAIN, "appendix-v2", "parcel-ceiling", "Café bulletin: verified ceiling 15 parcels.",
            "revision", target="appendix-v1")
        changed = main.store.capture(MAIN, EFFECTIVE)

        # A byte-valid archived packet offered as current must fail at this distinct enrolled cut.
        journal.record("stale_replay", changed)
        stages["stale_replay"] = stage_boundary(root, "stale_replay", archive, archive, changed,
                                                  WORKERS["replacement"], compacted, summary_pin)
        lag = read_current(main, publication)
        journal.record("publication_lag", changed)
        stages["publication_lag"] = stage_boundary(root, "publication_lag", archive, lag, changed,
                                                      WORKERS["replacement"], compacted, summary_pin)
        publish(publication, changed)
        unbound = read_current(main, publication)
        journal.record("revision_unbound", changed)
        stages["revision_unbound"] = stage_boundary(root, "revision_unbound", archive, unbound, changed,
                                                     WORKERS["replacement"], compacted, summary_pin)

        add(main, MAIN, "root-v2", ROOT, "Transfer review, revision two.", "decision",
            target="root-v1", deps=("appendix-v2", "rule-v1"))
        rebound = main.store.capture(MAIN, EFFECTIVE)
        publish(publication, rebound)
        corrected = read_current(main, publication, want_archive=True)
        # A valid same-cut packet-local hash is not the independently enrolled current receipt.
        fake = {k: v for k, v in archive.items() if k != "receipt_sha256"}
        fake["cut"] = asdict(rebound)
        fake["receipt_sha256"] = digest(wire(fake))
        journal.record("rehashed_stale", rebound)
        stages["rehashed_stale"] = stage_boundary(root, "rehashed_stale", archive, fake, rebound,
                                                   WORKERS["replacement"], compacted, summary_pin,
                                                   current_receipt=corrected["receipt_sha256"])
        journal.record("corrected", rebound)
        stages["corrected"] = stage_boundary(root, "corrected", archive, corrected, rebound,
                                             WORKERS["replacement"], compacted, summary_pin,
                                             current_receipt=corrected["receipt_sha256"])
        corrected_bytes = wire(corrected)
        summary_pin = compact_summary(summary_path, archive, corrected,
                                      stages["corrected"]["current_proof"]["ceiling"], journal)

    with Intake(db, Enrollment(MAIN, PRODUCER)) as main:
        add(main, MAIN, "appendix-v3", "parcel-ceiling", "Café bulletin: previous ceiling withdrawn.",
            "withdrawal", target="appendix-v2")
        withdrawn = main.store.capture(MAIN, EFFECTIVE)
        publish(publication, withdrawn)
        unavailable = read_current(main, publication)
        compacted = json.loads(summary_path.read_bytes())
        archive = main.store.reopen(MAIN, compacted["archive_receipt"])
        journal.record("withdrawn", withdrawn)
        stages["withdrawn"] = stage_boundary(root, "withdrawn", archive, unavailable, withdrawn,
                                             WORKERS["successor"], compacted, summary_pin)
        need(wire(main.store.reopen(MAIN, archive["receipt_sha256"])) == archived_bytes, "archive rewritten")
        need(wire(main.store.reopen(MAIN, corrected["receipt_sha256"])) == corrected_bytes,
             "correction archive rewritten")
        need(main.store.reopen(PEER, archive["receipt_sha256"]) is None, "foreign archive visible")
        producer_rows = {scope.book: main.store.capture(scope, EFFECTIVE).committed_seq
                         for scope in sources}
    graded = json.loads(EXPECTED.read_bytes())
    keys = ("earlier_basis", "current_proof", "next_step")
    for stage, item in stages.items():
        item["checks"] = {key: item[key] == graded[stage][key] for key in keys}
        need(all(item["checks"].values()), f"operator answer mismatch at {stage}: {item}")
    return {"schema": "og.long-memory-handoff/v1", "authorizes_action": False, "used_model": False,
            "compaction": "historical summary modeled; actual native OpenCode compaction proven separately",
            "packet_budget_bytes": BUDGET, "source_documents": {scope.book: len(rows) for scope, rows in sources.items()},
            "committed_occurrences": producer_rows, "recorded_tool_observations": journal.summary(),
            "process_invocations": len(stages), "worker_identities": list(WORKERS.values()),
            "archive_unchanged": True, "corrected_archive_unchanged": True, "foreign_archive_unavailable": True,
            "stage_order": list(stages), "stages": stages}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="og-long-memory-run-") as d:
        print(json.dumps(run(Path(d)), sort_keys=True, ensure_ascii=False, indent=2))
