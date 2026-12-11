"""Operator output only. No raw transport or diagnostic data crosses here."""
from research.offline_operator_failure.failure import Reason, Stage, describe_failure
from .boundary import BoundaryFailure
from .terminal import terminal_result


def public_launch_failure(stage, reason):
    failure = describe_failure(stage, reason)
    return {"kind": "launch_failure", "code": failure.code, "message": failure.message}


def render_terminal(frame, run_id, enrollment, actual_transport_receipt):
    try:
        _, card = terminal_result(frame, run_id, enrollment, actual_transport_receipt)
    except BoundaryFailure:
        return public_launch_failure(Stage.EXECUTION, Reason.CHILD_EXIT_WITHOUT_VALIDATED_RESULT)
    return {"kind": "evidence", **card}
