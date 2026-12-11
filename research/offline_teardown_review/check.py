"""Classify already trusted teardown observations; never collect them."""

from dataclasses import dataclass
from enum import Enum
from typing import NamedTuple


class State(Enum):
    GONE = "gone"
    PRESENT = "present"
    UNKNOWN = "unknown"


class Result(NamedTuple):
    status: str
    authorizes_action: bool = False


@dataclass(frozen=True)
class Invocation:
    run_id: str
    seal_sha256: str
    scratch_id: str


@dataclass(frozen=True)
class Process:
    boot_id: str
    pid: int
    start_id: str


@dataclass(frozen=True)
class Observation:
    invocation: Invocation
    launch_closed: bool
    coverage_complete: bool
    no_launch_verified: bool
    launched: tuple[Process, ...]
    final: tuple[tuple[Process, State], ...]
    scratch_id: str | None
    scratch_state: State


_CLEAN = Result("CLEAN")
_RESIDUE = Result("RESIDUE")
_UNKNOWN = Result("UNKNOWN")
_MAX_ROWS = 256


def _token(value):
    return type(value) is str and 0 < len(value) <= 128 and all(
        33 <= ord(ch) <= 126 for ch in value
    )


def _binding(value):
    return (type(value) is Invocation
            and _token(value.run_id) and _token(value.scratch_id)
            and type(value.seal_sha256) is str and len(value.seal_sha256) == 64
            and all(ch in "0123456789abcdef" for ch in value.seal_sha256))


def _identity(value):
    return (type(value) is Process and _token(value.boot_id) and _token(value.start_id)
            and type(value.pid) is int and 0 < value.pid < 2**63)


def classify(expected: Invocation, observed: Observation) -> Result:
    """Check the supplied binding and coverage. Trust is a caller prerequisite."""
    if (not _binding(expected) or type(observed) is not Observation
            or not _binding(observed.invocation) or observed.invocation != expected):
        return _UNKNOWN
    if (any(type(flag) is not bool for flag in (
            observed.launch_closed, observed.coverage_complete, observed.no_launch_verified))
            or not observed.launch_closed or type(observed.launched) is not tuple
            or type(observed.final) is not tuple
            or len(observed.launched) > _MAX_ROWS or len(observed.final) > _MAX_ROWS
            or type(observed.scratch_state) is not State):
        return _UNKNOWN

    if any(not _identity(proc) for proc in observed.launched):
        return _UNKNOWN
    enrolled = set(observed.launched)
    if (len(enrolled) != len(observed.launched)
            or (enrolled and observed.no_launch_verified)):
        return _UNKNOWN

    final = {}
    for row in observed.final:
        if (type(row) is not tuple or len(row) != 2 or not _identity(row[0])
                or type(row[1]) is not State or row[0] not in enrolled or row[0] in final):
            return _UNKNOWN
        final[row[0]] = row[1]

    if observed.scratch_id is None:
        if observed.scratch_state is not State.UNKNOWN:
            return _UNKNOWN
    elif not _token(observed.scratch_id) or observed.scratch_id != expected.scratch_id:
        return _UNKNOWN

    # Two start identities cannot both be live at the closed boundary
    # for the same PID in this boot/PID domain. Check before any residue.
    present_slots = set()
    for process, state in final.items():
        if state is State.PRESENT:
            slot = (process.boot_id, process.pid)
            if slot in present_slots:
                return _UNKNOWN
            present_slots.add(slot)

    if observed.scratch_state is State.PRESENT or present_slots:
        return _RESIDUE

    if (observed.coverage_complete and (enrolled or observed.no_launch_verified)
            and final.keys() == enrolled and all(state is State.GONE for state in final.values())
            and observed.scratch_state is State.GONE):
        return _CLEAN
    return _UNKNOWN
