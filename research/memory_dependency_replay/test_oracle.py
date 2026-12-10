from base64 import b64decode
from copy import deepcopy
import json
from pathlib import Path
import subprocess
import sys
import unittest

from oracle import FullReplay, Query, canonical, compare, digest, run


HERE = Path(__file__).resolve().parent


class ReplayTests(unittest.TestCase):
    def setUp(self):
        self.fixture = json.loads((HERE / "fixture.json").read_bytes())
        self.replay = FullReplay(self.fixture["events"])
        self.target = Query(**self.fixture["queries"]["target"])

    def test_end_to_end_frozen_transition_sequence(self):
        report = run(self.fixture)
        self.assertEqual(report["initial"]["target"]["receipt"]["result"]["status"], "EMPTY")
        self.assertEqual(
            [(p["changes"]["target"]["invalidate"], p["changes"]["target"]["from"], p["changes"]["target"]["to"])
             for p in report["steps"]],
            [(False, "EMPTY", "EMPTY"), (True, "EMPTY", "RESOLVED"),
             (False, "RESOLVED", "RESOLVED"), (True, "RESOLVED", "EMPTY")],
        )
        self.assertTrue(all(not s["changes"]["unrelated"]["invalidate"] for s in report["steps"]))
        self.assertEqual(len({s["receipts"]["unrelated"]["result_sha256"] for s in report["steps"]}), 1)
        self.assertEqual(report["steps"][1]["changes"]["target"]["added"], ["case-17"])
        self.assertEqual(report["steps"][3]["changes"]["target"]["removed"], ["case-17"])

    def test_same_id_shape_and_bytes_do_not_cross_scope(self):
        _, foreign, target = self.fixture["events"]
        self.assertEqual({k: v for k, v in foreign.items() if k not in ("scope", "seq")},
                         {k: v for k, v in target.items() if k not in ("scope", "seq")})
        original = self.replay.receipt(self.target, known_through=1, effective_at=12)
        after_foreign = self.replay.receipt(self.target, known_through=2, effective_at=12)
        foreign_own = self.replay.receipt(Query(foreign["scope"], foreign["key"]), known_through=2, effective_at=12)
        self.assertEqual(foreign_own["result"]["status"], "RESOLVED")
        self.assertEqual(after_foreign["result"]["active_evidence"], [])
        self.assertEqual(after_foreign["result_sha256"], original["result_sha256"])
        self.assertNotEqual(canonical(after_foreign), canonical(original))

    def test_effective_expiry_is_exclusive_at_unchanged_commit(self):
        self.assertEqual(self.replay.receipt(self.target, known_through=3, effective_at=9)["result"]["status"], "EMPTY")
        self.assertEqual(self.replay.receipt(self.target, known_through=3, effective_at=10)["result"]["status"], "RESOLVED")
        before = self.replay.receipt(self.target, known_through=3, effective_at=19)
        after = self.replay.receipt(self.target, known_through=3, effective_at=20)
        self.assertEqual(before["known_through"], after["known_through"])
        self.assertEqual(compare(before, after), {"invalidate": True, "from": "RESOLVED", "to": "EMPTY",
                                                    "added": [], "removed": ["case-17"], "replaced": []})

    def test_prior_bytes_and_literal_source_survive_future_commit(self):
        early = FullReplay(self.fixture["events"][:1]).receipt(self.target, known_through=1, effective_at=12)
        recaptured = self.replay.receipt(self.target, known_through=1, effective_at=12)
        true_active = self.replay.receipt(self.target, known_through=3, effective_at=12)
        self.assertEqual(canonical(early), canonical(recaptured))
        self.assertEqual(run(self.fixture)["initial"]["target"]["receipt_sha256"], digest(canonical(early)))
        src = true_active["result"]["active_evidence"][0]
        exact = "审查 — exact scoped note.".encode("utf-8")
        self.assertEqual(b64decode(src["source_utf8_base64"], validate=True), exact)
        self.assertEqual(src["source_sha256"], digest(exact))
        self.assertEqual(src["commit_seq"], 3)

    def test_malformed_prefix_and_cross_query_comparison_fail(self):
        rows = deepcopy(self.fixture["events"])
        rows[2]["seq"] = 9
        with self.assertRaisesRegex(ValueError, "non-contiguous"):
            FullReplay(rows)
        with self.assertRaisesRegex(ValueError, "commit cut"):
            self.replay.receipt(self.target, known_through=True, effective_at=1)
        with self.assertRaisesRegex(ValueError, "incomparable query"):
            compare(self.replay.receipt(self.target, known_through=3, effective_at=12),
                    self.replay.receipt(Query("book/foreign", "needs-review"), known_through=3, effective_at=12))

    def test_cli_bytes_stable_and_read_only(self):
        fixture = HERE / "fixture.json"
        original = fixture.read_bytes()
        command = [sys.executable, "-B", str(HERE / "oracle.py")]
        a = subprocess.check_output(command, cwd=HERE)
        b = subprocess.check_output(command, cwd=HERE.parent)
        self.assertEqual(a, b)
        self.assertEqual(a, canonical(run(self.fixture)) + b"\n")
        self.assertEqual(fixture.read_bytes(), original)


if __name__ == "__main__":
    unittest.main()
