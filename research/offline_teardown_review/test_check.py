"""New inert author vectors. No host or workflow is contacted."""

import unittest
from dataclasses import replace

from research.offline_teardown_review.check import (
    Invocation, Observation, Process, State, classify,
)


BINDING = Invocation("run-a", "a" * 64, "scratch-a")
PARENT = Process("boot-a", 41, "start-1")
CHILD = Process("boot-a", 42, "start-2")
REUSED_PID = Process("boot-a", 42, "start-3")
GOOD = Observation(BINDING, True, True, False, (PARENT, CHILD),
                   ((PARENT, State.GONE), (CHILD, State.GONE)),
                   "scratch-a", State.GONE)


class ClassificationTests(unittest.TestCase):
    def check(self, expected_status, **changes):
        result = classify(BINDING, replace(GOOD, **changes))
        self.assertEqual(tuple(result), (expected_status, False))

    def test_complete_exact_observation(self):
        self.check("CLEAN")
        self.check("CLEAN", final=tuple(reversed(GOOD.final)))

    def test_verified_no_launch_still_needs_scratch_proof(self):
        changes = dict(launched=(), final=(), no_launch_verified=True)
        self.check("CLEAN", **changes)
        self.check("UNKNOWN", **changes, scratch_id=None, scratch_state=State.UNKNOWN)

    def test_empty_rows_without_verified_no_launch(self):
        self.check("UNKNOWN", launched=(), final=())

    def test_contradictory_no_launch(self):
        self.check("UNKNOWN", no_launch_verified=True)

    def test_missing_or_unknown_final_state(self):
        self.check("UNKNOWN", final=GOOD.final[:1])
        self.check("UNKNOWN", final=((PARENT, State.GONE), (CHILD, State.UNKNOWN)))

    def test_incomplete_or_unclosed_capture(self):
        self.check("UNKNOWN", coverage_complete=False)
        self.check("UNKNOWN", launch_closed=False, scratch_state=State.PRESENT)

    def test_wrong_invocation_seal_or_scratch(self):
        for field, value in (("run_id", "run-b"), ("seal_sha256", "b" * 64),
                             ("scratch_id", "scratch-b")):
            with self.subTest(field=field):
                self.check("UNKNOWN", invocation=replace(BINDING, **{field: value}),
                           scratch_state=State.PRESENT)
        self.check("UNKNOWN", scratch_id="scratch-b", scratch_state=State.PRESENT)

    def test_pid_reuse_or_foreign_boot_cannot_replace_child(self):
        for other in (REUSED_PID, replace(CHILD, boot_id="boot-b")):
            with self.subTest(other=other):
                self.check("UNKNOWN", final=((PARENT, State.GONE), (other, State.GONE)))

    def test_missing_or_unbound_scratch(self):
        self.check("UNKNOWN", scratch_id=None)
        self.check("UNKNOWN", scratch_id=None, scratch_state=State.PRESENT)
        self.check("UNKNOWN", scratch_state=State.UNKNOWN)

    def test_positive_exact_residue(self):
        self.check("RESIDUE", final=((PARENT, State.GONE), (CHILD, State.PRESENT)))
        self.check("RESIDUE", scratch_state=State.PRESENT)
        self.check("RESIDUE", coverage_complete=False, final=((CHILD, State.PRESENT),))
        self.check("RESIDUE", coverage_complete=False, final=(), scratch_state=State.PRESENT)

    def test_duplicates_and_conflicts_withhold(self):
        self.check("UNKNOWN", launched=(PARENT, CHILD, CHILD), scratch_state=State.PRESENT)
        self.check("UNKNOWN", final=GOOD.final + ((CHILD, State.PRESENT),))
        self.check("UNKNOWN", final=GOOD.final + ((CHILD, State.GONE),))

    def test_truncated_or_malformed_inputs(self):
        self.check("UNKNOWN", launched=(PARENT,) * 257)
        self.check("UNKNOWN", final=((PARENT, State.GONE),) * 257)
        self.check("UNKNOWN", final=((PARENT, "gone"), (CHILD, State.GONE)))
        self.check("UNKNOWN", final=((PARENT,),))
        self.check("UNKNOWN", coverage_complete=1)
        self.check("UNKNOWN", launched=(replace(PARENT, pid=True), CHILD))
        self.assertEqual(tuple(classify(BINDING, {})), ("UNKNOWN", False))

    def test_loop_supplies_no_operator_outcome(self):
        with self.assertRaises(TypeError):
            classify(BINDING, GOOD, "timed-out")


class PidDomainDeltaTests(unittest.TestCase):
    def check_pair(self, want, first, second, **changes):
        older = (CHILD, first)
        newer = (REUSED_PID, second)
        for final in ((older, newer), (newer, older)):
            with self.subTest(final=final, changes=changes):
                observed = replace(GOOD, launched=(CHILD, REUSED_PID), final=final,
                                   **changes)
                self.assertEqual(tuple(classify(BINDING, observed)), (want, False))

    def test_conflicting_live_instances_are_unknown(self):
        self.check_pair("UNKNOWN", State.PRESENT, State.PRESENT)
        self.check_pair("UNKNOWN", State.PRESENT, State.PRESENT,
                        scratch_state=State.PRESENT)

    def test_gone_and_present_is_legitimate_pid_reuse(self):
        self.check_pair("RESIDUE", State.GONE, State.PRESENT)

    def test_both_gone_require_complete_exact_proof(self):
        self.check_pair("CLEAN", State.GONE, State.GONE)
        self.check_pair("UNKNOWN", State.GONE, State.GONE, coverage_complete=False)
        self.check_pair("UNKNOWN", State.GONE, State.GONE, scratch_state=State.UNKNOWN)

    def test_binding_and_no_launch_controls(self):
        self.check_pair("UNKNOWN", State.GONE, State.PRESENT,
                        invocation=replace(BINDING, run_id="other-run"))
        self.check_pair("UNKNOWN", State.GONE, State.PRESENT, scratch_id="other-scratch")
        self.check_pair("UNKNOWN", State.GONE, State.PRESENT, no_launch_verified=True)


if __name__ == "__main__":
    unittest.main()
