import unittest
from decide import plan


def job(key, role, state, needs=(), writes=(), **rest):
    return dict(id=key, role=role, state=state, needs=list(needs), writes=list(writes), gate="verify actual output", **rest)


class DispatchTests(unittest.TestCase):
    def test_parallel_only_if_ownership_does_not_overlap(self):
        jobs = [
            job("build", "worker-a", "active", writes=["memory"]),
            job("overlap", "worker-b", "ready", writes=["memory/view"]),
            job("independent", "worker-b", "ready", writes=["fixture"]),
        ]
        result = plan(dict(tasks=jobs), {"worker-a": "busy", "worker-b": "idle"})
        self.assertEqual([x["id"] for x in result["dispatch"]], ["independent"])
        self.assertEqual(result["waiting"]["overlap"], "write domain reserved")

    def test_only_verified_done_handoff_unblocks_non_author(self):
        reviewer = job("review", "reviewer", "ready", needs=["build"], review_of="build")
        pending = plan(dict(tasks=[job("build", "worker", "active"), reviewer]), {"reviewer": "idle"})
        self.assertFalse(pending["dispatch"])
        done = plan(dict(tasks=[job("build", "worker", "done", evidence="verified commit", candidate="a" * 40), reviewer]), {"reviewer": "idle"})
        self.assertEqual([x["id"] for x in done["dispatch"]], ["review"])

    def test_unknown_and_unreconciled_never_duplicate(self):
        jobs = [job("old", "worker", "active"), job("new", "worker", "ready"), job("another", "other", "ready")]
        result = plan(dict(tasks=jobs), {"worker": "idle"})
        self.assertFalse(result["dispatch"])
        self.assertEqual(result["reconcile"], ["old"])
        self.assertEqual(result["waiting"]["another"], "role not verified idle")

    def test_self_review_and_unverified_done_fail(self):
        with self.assertRaises(ValueError):
            plan(dict(tasks=[job("done", "worker", "done")]), {})
        with self.assertRaises(ValueError):
            plan(dict(tasks=[
                job("build", "worker", "done", evidence="commit"),
                job("review", "worker", "ready", needs=["build"], review_of="build"),
            ]), {"worker": "idle"})

    def test_duplicate_wake_does_not_reinvoke_started_job(self):
        jobs = [job("build", "worker", "active"), job("review", "reviewer", "ready", needs=["build"])]
        for _ in range(2):
            result = plan(dict(tasks=jobs), {"worker": "busy", "reviewer": "idle"})
            self.assertFalse(result["dispatch"])
            self.assertFalse(result["reconcile"])

    def test_reserved_attempt_requires_reconciliation_even_if_role_idle(self):
        jobs = [job("build", "worker", "reserved", writes=["memory"], pin="b" * 40),
                job("another", "worker", "ready", writes=["other"])]
        result = plan(dict(tasks=jobs), {"worker": "idle"})
        self.assertEqual(result["reconcile"], ["build"])
        self.assertFalse(result["dispatch"])

    def test_review_cannot_start_without_exact_candidate_pin(self):
        jobs = [job("build", "worker", "done", evidence="author message"),
                job("review", "reviewer", "ready", needs=["build"], review_of="build")]
        result = plan(dict(tasks=jobs), {"reviewer": "idle"})
        self.assertFalse(result["dispatch"])
        self.assertEqual(result["waiting"]["review"], "review requires a verified exact candidate")

    def test_cycle_is_explicit_not_permanent_wait(self):
        with self.assertRaisesRegex(ValueError, "cyclic"):
            plan(dict(tasks=[job("a", "aa", "ready", needs=["b"]), job("b", "bb", "ready", needs=["a"])]), {})

    def test_real_blocker_does_not_hide_unrelated_work(self):
        jobs = [job("runtime", "worker-a", "blocked", reason="isolated runner missing"), job("view", "worker-b", "ready")]
        result = plan(dict(tasks=jobs), {"worker-b": "idle"})
        self.assertEqual(result["blocked"], {"runtime": "isolated runner missing"})
        self.assertEqual(result["dispatch"][0]["id"], "view")


if __name__ == "__main__":
    unittest.main()
