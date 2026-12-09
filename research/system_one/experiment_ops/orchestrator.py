#!/usr/bin/env python3
"""Deterministic, simulated-only coordinator. Uses no credentials or network."""

import argparse
import concurrent.futures
import contextlib
import fcntl
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import sys
import time

LANES = ("harness", "playbook", "synthetic-data")
ROLES = {"author": "sim-author", "assessor": "sim-assessor"}
TERMINAL = ("complete", "failed", "blocked")
MAX_WORKERS = 4
MAX_TASKS = 100


class InvalidPlan(ValueError):
    pass


def canonical(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"))


def load_manifest(path):
    manifest = json.loads(Path(path).read_text())
    if not isinstance(manifest, dict) or set(manifest) != {"schema", "tasks"} or type(manifest["schema"]) is not int or manifest["schema"] != 1:
        raise InvalidPlan("Expected schema 1 with only a tasks array.")
    items = manifest["tasks"]
    if not isinstance(items, list) or not 1 <= len(items) <= MAX_TASKS:
        raise InvalidPlan("Invalid task count.")
    tasks = {}
    for item in items:
        if not isinstance(item, dict) or set(item) != {"id", "depends_on"}:
            raise InvalidPlan("Task fields must be id and depends_on.")
        tid = item["id"]
        if not isinstance(tid, str) or not re.fullmatch(r"(harness|playbook|synthetic-data)\.[0-9]{2}\.(author|assessor)", tid):
            raise InvalidPlan("Invalid typed task ID.")
        deps = item["depends_on"]
        if not isinstance(deps, list) or any(not isinstance(d, str) for d in deps) or len(set(deps)) != len(deps):
            raise InvalidPlan("Invalid dependencies.")
        if tid in tasks:
            raise InvalidPlan("Duplicate task ID.")
        tasks[tid] = deps
    for tid, deps in tasks.items():
        if any(dep not in tasks for dep in deps):
            raise InvalidPlan("Unknown dependency: " + tid)
        if tid.endswith(".assessor") and deps != [tid.rsplit(".", 1)[0] + ".author"]:
            raise InvalidPlan("Assessor must depend only on its corresponding author: " + tid)
    visiting, done = set(), set()
    def visit(tid):
        if tid in visiting:
            raise InvalidPlan("Cyclic dependencies.")
        if tid not in done:
            visiting.add(tid)
            for dep in tasks[tid]:
                visit(dep)
            visiting.remove(tid)
            done.add(tid)
    for tid in tasks:
        visit(tid)
    return tasks


@contextlib.contextmanager
def exclusive(db):
    """Prevent concurrent orchestrators, including across crash recovery."""
    with open(str(Path(db).resolve()) + ".lock", "a") as lock:
        try:
            fcntl.flock(lock, fcntl.LOCK_EX | fcntl.LOCK_NB)
        except BlockingIOError as exc:
            raise InvalidPlan("Another coordinator is using this database.") from exc
        yield


@contextlib.contextmanager
def database(db):
    c = sqlite3.connect(db)
    try:
        c.execute("PRAGMA journal_mode=WAL")
        c.execute("PRAGMA synchronous=FULL")
        c.executescript("""
        CREATE TABLE IF NOT EXISTS plan (digest TEXT NOT NULL, max_attempts INTEGER NOT NULL);
        CREATE TABLE IF NOT EXISTS tasks (
          id TEXT PRIMARY KEY, status TEXT NOT NULL, attempts INTEGER NOT NULL DEFAULT 0,
          artifact TEXT, detail TEXT);
        CREATE TABLE IF NOT EXISTS planner_audit (
          seq INTEGER PRIMARY KEY, applied_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,
          proposal TEXT NOT NULL);
        """)
        yield c
    finally:
        c.close()


def fingerprint(data):
    return hashlib.sha256(canonical(data).encode()).hexdigest()


def init(c, tasks, max_attempts):
    digest = fingerprint(tasks)
    old = c.execute("SELECT digest, max_attempts FROM plan").fetchone()
    if old is not None and old != (digest, max_attempts):
        raise InvalidPlan("Frozen plan/retry policy mismatch. Use a new database for plan revisions.")
    if old is None:
        with c:
            c.execute("INSERT INTO plan VALUES (?,?)", (digest, max_attempts))
            c.executemany("INSERT INTO tasks (id,status) VALUES (?,'pending')", [(tid,) for tid in tasks])


def simulate(tid, dependency_artifact, inject_failure=False, inject_delay=0.0):
    role = tid.rsplit(".", 1)[1]
    time.sleep(inject_delay)
    if inject_failure:
        return "retry", None, "synthetic transient failure"
    if role == "author":
        return "complete", {
            "worker": ROLES[role], "source_id": "dummy:" + tid, "synthetic": True,
        }, None
    want = "dummy:" + tid.rsplit(".", 1)[0] + ".author"
    if not isinstance(dependency_artifact, dict) or dependency_artifact != {
        "worker": ROLES["author"], "source_id": want, "synthetic": True,
    }:
        return "failed", None, "missing or inconsistent simulated author artifact"
    return "complete", {
        "worker": ROLES[role], "source_id": want, "check": "dummy lineage only",
        "synthetic": True,
    }, None


def rows(c):
    return {tid: dict(status=state, attempts=n, artifact=json.loads(a) if a else None, detail=d)
            for tid, state, n, a, d in c.execute("SELECT id,status,attempts,artifact,detail FROM tasks ORDER BY id")}


def change(c, tid, status, *, artifact=None, detail=None, increment=0):
    with c:
        c.execute("UPDATE tasks SET status=?,artifact=?,detail=?,attempts=attempts+? WHERE id=?",
                  (status, canonical(artifact) if artifact is not None else None, detail, increment, tid))


def planner_context(c, tasks, resume_quota=False):
    manifest_digest = fingerprint(tasks)
    if c.execute("SELECT digest FROM plan").fetchone() != (manifest_digest,):
        raise InvalidPlan("Frozen plan mismatch.")
    view = rows(c)
    try:
        audit_count = c.execute("SELECT COUNT(*) FROM planner_audit").fetchone()[0]
    except sqlite3.OperationalError:
        # Read-only context also works on pilot databases created before planner support.
        if c.execute("SELECT name FROM sqlite_master WHERE name='planner_audit'").fetchone() is not None:
            raise
        audit_count = 0
    return {
        "schema": 1,
        "manifest_digest": manifest_digest,
        "state_digest": fingerprint({"tasks": view, "audit_count": audit_count,
                                     "resume_quota": resume_quota}),
        "priority": [tid for tid, task in view.items()
                     if task["status"] in (("pending", "quota_deferred") if resume_quota else ("pending",))
                     and all(view[d]["status"] == "complete" for d in tasks[tid])],
    }


def unique_json_keys(items):
    result = {}
    for key, val in items:
        if key in result:
            raise InvalidPlan("Duplicate JSON field.")
        result[key] = val
    return result


def apply_proposal(c, tasks, proposal_path, resume_quota):
    with Path(proposal_path).open("rb") as source:
        raw = source.read(65537)
    if len(raw) > 65536:
        raise InvalidPlan("Planner proposal is too large.")
    proposal = json.loads(raw, object_pairs_hook=unique_json_keys)
    context = planner_context(c, tasks, resume_quota)
    if not isinstance(proposal, dict) or set(proposal) != set(context):
        raise InvalidPlan("Planner may only reorder currently eligible tasks.")
    if (type(proposal["schema"]) is not int or proposal["schema"] != 1
            or proposal["manifest_digest"] != context["manifest_digest"]
            or proposal["state_digest"] != context["state_digest"]):
        raise InvalidPlan("Stale or mismatched planner proposal.")
    order = proposal["priority"]
    if (not isinstance(order, list) or not order
            or any(not isinstance(tid, str) for tid in order)
            or sorted(order) != context["priority"]):
        raise InvalidPlan("Priority must be a permutation of currently eligible tasks.")
    with c:
        seq = c.execute("INSERT INTO planner_audit (proposal) VALUES (?)",
                        (canonical(proposal),)).lastrowid
    return order, seq


def run(c, tasks, workers, budget, retries, stop_on_quota, fail_once, delay, priority=(), resume_quota=True):
    for tid, row in rows(c).items():
        if row["status"] == "running":
            change(c, tid, "pending" if row["attempts"] < retries else "failed",
                   detail="previous process interrupted; prior attempt charged")
        elif row["status"] == "quota_deferred" and not stop_on_quota and resume_quota:
            change(c, tid, "pending", detail="explicit new invocation with simulated quota available")
    used, peak = 0, 0
    active = {}
    dispatch_order = list(priority) + sorted(set(tasks).difference(priority))
    with concurrent.futures.ThreadPoolExecutor(max_workers=workers) as pool:
        while True:
            view = rows(c)
            for tid in dispatch_order:
                row = view[tid]
                if row["status"] not in ("pending", "quota_deferred"):
                    continue
                deps = tasks[tid]
                if any(view[d]["status"] in ("failed", "blocked") for d in deps):
                    change(c, tid, "blocked", detail="dependency did not complete")
                    break
                if row["status"] == "quota_deferred" or not all(view[d]["status"] == "complete" for d in deps):
                    continue
                if stop_on_quota:
                    change(c, tid, "quota_deferred", detail="simulated route quota; no attempt launched")
                    break
                if len(active) >= workers or used >= budget:
                    continue
                change(c, tid, "running", increment=1)
                used += 1
                f = pool.submit(simulate, tid, view[deps[0]]["artifact"] if deps else None,
                                fail_once == tid and row["attempts"] == 0, delay)
                active[f] = (tid, row["attempts"] + 1)
                peak = max(peak, len(active))
            else:
                if not active:
                    break
                done, _ = concurrent.futures.wait(active, return_when=concurrent.futures.FIRST_COMPLETED)
                for f in done:
                    tid, count = active.pop(f)
                    try:
                        state, artifact, detail = f.result()
                    except Exception:
                        state, artifact, detail = "failed", None, "simulator error"
                    if state == "retry":
                        state = "pending" if count < retries else "failed"
                    change(c, tid, state, artifact=artifact, detail=detail)
                continue
            # The first scan changed a blocker or quota state. Re-evaluate dependencies.
    return used, peak


def summarize(view):
    totals = {}
    for task in view.values():
        s = task["status"]
        totals[s] = totals.get(s, 0) + 1
    return dict(simulation_only=True, totals=totals, tasks=view)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__)
    subs = p.add_subparsers(dest="command", required=True)
    launch = subs.add_parser("run")
    launch.add_argument("manifest")
    launch.add_argument("database")
    launch.add_argument("--workers", type=int, default=2, choices=range(1, MAX_WORKERS + 1))
    launch.add_argument("--budget", type=int, default=6, choices=range(1, MAX_TASKS + 1))
    launch.add_argument("--max-attempts", type=int, default=2, choices=(1, 2, 3))
    launch.add_argument("--simulate-quota", action="store_true")
    launch.add_argument("--simulate-transient", metavar="TASK_ID")
    launch.add_argument("--simulate-delay-ms", type=int, default=0, choices=range(0, 251))
    launch.add_argument("--proposal", help="Apply an eligible-task priority proposal once.")
    launch.add_argument("--resume-quota", action="store_true",
                        help="Explicitly reactivate simulated quota-deferred work when applying a proposal.")
    context = subs.add_parser("plan-context")
    context.add_argument("manifest")
    context.add_argument("database")
    context.add_argument("--resume-quota", action="store_true",
                         help="Generate a proposal context for an explicitly quota-reactivating run.")
    status = subs.add_parser("status")
    status.add_argument("database")
    a = p.parse_args(argv)
    try:
        if a.command in ("status", "plan-context"):
            path = Path(a.database).resolve()
            with contextlib.closing(sqlite3.connect(path.as_uri() + "?mode=ro", uri=True)) as c:
                c.execute("BEGIN")
                if a.command == "status":
                    print(canonical(summarize(rows(c))))
                else:
                    print(canonical(planner_context(c, load_manifest(a.manifest), a.resume_quota)))
            return 0
        tasks = load_manifest(a.manifest)
        if a.simulate_transient is not None and a.simulate_transient not in tasks:
            raise InvalidPlan("Unknown transient task.")
        if a.proposal and (a.simulate_quota or not Path(a.database).is_file()):
            raise InvalidPlan("Planner requires an existing run with simulated quota available.")
        with exclusive(a.database), database(a.database) as c:
            if a.proposal and c.execute("SELECT digest FROM plan").fetchone() is None:
                raise InvalidPlan("Planner requires an initialized run.")
            init(c, tasks, a.max_attempts)
            order, seq = apply_proposal(c, tasks, a.proposal, a.resume_quota) if a.proposal else ((), None)
            used, peak = run(c, tasks, a.workers, a.budget, a.max_attempts,
                             a.simulate_quota, a.simulate_transient, a.simulate_delay_ms / 1000,
                             order, resume_quota=a.resume_quota if a.proposal else True)
            summary = summarize(rows(c))
            summary.update(attempts_this_run=used, peak_in_flight_this_run=peak,
                           applied_proposal_sequence=seq)
            print(canonical(summary))
            if any(s in summary["totals"] for s in ("failed", "blocked")):
                return 2
            return 0
    except (ValueError, sqlite3.Error, OSError) as exc:
        print("Coordinator refused: " + str(exc), file=sys.stderr)
        return 2


if __name__ == "__main__":
    sys.exit(main())
