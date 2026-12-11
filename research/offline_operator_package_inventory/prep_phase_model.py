"""Cross-check synthetic stock operation and readback phases; diagnostic only."""
from dataclasses import dataclass
from enum import Enum

from .prep_operation_model import Status, verify_operations


@dataclass(frozen=True, slots=True)
class WriterRow:
    sequence: int
    head: str
    previous: str | None


@dataclass(frozen=True, slots=True)
class PhaseFacts:
    lane: str
    scope: str
    phase: str
    prefix: tuple[WriterRow, ...]
    pointer: str
    status: str
    current_packet: str | None
    current_receipt: str | None
    archived_c1: str
    archived_c3: str | None = None
    pending_c3_notice: str | None = None
    pending_c3_job: str | None = None
    sibling_c2_completion: str | None = None


@dataclass(frozen=True, slots=True)
class PhaseObservation:
    facts: PhaseFacts
    tick: int


class Disposition(str, Enum):
    MATCH = "synthetic_phase_match"
    OPERATION_STOP = "operation_receipts_incomplete"
    ORACLE_STOP = "phase_oracle_unbound"
    OBSERVATION_STOP = "phase_observations_incomplete"


@dataclass(frozen=True, slots=True)
class Diagnostic:
    disposition: Disposition
    last_confirmed_phase: int
    operation_status: Status


_SCHEDULE = (("healthy", "c2", 3, 4), ("healthy", "c3", 4, 6),
             ("lag", "c2", 7, 4), ("lag", "c3", 8, 6),
             ("lag", "c4", 8, 8))
_HEX = frozenset("0123456789abcdef")


def _sha(value):
    return type(value) is str and len(value) == 64 and all(c in _HEX for c in value)


def _facts_shape(facts):
    if type(facts) is not PhaseFacts or type(facts.prefix) is not tuple:
        return False
    if (any(type(value) is not str for value in (facts.lane, facts.phase, facts.status))
            or not all(_sha(v) for v in (facts.scope, facts.pointer, facts.archived_c1))):
        return False
    optionals = (facts.current_packet, facts.current_receipt, facts.archived_c3,
                 facts.pending_c3_notice, facts.pending_c3_job, facts.sibling_c2_completion)
    if any(value is not None and not _sha(value) for value in optionals):
        return False
    if len(facts.prefix) not in (4, 6, 8):
        return False
    prior, heads = None, set()
    for sequence, row in enumerate(facts.prefix, 1):
        if (type(row) is not WriterRow or type(row.sequence) is not int
                or row.sequence != sequence or not _sha(row.head) or row.head in heads
                or (row.previous is not None and not _sha(row.previous))
                or row.previous != prior):
            return False
        prior = row.head
        heads.add(prior)
    return True


def _phase_oracle(expected_phases, expected_ops):
    if type(expected_phases) is not tuple or len(expected_phases) != len(_SCHEDULE):
        return False
    prior = None
    for info, facts in zip(_SCHEDULE, expected_phases):
        lane, phase, ordinal, prefix_length = info
        op = expected_ops[ordinal - 1]
        if (not _facts_shape(facts) or (facts.lane, facts.phase) != (lane, phase)
                or facts.scope != op.step.scope or len(facts.prefix) != prefix_length
                or facts.pointer != op.after.pointer):
            return False
        # Bind both publication heads, plus the earlier C1 cut, to
        # operation receipts. For C4, row 6 is still the exact published C3.
        offset = 0 if lane == "healthy" else 4
        for cut, op_index in ((2, 1), (4, 2), (6, 3)):
            if cut <= prefix_length and facts.prefix[cut - 1].head != expected_ops[offset + op_index].after.writer_head:
                return False
        if prior is not None and prior.lane == lane:
            if (facts.prefix[:len(prior.prefix)] != prior.prefix
                    or facts.archived_c1 != prior.archived_c1):
                return False
        if phase == "c4":
            if (facts.status != "PUBLICATION_LAG" or facts.current_packet is not None
                    or facts.current_receipt is not None
                    or facts.pointer != prior.pointer or facts.archived_c3 != prior.archived_c3
                    or facts.pending_c3_notice != prior.pending_c3_notice
                    or facts.pending_c3_job != prior.pending_c3_job
                    or facts.sibling_c2_completion != prior.sibling_c2_completion):
                return False
        else:
            if facts.status != "RESOLVED" or facts.current_packet is None or facts.current_receipt is None:
                return False
            if lane == "lag" and phase == "c3":
                if (facts.archived_c3 is None or facts.pending_c3_notice is None
                        or facts.pending_c3_job is None or facts.sibling_c2_completion is None):
                    return False
            elif any(value is not None for value in (facts.archived_c3, facts.pending_c3_notice,
                                                     facts.pending_c3_job, facts.sibling_c2_completion)):
                return False
        prior = facts
    return True


def verify_phases(expected_ops, observed_ops, expected_phases, observed_phases):
    """Return only diagnostic state; no operation pair, fixture, plan or seal."""
    operations = verify_operations(expected_ops, observed_ops)
    if operations.status is not Status.COMPLETE:
        return Diagnostic(Disposition.OPERATION_STOP, 0, operations.status)
    if not _phase_oracle(expected_phases, expected_ops):
        return Diagnostic(Disposition.ORACLE_STOP, 0, operations.status)
    if type(observed_phases) is not tuple:
        return Diagnostic(Disposition.OBSERVATION_STOP, 0, operations.status)

    last_tick = 0
    for index, info in enumerate(_SCHEDULE):
        if index >= len(observed_phases):
            return Diagnostic(Disposition.OBSERVATION_STOP, index, operations.status)
        seen = observed_phases[index]
        ordinal = info[2]
        op = observed_ops[ordinal - 1]
        next_start = observed_ops[ordinal].start_tick if ordinal < 8 else None
        if (type(seen) is not PhaseObservation or not _facts_shape(seen.facts)
                or seen.facts != expected_phases[index] or type(seen.tick) is not int
                or seen.tick <= last_tick or seen.tick < max(op.eof_tick, op.wait_tick)
                or (next_start is not None and seen.tick >= next_start)):
            return Diagnostic(Disposition.OBSERVATION_STOP, index, operations.status)
        last_tick = seen.tick
    if len(observed_phases) != len(_SCHEDULE):
        return Diagnostic(Disposition.OBSERVATION_STOP, len(_SCHEDULE), operations.status)
    return Diagnostic(Disposition.MATCH, len(_SCHEDULE), operations.status)
