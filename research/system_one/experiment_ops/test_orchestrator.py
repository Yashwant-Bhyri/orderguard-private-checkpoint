import fcntl
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import time
import unittest


HERE = Path(__file__).resolve().parent
A = "harness.01.author"
B = "harness.01.assessor"


class CLI(unittest.TestCase):
    def setUp(self):
        self.root = tempfile.TemporaryDirectory()
        self.addCleanup(self.root.cleanup)
        self.db = Path(self.root.name, "run.sqlite")
        self.manifest = HERE / "pilot_manifest.json"

    def cli(self, *args, code=0):
        p = subprocess.run([sys.executable, "-B", str(HERE / "orchestrator.py"), *map(str, args)],
                           text=True, capture_output=True, timeout=8)
        self.assertEqual(p.returncode, code, (p.stdout, p.stderr))
        return (json.loads(p.stdout) if p.stdout else None), p.stderr

    def invoke(self, *args, code=0):
        return self.cli("run", self.manifest, self.db, *args, code=code)

    def use_plan(self, tasks):
        self.manifest = Path(self.root.name, "manifest.json")
        self.manifest.write_text(json.dumps({"schema": 1, "tasks": tasks}))

    def minimal(self):
        self.use_plan([{"id": A, "depends_on": []}, {"id": B, "depends_on": [A]}])

    def test_thirty_task_restart_no_repeat(self):
        first, _ = self.invoke("--budget", 7, "--workers", 2, "--simulate-delay-ms", 10)
        self.assertEqual(first["attempts_this_run"], 7)
        self.assertEqual(first["peak_in_flight_this_run"], 2)
        rest, _ = self.invoke("--budget", 30, "--workers", 4)
        self.assertEqual(rest["totals"], {"complete": 30})
        self.assertEqual(rest["attempts_this_run"], 23)
        self.assertTrue(all(v["attempts"] == 1 for v in rest["tasks"].values()))
        self.assertEqual(rest["tasks"][A]["artifact"]["worker"], "sim-author")
        self.assertEqual(rest["tasks"][B]["artifact"]["worker"], "sim-assessor")
        latest, _ = self.cli("status", self.db)
        self.assertEqual(latest["tasks"], rest["tasks"])
        repeat, _ = self.invoke("--budget", 30)
        self.assertEqual(repeat["attempts_this_run"], 0)

    def test_quota_costs_no_attempt(self):
        first, _ = self.invoke("--simulate-quota")
        self.assertEqual(first["totals"], {"pending": 15, "quota_deferred": 15})
        self.assertEqual(first["attempts_this_run"], 0)
        rest, _ = self.invoke("--budget", 30)
        self.assertEqual(rest["totals"], {"complete": 30})

    def test_retry_and_then_assess(self):
        self.minimal()
        result, _ = self.invoke("--simulate-transient", A)
        self.assertEqual(result["totals"], {"complete": 2})
        self.assertEqual(result["tasks"][A]["attempts"], 2)
        self.assertEqual(result["tasks"][B]["attempts"], 1)

    def test_failure_blocks_assessor(self):
        self.minimal()
        result, _ = self.invoke("--max-attempts", 1, "--simulate-transient", A, code=2)
        self.assertEqual(result["totals"], {"failed": 1, "blocked": 1})
        self.assertEqual(result["tasks"][B]["attempts"], 0)

    def test_crash_recovery_charges_attempt(self):
        self.minimal()
        self.invoke("--simulate-quota")
        with sqlite3.connect(self.db) as c:
            c.execute("UPDATE tasks SET status='running',attempts=1 WHERE id=?", (A,))
        result, _ = self.invoke()
        self.assertEqual(result["tasks"][A]["attempts"], 2)
        self.assertEqual(result["totals"], {"complete": 2})

    def test_real_kill_restarts_without_promoting_unfinished_work(self):
        self.minimal()
        proc = subprocess.Popen([sys.executable, "-B", str(HERE / "orchestrator.py"), "run",
                                 str(self.manifest), str(self.db), "--workers", "1",
                                 "--simulate-delay-ms", "250"], text=True,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE)
        try:
            deadline = time.monotonic() + 5
            found = False
            while time.monotonic() < deadline and proc.poll() is None:
                if self.db.exists():
                    try:
                        with sqlite3.connect(self.db) as c:
                            found = c.execute("SELECT status FROM tasks WHERE id=?", (A,)).fetchone() == ("running",)
                    except sqlite3.OperationalError:
                        pass
                    if found:
                        break
                time.sleep(0.005)
            self.assertTrue(found, "coordinator did not expose a running task")
        finally:
            if proc.poll() is None:
                proc.kill()
            proc.communicate(timeout=3)
        states, _ = self.cli("status", self.db)
        self.assertEqual(states["tasks"][A]["status"], "running")
        self.assertEqual(states["tasks"][B]["status"], "pending")
        result, _ = self.invoke()
        self.assertEqual(result["totals"], {"complete": 2})
        self.assertEqual(result["tasks"][A]["attempts"], 2)
        self.assertEqual(result["tasks"][B]["attempts"], 1)

    def test_mismatched_author_artifact_fails_assessment(self):
        self.minimal()
        self.invoke("--budget", 1)
        with sqlite3.connect(self.db) as c:
            c.execute("UPDATE tasks SET artifact=? WHERE id=?", ('{"synthetic":true}', A))
        result, _ = self.invoke(code=2)
        self.assertEqual(result["tasks"][B]["status"], "failed")
        self.assertIn("inconsistent", result["tasks"][B]["detail"])

    def test_manifest_cannot_be_edited_in_place(self):
        self.invoke("--budget", 1)
        self.minimal()
        _, err = self.invoke(code=2)
        self.assertIn("Frozen plan", err)

    def test_invalid_manifest_rejected_before_database(self):
        for plan in (
            [{"id": A, "depends_on": [A]}],
            [{"id": A, "depends_on": []}, {"id": B, "depends_on": []}],
            [{"id": A, "depends_on": ["harness.02.author"]}],
            [{"id": A, "depends_on": [], "command": "forbidden"}],
        ):
            self.use_plan(plan)
            self.invoke(code=2)
            self.assertFalse(self.db.exists())

    def test_existing_coordinator_excludes_second(self):
        with open(str(self.db) + ".lock", "w") as f:
            fcntl.flock(f, fcntl.LOCK_EX | fcntl.LOCK_NB)
            _, err = self.invoke(code=2)
            self.assertIn("Another coordinator", err)

    def proposal_context(self):
        return self.cli("plan-context", self.manifest, self.db)[0]

    def proposal(self, obj):
        target = Path(self.root.name, "priority.json")
        target.write_text(json.dumps(obj))
        return target

    def audit(self):
        with sqlite3.connect(self.db) as c:
            return c.execute("SELECT seq, proposal FROM planner_audit ORDER BY seq").fetchall()

    def test_valid_reorder_uses_existing_budget_and_audits(self):
        self.invoke("--budget", 1)
        plan = self.proposal_context()
        current = plan["priority"]
        self.assertGreater(len(current), 2)
        plan["priority"] = current[::-1]
        out, _ = self.invoke("--workers", 1, "--budget", 1, "--proposal", self.proposal(plan))
        self.assertEqual(out["attempts_this_run"], 1)
        self.assertEqual(out["applied_proposal_sequence"], 1)
        self.assertEqual(out["tasks"][current[-1]]["status"], "complete")
        self.assertEqual(out["tasks"][current[0]]["status"], "pending")
        self.assertEqual(self.audit(), [(1, json.dumps(plan, sort_keys=True, separators=(",", ":")))])

    def test_quota_reorder_requires_explicit_reactivation_at_both_steps(self):
        self.invoke("--simulate-quota")
        baseline = self.proposal_context()
        self.assertEqual(baseline["priority"], [])
        empty = self.proposal(baseline)
        _, error = self.invoke("--proposal", empty, code=2)
        self.assertIn("eligible tasks", error)
        plan, _ = self.cli("plan-context", self.manifest, self.db, "--resume-quota")
        self.assertEqual(len(plan["priority"]), 15)
        current = list(plan["priority"])
        plan["priority"].reverse()
        path = self.proposal(plan)
        _, error = self.invoke("--budget", 1, "--proposal", path, code=2)
        self.assertIn("Stale or mismatched", error)
        self.assertEqual(self.audit(), [])
        before, _ = self.cli("status", self.db)
        self.assertEqual(before["totals"], {"pending": 15, "quota_deferred": 15})
        out, _ = self.invoke("--budget", 1, "--workers", 1, "--proposal", path, "--resume-quota")
        self.assertEqual(out["tasks"][current[-1]]["status"], "complete")
        self.assertEqual(out["attempts_this_run"], 1)
        self.assertEqual(out["totals"], {"complete": 1, "pending": 29})

    def test_planner_rejects_outside_scope_ids_and_fields(self):
        self.invoke("--budget", 1)
        plan = self.proposal_context()
        before = self.cli("status", self.db)[0]
        self.assertNotIn("harness.02.assessor", plan["priority"])
        mutations = [
            dict(plan, command="arbitrary"),
            dict(plan, depends_on=[]),
            dict(plan, budget=99),
            dict(plan, route="paid"),
            dict(plan, priority=["unknown.99.author"] + plan["priority"][1:]),
            dict(plan, priority=["harness.02.assessor"] + plan["priority"][1:]),
            dict(plan, priority=[plan["priority"][1]] + plan["priority"][1:]),
            dict(plan, priority=plan["priority"][:-1]),
        ]
        for bad in mutations:
            with self.subTest(proposal=bad):
                _, error = self.invoke("--budget", 1, "--proposal", self.proposal(bad), code=2)
                self.assertIn("eligible tasks", error)
        self.assertEqual(self.audit(), [])
        self.assertEqual(self.cli("status", self.db)[0], before)

    def test_planner_rejects_stale_wrong_manifest_and_replay(self):
        self.invoke("--budget", 1)
        first = self.proposal_context()
        self.invoke("--budget", 1)
        _, err = self.invoke("--proposal", self.proposal(first), code=2)
        self.assertIn("Stale or mismatched", err)
        new = self.proposal_context()
        _, err = self.invoke("--proposal", self.proposal(dict(new, manifest_digest="0"*64)), code=2)
        self.assertIn("Stale or mismatched", err)
        self.assertEqual(self.audit(), [])
        path = self.proposal(new)
        self.invoke("--proposal", path, "--budget", 1)
        _, err = self.invoke("--proposal", path, code=2)
        self.assertIn("Stale or mismatched", err)
        self.assertEqual(len(self.audit()), 1)

    def test_status_does_not_create_db(self):
        self.cli("status", self.db, code=2)
        self.assertFalse(self.db.exists())


if __name__ == "__main__":
    unittest.main()
