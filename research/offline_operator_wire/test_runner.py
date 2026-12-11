import unittest
from unittest.mock import patch

from research.offline_operator_wire.boundary import BoundaryFailure, WirePins
from research.offline_operator_wire.runner import compose, main
from research.offline_operator_wire.test_terminal import case, sha, FRAME, RUN


class RunnerTests(unittest.TestCase):
    def test_actual_frame_and_actual_terminal_disposition(self):
        en, receipt = case("CURRENT_EVIDENCE_UNAVAILABLE")
        raw = b"fictional pickup\n"
        _, child = __import__("research.offline_operator_wire.terminal", fromlist=["terminal_result"]).terminal_result(
            FRAME, RUN, en, receipt)
        from research.offline_operator_wire.runner import wire
        display = wire(receipt["stages"][0]["recipient"]["display"])
        seen = []
        def review(frame):
            seen.append(frame)
            return receipt
        result = compose(WirePins(sha(raw), sha(FRAME), sha(display)),
                         lambda: raw, lambda got: FRAME if got is raw else b"x",
                         review, en, RUN)
        self.assertIs(seen[0], FRAME)
        self.assertEqual(result, {"kind": "evidence", **child})

    def test_wrapper_only_refusal_never_returns_a_card(self):
        en, receipt = case("WITHHELD_UNVERIFIED", 2)
        receipt["stages"][0]["recipient"] = None
        with self.assertRaises(BoundaryFailure):
            compose(WirePins(sha(b"p\n"), sha(FRAME), "0" * 64),
                    lambda: b"p\n", lambda _: FRAME, lambda _: receipt, en, RUN)

    def test_missing_opt_in_cannot_reach_execution(self):
        with patch("research.offline_operator_wire.runner.run") as run, patch("builtins.print"):
            self.assertEqual(main(["--plan", "/not-opened", "--plan-sha256", "0" * 64]), 2)
            run.assert_not_called()
