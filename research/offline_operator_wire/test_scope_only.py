from copy import deepcopy
import unittest

from research.offline_operator_wire.runner import sha, wire
from research.offline_operator_wire.scope_only import verify_scope_only
from research.offline_operator_wire.boundary import BoundaryFailure


def fixture():
    base = {"tenant": "fictional", "book": "target", "generation": "one"}
    foreign = {**base, "book": "foreign"}
    notice = "a" * 64
    frame = dict(schema="og.system-one-pickup-view/v1", scope=foreign, review="test-review",
                 job_id="test-job", notice_id=notice, job_status="pending",
                 status="CURRENT_EVIDENCE_UNAVAILABLE", message="current evidence unavailable",
                 evidence_only=True, authorizes_action=False)
    enrollment = dict(schema="og.system-one-recipient.enrollment/v1", scope=base, review="test-review",
                      job_id="test-job", notice_id=notice, run_id="fictional-run",
                      status="CURRENT_EVIDENCE_UNAVAILABLE", current_cut=None, required=[], source_text={})
    return frame, enrollment, dict(target_scope=base, foreign_scope=foreign, run_id="fictional-run")


def evaluate(frame, enrollment, expected):
    raw = wire(frame)
    en = wire({**enrollment, "wire_sha256": sha(raw)})
    return verify_scope_only(raw, en, dict(expected, frame_sha256=sha(raw), enrollment_sha256=sha(en)))


class ScopeOnlyTests(unittest.TestCase):
    def test_full_valid_target_control_is_distinct_from_foreign_case(self):
        self.assertEqual(evaluate(*fixture()), {"scope_only_preregistration": True,
                          "child_refusal_observed": False, "authorizes_action": False})

    def test_bad_job_or_invalid_shape_cannot_pass_as_scope_only(self):
        base = fixture()
        for change in ({"job_id": "wrong-job"}, {"message": "wrong"}, {"unexpected": True}):
            frame, enrollment, expected = deepcopy(base)
            frame.update(change)
            with self.assertRaises((ValueError, BoundaryFailure)):
                evaluate(frame, enrollment, expected)
