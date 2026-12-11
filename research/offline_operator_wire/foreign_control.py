"""Pure fixture preflight: foreign-scope input must reach the actual child."""
import json

from .boundary import BoundaryFailure
from .runner import sha, wire
from .terminal import terminal_result


def require(ok):
    if not ok:
        raise BoundaryFailure("FOREIGN_CONTROL_UNVERIFIED")


def canonical(raw, digest, ceiling):
    require(type(raw) is bytes and 0 < len(raw) <= ceiling and sha(raw) == digest)
    obj = json.loads(raw)
    require(type(obj) is dict and wire(obj) == raw)
    return obj


def qualify(frame, enrollment_bytes, expected):
    """Check independently supplied exact bytes before a separately approved run."""
    try:
        offered = canonical(frame, expected["frame_sha256"], 65536)
        enrollment = canonical(enrollment_bytes, expected["enrollment_sha256"], 131072)
        require(offered["schema"] == "og.system-one-pickup-view/v1"
                and enrollment["schema"] == "og.system-one-recipient.enrollment/v1"
                and enrollment["wire_sha256"] == expected["frame_sha256"]
                and type(expected["run_id"]) is str and bool(expected["run_id"])
                and enrollment["run_id"] == expected["run_id"]
                and offered["scope"] == expected["foreign_scope"]
                and enrollment["scope"] == expected["target_scope"]
                and offered["scope"] != enrollment["scope"])
        return enrollment
    except (KeyError, TypeError, ValueError, RecursionError):
        raise BoundaryFailure("FOREIGN_CONTROL_UNVERIFIED") from None


def verdict(frame, enrollment_bytes, expected, actual_transport):
    """Do not call this with a supplied-by-caller or synthesized transport receipt."""
    enrollment = qualify(frame, enrollment_bytes, expected)
    _, card = terminal_result(frame, expected["run_id"], enrollment,
                              actual_transport, require_raw=True)
    require(card == {"headline": "Evidence withheld."})
    return {"child_refusal_observed": True, "authorizes_action": False}
