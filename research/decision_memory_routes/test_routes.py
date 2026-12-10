"""Local reference validation, not authentication or production benchmarks."""

from dataclasses import replace
import json
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from routes import Cut, Request, Scope, Store, raw_json, sha


class DecisionRoutes(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.path = Path(tmp.name) / "memory.sqlite"
        self.store = Store(self.path)
        self.addCleanup(self.store.db.close)
        self.north = Scope("fictional", "north", "g1")
        self.south = Scope("fictional", "south", "g1")

    def req(self, *, roots=("decision",), query="", effective=5, budget=16384, optional=3):
        return Request(self.store.capture(self.north, effective), roots, query, budget, optional)

    def assert_gap(self, packet, reason):
        self.assertEqual((packet["required"], packet["optional"]), ([], []))
        self.assertEqual(packet["reason"], reason)
        self.assertFalse(packet["authorizes_action"])
        self.assertNotIn("receipt_sha256", packet)

    def test_arrival_identity_and_exact_retries(self):
        first = self.store.append(self.north, "arr-1", "fact-1", "同じ文章")
        retry = self.store.append(self.north, "arr-1", "fact-1", "同じ文章")
        repeated = self.store.append(self.north, "arr-2", "fact-2", "同じ文章")
        self.assertEqual(first, retry)
        self.assertNotEqual(first, repeated)
        with self.assertRaisesRegex(ValueError, "different canonical occurrence"):
            self.store.append(self.north, "arr-1", "fact-1", "different")
        rows = self.store.db.execute("SELECT seq,body,body_sha256 FROM occurrences WHERE scope=?",
                                     (self.north.sql,)).fetchall()
        self.assertEqual(len(rows), 2)
        self.assertEqual(rows[0]["body"], rows[1]["body"])
        self.assertEqual(rows[0]["body_sha256"], rows[1]["body_sha256"])

    def test_required_no_overlap_beats_high_rank_and_scopes_do_not_mix(self):
        basis = self.store.append(self.north, "basis", "policy", "Ceiling: 25 envelopes.")
        self.store.append(self.north, "root", "decision", "Decision basis.", requires=(basis,))
        for i in range(100):
            self.store.append(self.north, f"arr-{i}", f"noise-{i}", "forecast approval opportunity")
        foreign = self.store.append(self.south, "basis", "policy", "forecast approval opportunity foreign")
        with self.assertRaisesRegex(ValueError, "not in this scope"):
            self.store.append(self.north, "foreign-dep", "foreign-dep", "unsafe cross-reference", requires=(foreign,))
        packet = self.store.route(self.req(query="forecast approval opportunity", optional=2))
        self.assertEqual([x["claim_key"] for x in packet["required"]], ["policy", "decision"])
        self.assertEqual([x["claim_key"] for x in packet["optional"]], ["noise-0", "noise-1"])
        self.assertNotEqual(packet["optional"][0]["seq"], packet["optional"][1]["seq"])
        self.assertEqual(packet["optional"][0]["source_sha256"], packet["optional"][1]["source_sha256"])
        self.assertNotIn("foreign", raw_json(packet).decode())
        self.assertTrue(packet["optional_truncated"])

    def test_bitemporal_replacement_and_archive_by_reference(self):
        dep = self.store.append(self.north, "basis-old", "policy", "Límite: 25 envelopes.", effective_from=2)
        root = self.store.append(self.north, "root-old", "decision", "Declared original.", requires=(dep,))
        old = self.req()
        old_packet = self.store.remember(old)
        dep2 = self.store.append(self.north, "basis-new", "policy", "Límite: 15 envelopes.",
                                 effective_from=2, supersedes=dep)
        missing = self.store.route(self.req())
        self.assert_gap(missing, "SUPERSEDED_REQUIRED_DEPENDENCY")
        self.store.append(self.north, "root-new", "decision", "Declared correction.", supersedes=root, requires=(dep2,))
        new = self.store.route(self.req())
        self.assertNotEqual(new["receipt_sha256"], old_packet["receipt_sha256"])
        self.assertEqual(new["required"][0]["quote"], "Límite: 15 envelopes.")
        self.assertEqual(new["cut"]["effective_tick"], old_packet["cut"]["effective_tick"])
        self.assertEqual(raw_json(self.store.route(old)), raw_json(old_packet))
        index = self.store.db.execute("SELECT receipt FROM decision_receipts").fetchone()[0]
        self.assertNotIn("envelopes", index)
        self.assertEqual(json.loads(index)["required"], [dep.seq, root.seq])
        with Store(self.path) as reopened:
            self.assertEqual(raw_json(reopened.reopen(self.north, old_packet["receipt_sha256"])), raw_json(old_packet))
            self.assertIsNone(reopened.reopen(self.south, old_packet["receipt_sha256"]))

    def test_exact_whole_utf8_budget_and_optional_truncation(self):
        note = self.store.append(self.north, "basis", "policy", "能力 🔒")
        self.store.append(self.north, "root", "decision", "Decision.", requires=(note,))
        self.store.append(self.north, "optional", "notice", "forecast approval noise")
        original = self.req(query="forecast", optional=0)
        packet = self.store.route(original)
        self.assertEqual(packet["required"][0]["end"], len("能力 🔒".encode()))
        self.assertEqual(packet["required"][0]["source_sha256"], sha("能力 🔒".encode()))
        size = len(raw_json(packet))
        exact = self.store.route(replace(original, byte_budget=size, optional_limit=1))
        self.assertEqual(raw_json(exact), raw_json(packet))
        unavailable = self.store.remember(replace(original, byte_budget=size - 1))
        self.assertEqual(unavailable["status"], "REQUIRED_OVER_BUDGET")
        self.assert_gap(unavailable, "EXACT_PACKET_BYTES")
        self.assertEqual(self.store.db.execute("SELECT COUNT(*) FROM decision_receipts").fetchone()[0], 0)

    def test_missing_dependency_causes_full_gap_for_union(self):
        basis = self.store.append(self.north, "basis", "policy", "Only early.", effective_until=4)
        self.store.append(self.north, "root", "decision", "Decision.", requires=(basis,))
        self.store.append(self.north, "sibling", "sibling", "Independent.")
        result = self.store.route(self.req(roots=("sibling", "decision"), effective=4))
        self.assert_gap(result, "MISSING_REQUIRED_CLAIM")
        self.assertEqual(self.store.route(self.req(roots=("sibling",), effective=4))["status"], "RESOLVED")

    def test_ambiguous_same_claim_is_not_latest_write_wins(self):
        self.store.append(self.north, "arr1", "decision", "Initial.")
        self.store.append(self.north, "arr2", "decision", "No declared relation.")
        result = self.store.route(self.req(query="Decision"))
        self.assert_gap(result, "AMBIGUOUS_REQUIRED_CLAIM")

    def test_rehashed_wrong_scope_or_unknown_frontier_is_not_admitted(self):
        self.store.append(self.north, "a", "decision", "North.")
        self.store.append(self.south, "a", "decision", "South.")
        cut = self.store.capture(self.north, 5)
        self.assert_gap(self.store.route(Request(replace(cut, scope=self.south), ("decision",), "")),
                        "COMMITTED_HEAD_MISMATCH")
        self.assert_gap(self.store.route(Request(replace(cut, committed_seq=3), ("decision",), "")),
                        "UNKNOWN_COMMITTED_PREFIX")
        with self.assertRaisesRegex(ValueError, "unknown committed cut"):
            self.store.capture(self.north, 5, known_seq=3)
        different_generation = Scope("fictional", "north", "g2")
        valid_new = self.store.capture(different_generation, 5)
        self.assert_gap(self.store.route(Request(valid_new, ("decision",), "")), "MISSING_REQUIRED_CLAIM")

    def test_modified_canonical_bytes_invalidate_current_and_archive(self):
        ref = self.store.append(self.north, "a", "decision", "Original canonical bytes.")
        initial = self.req()
        original = self.store.remember(initial)
        self.store.db.execute("UPDATE occurrences SET body=? WHERE scope=? AND seq=?",
                              (b"Invalid replacement bytes.", self.north.sql, ref.seq))
        self.assert_gap(self.store.route(initial), "COMMITTED_PREFIX_MISMATCH")
        self.assertIsNone(self.store.reopen(self.north, original["receipt_sha256"]))

    def test_demo_actual_cli(self):
        cmd = [sys.executable, "-B", str(Path(__file__).with_name("routes.py")), "demo"]
        run = subprocess.run(cmd, check=True, capture_output=True, timeout=15)
        seen = json.loads(run.stdout)
        self.assertTrue(seen["archive_unchanged"])
        self.assertTrue(seen["optional_equal_text_distinct_occurrences"])
        self.assertEqual(seen["superseded_dependency"]["status"], "REQUIRED_UNAVAILABLE")
        self.assertEqual(seen["budget_gap"]["status"], "REQUIRED_OVER_BUDGET")


if __name__ == "__main__":
    unittest.main()
