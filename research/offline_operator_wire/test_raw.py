import base64
import copy
import hashlib
import json
import unittest

from research.offline_operator_wire.boundary import BoundaryFailure
from research.offline_operator_wire.terminal import terminal_result
from research.offline_operator_wire.test_terminal import case, FRAME, RUN


def witnessed(status, code):
    enrollment, receipt = case(status, code)
    child = receipt["stages"][0]["recipient"]
    raw = json.dumps(child["display"], separators=(",", ":"), sort_keys=True).encode()
    child.update(raw_stdout_b64=base64.b64encode(raw).decode(),
                 stdout_bytes=len(raw), accepted_ingress_bytes=(len(FRAME) if code == 0 else 0),
                 ticket="fresh", pid=42)
    return enrollment, receipt, raw


class CapturedChildTests(unittest.TestCase):
    def test_presentations_use_the_captured_child_bytes(self):
        for status, code in (("VERIFIED_PICKUP", 0), ("CURRENT_EVIDENCE_UNAVAILABLE", 0),
                             ("WITHHELD_UNVERIFIED", 2)):
            en, receipt, raw = witnessed(status, code)
            actual, _ = terminal_result(FRAME, RUN, en, receipt, require_raw=True)
            self.assertEqual(actual, raw)

    def test_missing_or_swapped_evidence_refuses(self):
        en, receipt, _ = witnessed("CURRENT_EVIDENCE_UNAVAILABLE", 0)
        for change in ({"ticket": "other"}, {"pid": 0}, {"accepted_ingress_bytes": 0},
                       {"stdout_bytes": 0}, {"raw_stdout_b64": "%%%"}):
            alternative = copy.deepcopy(receipt)
            alternative["stages"][0]["recipient"].update(change)
            with self.assertRaises(BoundaryFailure):
                terminal_result(FRAME, RUN, en, alternative, require_raw=True)

    def test_semantically_equal_but_different_bytes_refuse_even_with_replaced_hash(self):
        en, receipt, raw = witnessed("WITHHELD_UNVERIFIED", 2)
        altered = b" " + raw
        receipt["stages"][0]["recipient"].update(
            raw_stdout_b64=base64.b64encode(altered).decode(), stdout_bytes=len(altered),
            stdout_sha256=hashlib.sha256(altered).hexdigest())
        with self.assertRaises(BoundaryFailure):
            terminal_result(FRAME, RUN, en, receipt, require_raw=True)
