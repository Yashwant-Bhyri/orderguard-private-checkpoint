"""Inert CLI regressions for dispatch attempt reconciliation."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

HERE = Path(__file__).resolve().parent
PIN = "a" * 40
EXACT = {"state": "busy", "task": "running", "pin": PIN, "attempt": "one"}


def task(key, role, state, path, **extra):
    return {"id": key, "role": role, "state": state, "needs": [],
            "writes": [path], "gate": "synthetic only", **extra}


def run_cli(tasks, observed):
    with tempfile.TemporaryDirectory() as dest:
        queue_path = Path(dest) / "queue.json"
        obs_path = Path(dest) / "observed.json"
        queue_path.write_text(json.dumps({"tasks": tasks}))
        obs_path.write_text(json.dumps(observed))
        return subprocess.run(
            [sys.executable, "-B", str(HERE / "decide.py"),
             str(queue_path), str(obs_path)], text=True, capture_output=True,
            check=False,
        )


class DispatchAttemptTest(unittest.TestCase):
    def result(self, tasks, observed):
        run = run_cli(tasks, observed)
        self.assertEqual(run.returncode, 0, run.stderr)
        return json.loads(run.stdout)

    def test_exact_active_attempt(self):
        item = task("running", "worker", "active", "a", pin=PIN, attempt="one")
        self.assertEqual(self.result([item], {"worker": EXACT})["reconcile"], [])

    def test_unknown_legacy_and_each_valid_mismatch_reconcile(self):
        item = task("running", "worker", "active", "a", pin=PIN, attempt="one")
        for observed in [{}, {"worker": "busy"}, {"worker": "idle"},
                         {"worker": "unknown"}, {"other": EXACT},
                         {"worker": {**EXACT, "task": "another"}},
                         {"worker": {**EXACT, "pin": "b" * 40}},
                         {"worker": {**EXACT, "attempt": "two"}}]:
            with self.subTest(observed=observed):
                self.assertEqual(self.result([item], observed)["reconcile"], ["running"])

    def test_missing_saved_identity_reconciles(self):
        for saved in [{}, {"pin": PIN}, {"attempt": "one"}]:
            with self.subTest(saved=saved):
                item = task("running", "worker", "active", "a", **saved)
                self.assertEqual(self.result([item], {"worker": EXACT})["reconcile"],
                                 ["running"])

    def test_reserved_exact_still_reconciles(self):
        item = task("running", "worker", "reserved", "a", pin=PIN, attempt="one")
        self.assertEqual(self.result([item], {"worker": EXACT})["reconcile"], ["running"])

    def test_reconcile_does_not_release_role_or_write_domain(self):
        tasks = [task("running", "worker", "active", "a", pin=PIN, attempt="one"),
                 task("same_role", "worker", "ready", "b"),
                 task("overlap", "other", "ready", "a/child"),
                 task("unrelated", "free", "ready", "c"),
                 task("gated", "spare", "blocked", "d", reason="pending approval")]
        for seen in ["idle", "busy", EXACT]:
            with self.subTest(seen=seen):
                out = self.result(tasks, {"worker": seen, "other": "idle",
                                          "free": "idle", "spare": "idle"})
                self.assertEqual([x["id"] for x in out["dispatch"]], ["unrelated"])
                self.assertEqual(out["waiting"], {"same_role": "role already reserved",
                                                  "overlap": "write domain reserved"})
                self.assertEqual(out["blocked"], {"gated": "pending approval"})

    def test_malformed_observations_fail_without_plan(self):
        malformed = [[], {"worker": None}, {"worker": {"state": "busy"}},
                     {"worker": {**EXACT, "pin": "short"}},
                     {"worker": {**EXACT, "attempt": " "}},
                     {"worker": {**EXACT, "task": True}},
                     {"worker": {**EXACT, "state": "idle"}},
                     {"worker": {**EXACT, "extra": "ignored?"}}]
        for observed in malformed:
            with self.subTest(observed=observed):
                run = run_cli([], observed)
                self.assertEqual(run.returncode, 2)
                self.assertEqual(run.stdout, "")
                self.assertNotIn("Traceback", run.stderr)


if __name__ == "__main__":
    unittest.main()
