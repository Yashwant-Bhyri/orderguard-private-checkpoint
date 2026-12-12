from dataclasses import replace
import unittest

from research.offline_operator_logical_hold_model.model import (
    Binding, Endpoints, Enrollment, InboxEndpoint, InboxValues, JobEndpoint,
    JobValues, Notice, Outcome, Pending, Phase, Position, compare_hold_endpoints,
)


class LogicalHoldEndpoints(unittest.TestCase):
    def setUp(self):
        self.binding = Binding("case-lag", "North", "g4", "review-1", "job-1", "once")
        pos = Position(6, "head-C3", 507)
        self.expected = Enrollment(
            self.binding, "jobs-1", "inbox-1",
            JobValues(Pending("notice-1", 6, "head-C3", "2" * 64),
                      b'{"C2":"target"}', "job-9", b'{"C2":"sibling"}', False),
            InboxValues(Notice("notice-1", pos, "recheck", False), pos),
        )
        self.before = self.endpoint(Phase.BEFORE)
        self.after = self.endpoint(Phase.AFTER)

    def endpoint(self, phase):
        return Endpoints(
            JobEndpoint(self.binding, phase, self.expected.jobs_store, self.expected.jobs),
            InboxEndpoint(self.binding, phase, self.expected.inbox_store, self.expected.inbox),
        )

    def test_exact_enrollment_matches_only_at_endpoints(self):
        self.assertIs(compare_hold_endpoints(self.expected, self.before, self.after),
                      Outcome.MATCHED_ENDPOINTS)

    def test_watermark_advance_with_intact_target_is_mismatch(self):
        inbox = replace(self.after.inbox, values=replace(
            self.expected.inbox, watermark=Position(7, "head-C4", 508),
        ))
        self.assertIs(compare_hold_endpoints(
            self.expected, self.before, replace(self.after, inbox=inbox)),
            Outcome.OBSERVED_MISMATCH)

    def test_sibling_bytes_or_pending_change_with_intact_target_is_mismatch(self):
        for delta in ({"sibling_completion": b'{"C2": "sibling"}'}, {"sibling_pending": True}):
            with self.subTest(delta=delta):
                jobs = replace(self.after.jobs, values=replace(self.expected.jobs, **delta))
                self.assertIs(compare_hold_endpoints(
                    self.expected, self.before, replace(self.after, jobs=jobs)),
                    Outcome.OBSERVED_MISMATCH)

    def test_scope_attempt_store_or_phase_substitution_is_unverified(self):
        controls = (
            replace(self.after, jobs=replace(self.after.jobs, binding=replace(self.binding, book="South"))),
            replace(self.after, inbox=replace(self.after.inbox, binding=replace(self.binding, attempt="two"))),
            replace(self.after, inbox=replace(self.after.inbox, store=self.expected.jobs_store)),
            self.before,
        )
        for view in controls:
            with self.subTest(view=view):
                self.assertIs(compare_hold_endpoints(self.expected, self.before, view),
                              Outcome.UNVERIFIED)

    def test_unavailable_and_ambiguous_observations_are_not_absence(self):
        for view in (
            replace(self.after, inbox=None),
            replace(self.after, inbox=replace(self.after.inbox, values=replace(
                self.expected.inbox, notice=replace(self.expected.inbox.notice,
                                                    notice_id="other-notice")))),
            replace(self.after, jobs=replace(self.after.jobs, values=replace(
                self.expected.jobs, sibling_pending=None))),
            replace(self.after, jobs=replace(self.after.jobs, values=replace(
                self.expected.jobs, sibling_job="unrelated-substitute"))),
            replace(self.after, jobs=replace(self.after.jobs, values=replace(
                self.expected.jobs, sibling_pending=0))),
        ):
            self.assertIs(compare_hold_endpoints(self.expected, self.before, view),
                          Outcome.UNVERIFIED)

    def test_equal_but_not_enrolled_values_are_mismatch(self):
        replacement = replace(self.expected.jobs, target_completion=b'{"C2": "target"}')
        before = replace(self.before, jobs=replace(self.before.jobs, values=replacement))
        after = replace(self.after, jobs=replace(self.after.jobs, values=replacement))
        self.assertIs(compare_hold_endpoints(self.expected, before, after),
                      Outcome.OBSERVED_MISMATCH)

    def test_incoherent_expectations_are_unverified(self):
        expected = replace(self.expected, jobs_store=self.expected.inbox_store)
        self.assertIs(compare_hold_endpoints(expected, self.before, self.after),
                      Outcome.UNVERIFIED)


if __name__ == "__main__":
    unittest.main()
