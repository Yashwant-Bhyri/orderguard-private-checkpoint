"""Fixed public messages for the offline launcher's operational failures."""

from enum import Enum, auto
from typing import NamedTuple


class Stage(Enum):
    PREFLIGHT = auto()
    EXECUTION = auto()


class Reason(Enum):
    UNSUPPORTED_HOST = auto()
    TIMEOUT = auto()
    CHILD_EXIT_WITHOUT_VALIDATED_RESULT = auto()


class LaunchFailure(NamedTuple):
    code: str
    message: str


_GENERIC = LaunchFailure(
    "OFFLINE_LAUNCH_FAILED",
    "The offline review did not complete. Contact the workflow owner.",
)
_UNSUPPORTED = LaunchFailure(
    "OFFLINE_HOST_UNSUPPORTED",
    "This host cannot run the offline review. Use the approved offline setup.",
)
_TIMEOUT = LaunchFailure(
    "OFFLINE_LAUNCH_TIMED_OUT",
    "The offline review timed out. Contact the workflow owner.",
)
_NO_RESULT = LaunchFailure(
    "OFFLINE_CHILD_NO_VALIDATED_RESULT",
    "The offline review ended without a validated result. Contact the workflow owner.",
)


def describe_failure(stage: object, reason: object) -> LaunchFailure:
    """Map only recognized stage/reason pairs; never inspect input objects."""
    if stage is Stage.PREFLIGHT and reason is Reason.UNSUPPORTED_HOST:
        return _UNSUPPORTED
    if stage is Stage.EXECUTION:
        if reason is Reason.TIMEOUT:
            return _TIMEOUT
        if reason is Reason.CHILD_EXIT_WITHOUT_VALIDATED_RESULT:
            return _NO_RESULT
    return _GENERIC
