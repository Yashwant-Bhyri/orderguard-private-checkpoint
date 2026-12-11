import unittest
from pathlib import Path
from unittest.mock import patch

from research.offline_operator_wire.boundary import BoundaryFailure
from research.offline_operator_wire.runner import PLAN_SCHEMA, read_plan, sealed_inventory, sha, wire


class InventorySealTests(unittest.TestCase):
    def test_pin_uses_canonical_inventory_not_a_relative_baseline(self):
        enrolled = {"doc": [4, 201, 33152, 1337, 501, 20, 1, "a" * 64]}
        pinned = sha(wire(enrolled))
        self.assertEqual(sealed_inventory(Path("."), pinned, lambda _: enrolled), enrolled)
        changed = {"doc": [4, 202, 33152, 1337, 501, 20, 1, "a" * 64]}
        for observed in (changed, {}, {**enrolled, "unexpected": []}):
            with self.assertRaises(BoundaryFailure):
                sealed_inventory(Path("."), pinned, lambda _: observed)

    def test_v3_requires_inventory_in_externally_pinned_plan(self):
        h = "a" * 64
        p = dict(schema=PLAN_SCHEMA, root="/fixture", run_id="synthetic-run",
                 pickup=[], system_one=[], recipient=[], frontier_sha256=h,
                 pointer_sha256=h, source=dict(writer_head=h, writer_seq=8, effective_tick=507),
                 pins=dict(pickup=h, system_one=h, display=h))
        for payload in (p, {**p, "inventory_sha256": h}):
            raw = wire(payload)
            with patch.object(Path, "open") as opened:
                opened.return_value.__enter__.return_value.read.return_value = raw
                if "inventory_sha256" not in payload:
                    with self.assertRaises(BoundaryFailure):
                        read_plan(Path("synthetic"), sha(raw))
                else:
                    self.assertEqual(read_plan(Path("synthetic"), sha(raw)), payload)
