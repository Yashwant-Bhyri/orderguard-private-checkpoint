"""Only new same-job acceptance checks, using the fixed inert entrypoint."""
import json
from subprocess import run
import sys
import unittest

from .journey import ARMS, HERE, NEUTRAL, exercise


class SameJob(unittest.TestCase):
    def test_same_identity_or_exact_neutral_and_single_attempt(self):
        expected = {
            "positive": (1, True, 1, 1),
            "wrong_job": (1, True, 0, 0),
            "wrong_cut": (1, True, 0, 0),
            "readback_lost": (1, True, 1, 0),
        }
        for arm in ARMS:
            with self.subTest(arm=arm):
                r = exercise(arm)
                self.assertEqual((r.recipients, r.observed, r.paired_reads, r.intake_calls), expected[arm])
                if arm == "positive":
                    self.assertEqual(r.stdout.decode().splitlines(), [
                        "Pending · verified current evidence.", "Sequence 19 · tick 44",
                        "[4,14) gauge <15>", "[4,17) brass & chalk"])
                    for token in ("canal-gauge-work-item", "brass-gauge-review", "fictional-canal-review-41",
                                  "private-fixture-note-never-project", "fixture-producer", "fixture-reader",
                                  "teardown", "invented-curator", "historical"):
                        self.assertNotIn(token.encode(), r.stdout)
                else:
                    self.assertEqual(r.stdout, NEUTRAL)

    def test_negative_offers_have_same_visible_projection_and_single_identity_difference(self):
        offers = json.loads((HERE / "frozen.json").read_bytes())
        target = offers["positive"]
        donor_job, donor_cut = offers["wrong_job"], offers["wrong_cut"]
        for arm in (donor_job, donor_cut):
            self.assertEqual(arm["projection"], target["projection"])
            self.assertEqual(arm["enrollment"]["run_id"], target["enrollment"]["run_id"])
            self.assertEqual(arm["enrollment"]["scope"], target["enrollment"]["scope"])
            self.assertEqual(arm["enrollment"]["review"], target["enrollment"]["review"])
            self.assertEqual(arm["enrollment"]["notice_id"], target["enrollment"]["notice_id"])
        self.assertNotEqual(donor_job["enrollment"]["job_id"], target["enrollment"]["job_id"])
        self.assertEqual(donor_job["enrollment"]["current_cut"], target["enrollment"]["current_cut"])
        self.assertEqual(donor_cut["enrollment"]["job_id"], target["enrollment"]["job_id"])
        tc, dc = (x["enrollment"]["current_cut"] for x in (target, donor_cut))
        self.assertEqual({k for k in tc if tc[k] != dc[k]}, {"head_sha256"})

    def test_entrypoint_exposes_public_literal_or_fixed_neutral_only(self):
        for arm in ARMS:
            with self.subTest(arm=arm):
                r = run([sys.executable, "-B", "-m", "research.offline_operator_same_job_fixture", arm],
                        cwd=HERE.parents[1], capture_output=True, timeout=6)
                self.assertEqual(r.stderr, b"")
                self.assertEqual(r.returncode, 0 if arm == "positive" else 2)
                if arm == "positive":
                    self.assertEqual(r.stdout, ("Pending · verified current evidence.\nSequence 19 · tick 44\n"
                                               "[4,14) gauge <15>\n[4,17) brass & chalk\n").encode())
                else:
                    self.assertEqual(r.stdout, NEUTRAL)


if __name__ == "__main__":
    unittest.main()
