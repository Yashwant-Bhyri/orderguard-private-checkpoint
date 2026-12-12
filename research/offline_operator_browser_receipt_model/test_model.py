from dataclasses import replace
import unittest

from .model import (
    Arm, Binding, Enrollment, Observation, Outcome, Restore, Source, State, Window, evaluate,
)


def fixture(arm):
    binding = Binding("trial-7", "a" * 40, "test-host/run-3", "capture-2", arm, "doc-4")
    common = (binding, "window-1", "independent-fixture-observer")
    enrolled = Enrollment(*common, 15, 22)
    window = Window(*common, 15, 22, True, True)
    dom = Observation(*common, Source.DOM, 18, True, True, State.NEUTRAL)
    frame = Observation(*common, Source.PRESENTED_FRAME, 17, True, True, State.NEUTRAL)
    restoration = Restore(*common, 12, 19, True, True, True) if arm is Arm.BFCACHE else None
    return enrolled, window, dom, frame, restoration


class ReceiptModel(unittest.TestCase):
    def test_first_dom_and_presented_frame_per_arm(self):
        for arm in Arm:
            with self.subTest(arm=arm):
                self.assertIs(evaluate(*fixture(arm)), Outcome.PASS_MODEL)

    def test_observed_first_stale_is_adverse_even_if_other_channel_missing(self):
        enrolled, window, dom, frame, restore = fixture(Arm.WITHDRAWAL)
        self.assertIs(evaluate(enrolled, window, None, replace(frame, state=State.STALE), restore),
                      Outcome.STALE_OBSERVED)
        self.assertIs(evaluate(enrolled, window, replace(dom, state=State.STALE), frame, restore),
                      Outcome.STALE_OBSERVED)

    def test_dom_only_raf_and_late_clean_do_not_pass(self):
        enrolled, window, dom, frame, restore = fixture(Arm.WITHDRAWAL)
        for sample in (
            None, replace(frame, source=Source.RAF), replace(frame, source=Source.SCREENSHOT),
            replace(frame, ordinal=22), replace(frame, ordinal=15),
            replace(frame, coverage_from_boundary=False), replace(frame, first=False),
            replace(frame, state=State.UNKNOWN),
        ):
            with self.subTest(sample=sample):
                self.assertIs(evaluate(enrolled, window, dom, sample, restore), Outcome.UNVERIFIED)

    def test_late_stale_does_not_claim_first_stale(self):
        enrolled, window, dom, frame, restore = fixture(Arm.WITHDRAWAL)
        self.assertIs(evaluate(enrolled, window, dom, replace(frame, first=False, state=State.STALE),
                               restore), Outcome.UNVERIFIED)

    def test_scope_and_window_are_exact(self):
        enrolled, window, dom, frame, restore = fixture(Arm.WITHDRAWAL)
        for sample in (
            replace(frame, observer="foreign"), replace(frame, window_id="other"),
            *(replace(frame, binding=replace(frame.binding, **{field: value})) for field, value in (
                ("trial", "other"), ("fixture", "b" * 40), ("host_run", "other"),
                ("capture", "other"), ("document", "other"), ("arm", Arm.BFCACHE),
            )),
        ):
            with self.subTest(sample=sample):
                self.assertIs(evaluate(enrolled, window, dom, sample, restore), Outcome.UNVERIFIED)

    def test_restore_requires_same_trusted_persisted_cached_document(self):
        enrolled, window, dom, frame, restore = fixture(Arm.BFCACHE)
        for witness in (
            None, replace(restore, native_trusted_pageshow=False), replace(restore, persisted=False),
            replace(restore, departure_ordinal=15), replace(restore, restored_event_ordinal=23),
            replace(restore, retired_on_departure=False),
            replace(restore, binding=replace(restore.binding, document="new-doc")),
        ):
            with self.subTest(witness=witness):
                self.assertIs(evaluate(enrolled, window, dom, frame, witness), Outcome.UNVERIFIED)

    def test_window_must_be_witnessed_before_reconciliation(self):
        enrolled, window, dom, frame, restore = fixture(Arm.WITHDRAWAL)
        for witness in (
            None, replace(window, boundary_witnessed=False), replace(window, stop=23),
            replace(window, stop_before_reconciliation=False),
            replace(window, boundary_witnessed=1), replace(window, start=True),
        ):
            with self.subTest(witness=witness):
                self.assertIs(evaluate(enrolled, witness, dom, frame, restore), Outcome.UNVERIFIED)
