import unittest
from unittest.mock import patch

from .journey import _journey, run_journey


class JourneyTest(unittest.TestCase):
    def test_both_real_serializer_and_disposable_readback_cases(self):
        self.assertTrue(_journey("healthy"))
        self.assertTrue(_journey("foreign"))

    def test_changed_private_members_refused_in_both_cases(self):
        for case in ("healthy", "foreign"):
            for mutation in ("change_stdout", "change_teardown"):
                with self.subTest(case=case, mutation=mutation):
                    self.assertFalse(_journey(case, **{mutation: True}))

    def test_screened_report_and_failed_positive(self):
        self.assertEqual(run_journey(), (
            "OrderGuard | Synthetic private evidence handoff\n"
            "Nominal fixture: both records reopened after mock scratch removal.\n"
            "Transport-only fixture: both records reopened after mock scratch removal.\n"
            "Changed stdout and changed teardown: withheld.\n"
            "Not a real custody, cleanup, review, or release verdict.\n"
        ))
        with patch("research.offline_operator_private_evidence_journey.journey._journey",
                   return_value=False):
            with self.assertRaisesRegex(RuntimeError, "^Synthetic private readback not confirmed$"):
                run_journey()
