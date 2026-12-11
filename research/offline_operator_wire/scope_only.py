"""Pure preregistration oracle; no child, receipt creation or host launch."""
import json
from pathlib import Path

from .foreign_control import qualify, require
from .runner import sha, wire

RECIPIENT_PIN = "2abde600900ab9a57b6f93f1f5468a15826257d1851d2ff7008368de9eb753f7"


def verify_scope_only(frame, enrollment_bytes, expected):
    enrollment = qualify(frame, enrollment_bytes, expected)
    candidate = Path(__file__).resolve().parents[1] / "system_one_recipient_stdio/recipient.py"
    require(sha(candidate.read_bytes()) == RECIPIENT_PIN)
    from research.system_one_recipient_stdio import recipient

    original = json.loads(frame)
    # Check a legitimate target counterfactual using local copies, never the
    # real target enrollment or transport. Scope is the only view difference;
    # recompute the independent test wire pin because it includes that scope.
    require(original["status"] == enrollment["status"] == "CURRENT_EVIDENCE_UNAVAILABLE")
    target_frame = wire({**original, "scope": enrollment["scope"]})
    target = dict(enrollment, wire_sha256=sha(target_frame))
    run_id = expected["run_id"]
    counterfactual = recipient.decide(target_frame, target, run_id)
    require(counterfactual["status"] == "CURRENT_EVIDENCE_UNAVAILABLE"
            and counterfactual["scope"] == enrollment["scope"]
            and counterfactual["authorizes_action"] is False)
    # A generic failure on BOTH inputs is not evidence for scope isolation.
    try:
        recipient.decide(frame, enrollment, run_id)
    except ValueError:
        return {"scope_only_preregistration": True,
                "child_refusal_observed": False, "authorizes_action": False}
    require(False)
