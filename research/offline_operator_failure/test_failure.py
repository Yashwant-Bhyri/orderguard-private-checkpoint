"""Inert author vectors; no launcher or application is exercised."""

import unittest
from enum import Enum

from research.offline_operator_failure.failure import (
    Reason,
    Stage,
    describe_failure,
)


class Foreign(Enum):
    EXECUTION = 2
    TIMEOUT = 2


class Uninspectable:
    def trap(self, *args):
        raise AssertionError("the mapper must not inspect this object")

    __hash__ = __eq__ = __bool__ = __str__ = __repr__ = trap


class FailureTests(unittest.TestCase):
    def test_preflight_unsupported(self):
        self.assertEqual(
            describe_failure(Stage.PREFLIGHT, Reason.UNSUPPORTED_HOST),
            ("OFFLINE_HOST_UNSUPPORTED",
             "This host cannot run the offline review. Use the approved offline setup."),
        )

    def test_observed_timeout(self):
        self.assertEqual(
            describe_failure(Stage.EXECUTION, Reason.TIMEOUT),
            ("OFFLINE_LAUNCH_TIMED_OUT",
             "The offline review timed out. Contact the workflow owner."),
        )

    def test_child_exit_without_validated_result(self):
        self.assertEqual(
            describe_failure(Stage.EXECUTION, Reason.CHILD_EXIT_WITHOUT_VALIDATED_RESULT),
            ("OFFLINE_CHILD_NO_VALIDATED_RESULT",
             "The offline review ended without a validated result. Contact the workflow owner."),
        )

    def test_wrong_stage_for_each_reason(self):
        for stage, reason in (
            (Stage.EXECUTION, Reason.UNSUPPORTED_HOST),
            (Stage.PREFLIGHT, Reason.TIMEOUT),
            (Stage.PREFLIGHT, Reason.CHILD_EXIT_WITHOUT_VALIDATED_RESULT),
        ):
            with self.subTest(stage=stage, reason=reason):
                self.assert_generic(describe_failure(stage, reason))

    def test_arbitrary_input_in_either_slot(self):
        for index, value in enumerate((
            None, 2, True, "EXECUTION", "TIMEOUT", "/fake/private/log.txt",
            "job-123\x1b[2J", b"raw stderr", {"exception": "hidden"},
            Foreign.EXECUTION, Foreign.TIMEOUT, Uninspectable(),
        )):
            with self.subTest(index=index):
                self.assert_generic(describe_failure(value, Reason.TIMEOUT))
                self.assert_generic(describe_failure(Stage.EXECUTION, value))

    def test_application_tokens_are_not_launch_inputs(self):
        for status in ("VERIFIED_PICKUP", "CURRENT_EVIDENCE_UNAVAILABLE",
                       "WITHHELD_UNVERIFIED"):
            with self.subTest(status=status):
                self.assert_generic(describe_failure(Stage.EXECUTION, status))

    def test_other_calls_cannot_poison_return_values(self):
        first = describe_failure(None, None)
        with self.assertRaises(AttributeError):
            first.message = "something else"
        self.assert_generic(describe_failure(None, None))

    def assert_generic(self, output):
        self.assertEqual(
            output,
            ("OFFLINE_LAUNCH_FAILED",
             "The offline review did not complete. Contact the workflow owner."),
        )


if __name__ == "__main__":
    unittest.main()
