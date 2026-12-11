import base64
import copy
import unittest

from research.offline_operator_wire.boundary import BoundaryFailure
from research.offline_operator_wire.foreign_control import qualify, verdict
from research.offline_operator_wire.runner import sha, wire
from research.offline_operator_wire.test_raw import witnessed
from research.offline_operator_wire.test_terminal import RUN


class ForeignControlTests(unittest.TestCase):
    def setup_inputs(self):
        target, foreign = {"book": "fixture-target"}, {"book": "fixture-foreign"}
        frame = wire({"schema": "og.system-one-pickup-view/v1", "scope": foreign})
        enrollment = wire({"schema": "og.system-one-recipient.enrollment/v1", "scope": target,
                           "wire_sha256": sha(frame), "run_id": RUN})
        expected = dict(frame_sha256=sha(frame), enrollment_sha256=sha(enrollment),
                        run_id=RUN, foreign_scope=foreign, target_scope=target)
        return frame, enrollment, expected

    def test_pins_do_not_rebind_the_target(self):
        frame, enrollment, expected = self.setup_inputs()
        self.assertEqual(qualify(frame, enrollment, expected)["scope"], expected["target_scope"])
        with self.assertRaises(BoundaryFailure):
            qualify(frame, enrollment, {**expected, "target_scope": expected["foreign_scope"]})
        with self.assertRaises(BoundaryFailure):
            qualify(frame + b" ", enrollment, expected)

    def test_only_exact_child_refusal_can_pass(self):
        frame, enrollment, expected = self.setup_inputs()
        _, capture, raw = witnessed("WITHHELD_UNVERIFIED", 2)
        stage = capture["stages"][0]
        stage.update(callback_body_bytes=len(frame), callback_body_sha256=sha(frame),
                     native_output_sha256=sha(frame))
        stage["recipient"]["ingress"].update(bytes_read=len(frame), input_sha256=sha(frame))
        self.assertEqual(base64.b64decode(stage["recipient"]["raw_stdout_b64"]), raw)
        self.assertTrue(verdict(frame, enrollment, expected, capture)["child_refusal_observed"])
        for replacement in (None, {**stage["recipient"], "accepted_ingress_bytes": len(frame)}):
            altered = copy.deepcopy(capture)
            altered["stages"][0]["recipient"] = replacement
            with self.assertRaises(BoundaryFailure):
                verdict(frame, enrollment, expected, altered)
