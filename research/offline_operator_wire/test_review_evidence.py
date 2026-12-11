import base64
from dataclasses import replace
import hashlib
import json
import unittest

from .review_evidence import Binding, Capture, EvidenceUnavailable, assemble


class ReviewEvidenceTests(unittest.TestCase):
    def setUp(self):
        self.binding = Binding("sample-1", "foreign", "a" * 64, "b" * 64)
        self.frames = tuple(Capture(self.binding, role, f"boot7-start{i}", 2 if i == 4 else 0,
                                    bytes([0, 255, i]) + b"\r\n")
                            for i, role in enumerate(("lineage", "pickup", "system_one",
                                                     "callback", "recipient")))
        self.kw = {"inventory_after": "b" * 64, "teardown_receipt_sha256": "c" * 64}

    def test_preserves_private_bytes_and_observed_inner_exit(self):
        raw = assemble(self.binding, self.frames, **self.kw)
        self.assertEqual(raw, assemble(self.binding, self.frames, **self.kw))
        for expected, actual in zip(self.frames, json.loads(raw)["frames"]):
            self.assertEqual(base64.b64decode(actual["private_stdout_b64"]), expected.stdout)
            self.assertEqual(actual["exit"], expected.observed_exit)
            self.assertEqual(actual["sha256"], hashlib.sha256(expected.stdout).hexdigest())

    def test_refuses_missing_mixed_or_oversized_observation(self):
        accepted = self.frames
        for bad in (accepted[:-1], accepted[:2] + accepted[1:2] + accepted[3:],
                    accepted[:-1] + (replace(accepted[-1], process_instance=accepted[0].process_instance),),
                    accepted[:-1] + (replace(accepted[-1], binding=replace(self.binding, run="other")),),
                    accepted[:-1] + (replace(accepted[-1], observed_exit=True),),
                    accepted[:-1] + (replace(accepted[-1], stdout=b"x" * (128 * 1024 + 1)),)):
            with self.subTest(length=len(bad)), self.assertRaises(EvidenceUnavailable):
                assemble(self.binding, bad, **self.kw)

    def test_refuses_changed_inventory_or_missing_teardown_link(self):
        for bad in (dict(self.kw, inventory_after="a" * 64), dict(self.kw, teardown_receipt_sha256="")):
            with self.assertRaises(EvidenceUnavailable):
                assemble(self.binding, self.frames, **bad)
