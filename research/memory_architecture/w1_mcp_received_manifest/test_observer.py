"""Parser/observer controls; these mutations do not claim an MCP runtime result."""
import copy
from pathlib import Path
import sys
import tempfile
import unittest

import observe_mcp as observer

ROOT = Path(sys.argv[1]).resolve()
sys.argv = sys.argv[:1]
sys.path[:0] = [str(ROOT / "research/memory_architecture/w1_memory_evidence_bundle"), str(ROOT / "python")]


class ObserverControls(unittest.TestCase):
    def setUp(self):
        self.scratch = tempfile.TemporaryDirectory(prefix="og-received-observer-control-")
        self.addCleanup(self.scratch.cleanup)
        from fixture import make
        from orderguard_memory.evidence_bundle import ClaimRequest, read_evidence_bundle
        path = Path(self.scratch.name) / "scope.sqlite"
        image, pin = make(path)
        self.scope, self.catalog, self.sources = observer.catalog_rows(path, pin.catalog_id, pin.catalog_sha256)
        self.early = read_evidence_bundle(image, pin, (ClaimRequest("brief"),), valid_at=50, known_cut=14)

    def early_receipt(self, data):
        return observer.observed_section("earlier", data, "EVIDENCE_RESOLVED", self.catalog,
                                         self.sources, self.scope, 14)

    def test_missing_transitive_quote_cannot_be_claimed_received(self):
        modified = copy.deepcopy(self.early)
        modified["proofs"].pop(0)
        with self.assertRaisesRegex(ValueError, "incomplete"):
            self.early_receipt(modified)

    def test_duplicate_quote_cannot_be_claimed_as_second_required_proof(self):
        modified = copy.deepcopy(self.early)
        modified["proofs"].append(modified["proofs"][0])
        with self.assertRaisesRegex(ValueError, "duplicated"):
            self.early_receipt(modified)

    def test_same_literal_in_wrong_occurrence_is_not_a_receipt(self):
        modified = copy.deepcopy(self.early)
        p = modified["proofs"][0]
        raw = self.sources[p["source_id"]][2]
        new_start = raw.index(p["quote"].encode())
        self.assertLess(new_start, p["start"])
        p["start"] = new_start
        p["end"] = new_start + len(p["quote"].encode())
        with self.assertRaisesRegex(ValueError, "differs from pinned catalog"):
            self.early_receipt(modified)

    def test_gap_block_rejects_leaked_old_quote(self):
        modified = copy.deepcopy(self.early)
        modified.update(status="MISSING_EVIDENCE", preview_evidence_ready=False, unresolved_key="probe", known_cut=20)
        with self.assertRaisesRegex(ValueError, "partial or stale proof"):
            observer.observed_section("later", modified, "MISSING_EVIDENCE", self.catalog, self.sources, self.scope, 20)

    def test_duplicate_json_fields_rejected(self):
        with self.assertRaisesRegex(ValueError, "duplicate JSON keys"):
            observer.decode(b'{"quote":"first","quote":"second"}')


if __name__ == "__main__":
    unittest.main()
