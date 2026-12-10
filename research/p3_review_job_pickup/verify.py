"""Author acceptance of the real CLI in fresh processes with scoped read audits."""
from dataclasses import asdict
import json
from pathlib import Path
import select
import sqlite3
import subprocess
import sys
import tempfile

from . import fixture, read
from ..decision_memory_routes import routes
from ..memory_required_context import inbox
from ..p3_review_job_state import state

MODULE = "research.p3_review_job_pickup.read"
AUDIT = r"""
import json, os, runpy, sqlite3, sys
from pathlib import Path
from research.memory_book_shards import entrypoints
from research.memory_native_tool import server as native
from research.memory_native_required_delivery import delivery
from research.memory_publication import publisher
from research.memory_required_context import inbox
from research.p3_review_job_state import state
root = Path(sys.argv.pop(1))
pause = sys.argv.pop(1) == '1'
allowed = {
    (root / 'jobs.sqlite').as_uri() + '?mode=ro': 'jobs',
    (root / 'memory/host/pending.sqlite').as_uri() + '?mode=ro': 'notice',
    (root / 'memory/books/map-drawers/writer.sqlite').as_uri() + '?mode=ro': 'source',
}
stats = dict(opens=[], source_calls=0, job_reads=[], notice_reads=[], writes_blocked=0)
def deny(*a, **kw):
    stats['writes_blocked'] += 1
    raise AssertionError('forbidden observer API')
state.admit = state.observe_state = state.job_snapshot = deny
inbox.observe = inbox.record_observation = inbox.acknowledge = inbox.list_events = deny
delivery.offer = entrypoints.publish_shard = publisher.publish = native.ReadOnlyStore.reopen = deny
real_source = entrypoints.read_shard
def audited_source(*a, **kw):
    stats['source_calls'] += 1
    result = real_source(*a, **kw)
    if pause:
        assert result['status'] == 'RESOLVED'
        print('PROOF_READ; CONTROLLER MAY CHANGE JOB', file=sys.stderr, flush=True)
        assert sys.stdin.readline() == 'RESAMPLE\n'
    return result
entrypoints.read_shard = audited_source
connect = sqlite3.connect
def audited_connect(db_uri, *a, **kw):
    role = allowed.get(str(db_uri))
    if role is None:
        raise AssertionError('unenrolled or writable SQLite open: ' + str(db_uri))
    db = connect(db_uri, *a, **kw)
    stats['opens'].append(role)
    def authorize(action, table, field, *_):
        if action in (sqlite3.SQLITE_INSERT, sqlite3.SQLITE_UPDATE, sqlite3.SQLITE_DELETE,
                      sqlite3.SQLITE_ATTACH, sqlite3.SQLITE_DETACH):
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK
    db.set_authorizer(authorize)
    if role in ('jobs', 'notice'):
        def trace(stmt):
            if stmt.startswith('SELECT '):
                stats[('job' if role == 'jobs' else 'notice') + '_reads'].append(stmt)
        db.set_trace_callback(trace)
    return db
sqlite3.connect = audited_connect
def on_audit(event, args):
    if event == 'open':
        path, _, flags = args
        if flags & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC):
            raise AssertionError('observer Python write-open attempted')
        if isinstance(path, str) and path.startswith(str(root / 'foreign') + '/'):
            raise AssertionError('foreign Memory open attempted')
    if event.startswith(('socket.', 'subprocess.')) or event in {
            'os.remove','os.rename','os.mkdir','os.rmdir','os.link','os.symlink','os.chmod','os.truncate'}:
        raise AssertionError('unexpected observer effect: ' + event)
sys.addaudithook(on_audit)
try:
    runpy.run_module('research.p3_review_job_pickup.read', run_name='__main__')
except SystemExit as err:
    if err.code != 0:
        raise
    print(json.dumps(stats, sort_keys=True), file=sys.stderr)
"""


def snapshot(root):
    result = {}
    for p in root.rglob("*"):
        if p.is_file():
            st = p.stat()
            result[str(p.relative_to(root))] = (routes.sha(p.read_bytes()), st.st_ino, st.st_mode, st.st_mtime_ns)
    return result


def controlled_job_read(f):
    return state.observe_state(f["jobs"], f["manifest"]["jobs_binding_sha256"])


def controlled_notice_read(f):
    sub = inbox.load_subscription(f["subpath"], f["sub_sha"])
    return inbox.list_events(f["notice"], sub)["events"]


def cli_options(f, case):
    identity = asdict(fixture.SCOPE)
    job = fixture.JOB
    if case == "wrong_book":
        identity["book"] = "different-book"
    if case in ("wrong_job", "foreign_job"):
        job = fixture.SIBLING
    return {**identity, "job-id": job, "review": fixture.REVIEW, "enrollment": f["enrollment"],
            "enrollment-sha256": (routes.sha(b"untrusted enrollment") if case == "untrusted_enrollment"
                                  else f["enrollment_sha"]), "frontier-sha256": f["frontier_sha"]}


def invoke(f, case):
    flags = [v for key, value in cli_options(f, case).items() for v in ("--" + key, str(value))]
    pause = case == "staged_job_transition"
    cmd = [sys.executable, "-B", "-c", AUDIT, str(f["root"]), str(int(pause)), *flags]
    if not pause:
        run = subprocess.run(cmd, check=True, capture_output=True, timeout=12, text=True)
        return json.loads(run.stdout), json.loads(run.stderr), None
    with subprocess.Popen(cmd, stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                          text=True) as child:
        try:
            fixture.require(bool(select.select([child.stderr], [], [], 12)[0]),
                            "did not reach staged proof barrier")
            order = [child.stderr.readline().strip()]
            fixture.require(order == ["PROOF_READ; CONTROLLER MAY CHANGE JOB"], str(order))
            with sqlite3.connect(f["jobs"]) as controller:
                affected = controller.execute("DELETE FROM pending WHERE job=?", (fixture.JOB,)).rowcount
                fixture.require(affected == 1, "fixture-only job transition did not change its exact row")
            order.append("CONTROLLER COMMITTED EXACT PENDING ROW REMOVAL")
            out, err = child.communicate("RESAMPLE\n", timeout=12)
            fixture.require(child.returncode == 0, err)
            order.append("FRESH SCOPED JOB SAMPLE REFUSED HANDOFF")
            return json.loads(out), json.loads(err), order
        finally:
            if child.poll() is None:
                child.kill()
                child.wait()


def verify(case, expected, *, later=None):
    with tempfile.TemporaryDirectory(prefix="og-fictional-map-pickup-") as temp:
        f = fixture.prepare(temp, later=later, case=case)
        start_job, start_notice = controlled_job_read(f), controlled_notice_read(f)
        before = snapshot(f["root"])
        result, audit, order = invoke(f, case)
        after = snapshot(f["root"])
        finish_job, finish_notice = controlled_job_read(f), controlled_notice_read(f)
        fixture.require(result["status"] == expected and result["authorizes_action"] is False, (case, result))
        fixture.require(fixture.SIBLING not in json.dumps(result), "sibling leaked")
        fixture.require(audit["writes_blocked"] == 0, "observer attempted a forbidden API")
        own_job = "'" + fixture.JOB + "'"
        fixture.require(all("WHERE job=" + own_job in stmt for stmt in audit["job_reads"]
                            if "FROM pending" in stmt or "FROM completion" in stmt), "unscoped job read")
        own_notice = "'" + f["manifest"]["notice_id"] + "'"
        fixture.require(all("WHERE event_id=" + own_notice in stmt for stmt in audit["notice_reads"]
                            if "FROM events" in stmt), "unscoped inbox read")
        fixture.require(start_notice == finish_notice == f["stored"]
                        and finish_job["completed"] == start_job["completed"], "notice or completion changed")
        changed_files = sorted(k for k in before.keys() | after.keys() if before.get(k) != after.get(k))
        if order:
            fixture.require(changed_files == ["jobs.sqlite"] and finish_job["pending"] == {
                            fixture.SIBLING: start_job["pending"][fixture.SIBLING]},
                            "change exceeded controller's one allowed row")
            fixture.require(audit["opens"].count("jobs") == 2 and audit["source_calls"] == 1,
                            "no fresh resample after actual proof read")
        else:
            fixture.require(not changed_files and start_job == finish_job, "unexpected observer file change")
        if expected == "VERIFIED_PICKUP":
            fixture.require(result["job_id"] == fixture.JOB and result["notice_id"] == f["manifest"]["notice_id"]
                            and result["job_status"] == "pending"
                            and result["current_proof"] == f["pending_proof"]
                            and result["current_cut"] == f["pending_proof"]["cut"]
                            and result["changed_source"] == f["pending_proof"]["required"][0]
                            and result["historical_completion"] == {"status": "historical",
                                                                  "receipt": f["historical"]},
                            "inexact job, history, current proof or changed source")
        elif expected == "WITHHELD_UNVERIFIED":
            fixture.require(result == read.REFUSAL, "generic refusal leaked details")
        else:
            fixture.require(result == {"status": expected, "authorizes_action": False,
                                       "job_id": fixture.JOB, "job_status": "pending",
                                       "notice_id": f["manifest"]["notice_id"],
                                       "message": "current evidence unavailable"}, "proof leaked")
        if case in {"wrong_book", "wrong_job", "foreign_job", "untrusted_enrollment"}:
            fixture.require(audit["opens"] == [] and audit["source_calls"] == 0,
                            "scope denial was not before database reads")
        if case == "later_identical":
            fixture.require([row["quote"] for row in f["packets"][3]["required"]] ==
                            [row["quote"] for row in f["pending_proof"]["required"]]
                            and f["packets"][3]["cut"] != f["pending_proof"]["cut"]
                            and audit["source_calls"] == 0, "wrong same-words C4 control")
        if case in {"exact", "foreign_receipt", "current_oracle_stale", "staged_job_transition"}:
            fixture.require(audit["opens"].count("source") == 1 and audit["source_calls"] == 1,
                            "expected one real fresh stock source read")
        return {"case": case, "result": result, "audit": audit, "controller_order": order,
                "changed_files": changed_files, "job_completion_and_notice_verified_unchanged": True,
                "ordinary_fixture_bytes_unchanged": not changed_files,
                "pinned_enrollment_sha256": f["enrollment_sha"], "pinned_enrollment": f["manifest"],
                "pinned_frontier_sha256": f["frontier_sha"], "independent_fixture_frontier": f["frontier"],
                "exact_preexisting_notice_ids_states": [(e["event_id"], e["delivery_state"]) for e in start_notice]}


def run():
    v, u, w = "VERIFIED_PICKUP", "CURRENT_EVIDENCE_UNAVAILABLE", "WITHHELD_UNVERIFIED"
    cases = [
        ("exact", v, None), ("later_identical", u, "identical"), ("later_withdrawn", u, "withdrawn"),
        ("unreadable_source", u, None), ("missing_frontier", u, None), ("untrusted_frontier", u, None),
        ("wrong_frontier_scope", u, None), ("foreign_receipt", u, None),
        ("current_oracle_stale", u, "identical"), ("wrong_book", w, None),
        ("wrong_job", w, None), ("foreign_job", w, None), ("wrong_notice", w, None),
        ("row_mismatch", w, None), ("untrusted_enrollment", w, None),
        ("staged_job_transition", w, None),
    ]
    return {"schema": "og.review-job-pickup.author-observations/v1", "cases": [
        verify(case, result, later=later) for case, result, later in cases]}


if __name__ == "__main__":
    print(json.dumps(run(), sort_keys=True, indent=2))
