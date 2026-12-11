import unittest

from research.offline_operator_failure.failure import Reason, Stage
from research.offline_operator_wire.presentation import public_launch_failure, render_terminal
from research.offline_operator_wire.test_terminal import FRAME, RUN, case


class PresentationTests(unittest.TestCase):
    def test_pending_and_refusal_bypass_launch_error(self):
        pending = render_terminal(FRAME, RUN, *case("CURRENT_EVIDENCE_UNAVAILABLE"))
        refused = render_terminal(FRAME, RUN, *case("WITHHELD_UNVERIFIED", 2))
        self.assertEqual(pending, {"kind": "evidence", "headline": "Pending · current evidence unavailable."})
        self.assertEqual(refused, {"kind": "evidence", "headline": "Evidence withheld."})

    def test_missing_child_or_exit_mismatch_does_not_return_card(self):
        en, r = case("CURRENT_EVIDENCE_UNAVAILABLE", 2)
        for _ in range(2):
            msg = render_terminal(FRAME, RUN, en, r)
            self.assertEqual(set(msg), {"kind", "code", "message"})
            self.assertEqual(msg["code"], "OFFLINE_CHILD_NO_VALIDATED_RESULT")
            r["stages"][0]["recipient"] = None

    def test_timeout_is_never_a_pending_case(self):
        msg = public_launch_failure(Stage.EXECUTION, Reason.TIMEOUT)
        self.assertEqual(msg["code"], "OFFLINE_LAUNCH_TIMED_OUT")
        self.assertNotIn("pending", str(msg).lower())
