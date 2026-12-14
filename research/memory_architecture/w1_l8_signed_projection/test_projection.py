"""Negative seam diagnostics, separate from the fresh real MCP exercise."""
from copy import deepcopy
from pathlib import Path
import sys
import tempfile
import unittest

import projection as m

ROOT = Path(sys.argv[1]).resolve()
sys.argv = sys.argv[:1]


class Controls(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        cls.scratch = Path(cls.temp.name)
        cls.original = m.enrollment(ROOT, "original")
        cls.approved = m.enrollment(ROOT, "approved")
        cls.held = m.enrollment(ROOT, "held")
        cls.report, cls.projected, cls.native = m.read_source(ROOT, cls.scratch, cls.original)

    def rejects(self, mutate, error):
        changed = deepcopy(self.report)
        mutate(changed)
        with self.assertRaisesRegex(m.Rejected, error):
            m.from_trusted_verifier(changed, self.original, 107)

    def test_wrong_scope(self):
        self.rejects(lambda x: x["scope"].update(bookId="other"), "wrong native scope")

    def test_same_seq_wrong_exact_head(self):
        self.rejects(lambda x: x["source_cut"]["native_head"].update(hash="0"*64), "wrong physical source or native head")

    def test_matching_head_wrong_image(self):
        self.rejects(lambda x: x["source_cut"].update(physical_sha256="0"*64), "wrong physical source or native head")

    def test_unsigned_dto_cannot_project(self):
        self.rejects(lambda x: x["occurrence"].update(signature_verified=False), "unbound occurrence")

    def test_forbidden_scope_of_effect(self):
        self.rejects(lambda x: x.update(venue_ack={"claimed":True}), "unsupported effect")

    def test_held_report_has_no_projected_record(self):
        raw, item, body = m.read_source(ROOT, self.scratch, self.held)
        self.assertEqual(raw["reason"], "no_completed_local_effect_at_pinned_cut")
        self.assertIsNone(item)
        self.assertIsNone(body)
        raw["occurrence"] = deepcopy(self.report["occurrence"])
        with self.assertRaisesRegex(m.Rejected, "unknown carried effect"):
            m.from_trusted_verifier(raw, self.held, 101)

    def test_forged_consistent_amount_fails_signed_body_reopen(self):
        tampered = deepcopy(self.report)
        tampered["occurrence"]["executed"].update(units=41, notionalUsdCents=41000)
        typed = m.from_trusted_verifier(tampered, self.original, 107)
        with self.assertRaisesRegex(m.Rejected, "signed body differs"):
            m.signed_body(ROOT, self.original, typed)

    def test_wrong_signed_body_digest(self):
        x = deepcopy(self.projected)
        x["native_occurrence"]["signed_body_sha256"] = "f"*64
        with self.assertRaisesRegex(m.Rejected, "signed body hash mismatch"):
            m.signed_body(ROOT, self.original, x)

    def test_other_signed_order_cannot_replace_original(self):
        raw, item, body = m.read_source(ROOT, self.scratch, self.approved)
        self.assertNotEqual(raw["occurrence"]["id"], self.report["occurrence"]["id"])
        with self.assertRaisesRegex(m.Rejected, "wrong enrolled order"):
            m.from_trusted_verifier(raw, self.original, 107)
        duplicate = deepcopy(item)
        duplicate["memory_arrival_seq"] = 104
        with self.assertRaisesRegex(m.Rejected, "duplicate original order"):
            m.build_export(self.scratch/"never-created.sqlite", self.approved.memory_scope, (item,duplicate), {}, 107)
        self.assertFalse((self.scratch/"never-created.sqlite").exists())


if __name__ == "__main__":
    unittest.main()
