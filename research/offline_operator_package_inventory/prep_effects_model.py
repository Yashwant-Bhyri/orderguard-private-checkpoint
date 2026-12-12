"""Synthetic interrupted-lag effects disposition; never a custody or recovery port."""
from dataclasses import dataclass
from enum import Enum

from .logical_fixture_oracle import SCOPES, TICK, Scope, digest, fixture_pins

SEQ7_HEAD = "bea6f92ee5c3850da2343b68b58982d1fcff7603960a898d879ce23134834903"


class ExecutionKind(Enum):
    NO_START = "independently_observed_no_start"
    STARTED_NO_ACK = "started_no_ack"
    ACKNOWLEDGED = "acknowledged"


class Execution(str, Enum):
    UNKNOWN = "execution_unknown"
    NOT_ATTEMPTED = "not_attempted"
    ACK_UNKNOWN = "acknowledgment_unknown"
    ACKNOWLEDGED = "acknowledged"


class ArchiveKind(Enum):
    ABSENT_INDEX = "independently_observed_absent_index"
    RECONSTRUCTED = "ordinary_reconstruction"
    EXISTING_INDEX_REOPEN = "existing_scoped_archive_reopen"


class Effect(str, Enum):
    NO_START = "not_attempted"
    PARTIAL = "observed_partial"
    COMPLETE_AT_READBACK = "observed_complete_at_readback_not_attributed"
    UNVERIFIED = "effects_unverified"


class Retention(str, Enum):
    ABSENT_AT_READBACK = "archive_absence_observed_at_readback"
    RETAINED_AT_READBACK = "archive_reopened_at_readback"
    UNVERIFIED = "archive_retention_unverified"


class Pair(str, Enum):
    HOLD = "hold_both"
    RETENTION_EVIDENCE_ONLY = "retention_evidence_only_not_pair_ready"


@dataclass(frozen=True, slots=True)
class Enrollment:
    attempt: str
    producer: str
    witness: str
    pointer_sha256: str


@dataclass(frozen=True, slots=True)
class ExecutionFact:
    attempt: str
    witness: str
    kind: ExecutionKind


@dataclass(frozen=True, slots=True)
class ArchiveFact:
    attempt: str
    witness: str
    scope: Scope
    kind: ArchiveKind
    inner_sha256: str | None
    packet: bytes | None


@dataclass(frozen=True, slots=True)
class Observation:
    attempt: str
    witness: str
    scope: Scope
    effective_tick: int
    writer_seq: int
    writer_head: str
    publication_seq: int
    publication_head: str
    pointer_sha256: str
    current_packet: bytes | None
    archive: ArchiveFact | None
    status: str = "PUBLICATION_LAG"


@dataclass(frozen=True, slots=True)
class Disposition:
    execution: Execution
    effects: Effect
    retention: Retention
    pair: Pair


def _sha(value):
    return (type(value) is str and len(value) == 64
            and all(ch in "0123456789abcdef" for ch in value))


def _scope(value):
    return (type(value) is Scope and all(type(v) is str for v in (
        value.tenant, value.book, value.generation)) and value == SCOPES["lag"])


def _scoped(fact, enrollment):
    return (_sha(fact.attempt) and _sha(fact.witness) and
            fact.attempt == enrollment.attempt and fact.witness == enrollment.witness)


def classify(enrollment, execution=None, observation=None):
    """Screen independently shaped, injected claims about the C4 lag step.

    No role, chronology, store, operation, custody, or physical effect is
    authenticated. Valid retained readback never attributes when/by whom it
    was created, and the return value is never permission to act on the pair.
    """
    unknown = Retention.UNVERIFIED
    if (type(enrollment) is not Enrollment or not all(_sha(v) for v in (
            enrollment.attempt, enrollment.producer, enrollment.witness,
            enrollment.pointer_sha256)) or enrollment.producer == enrollment.witness):
        return Disposition(Execution.UNKNOWN, Effect.UNVERIFIED, unknown, Pair.HOLD)

    run = Execution.UNKNOWN
    if type(execution) is ExecutionFact and _scoped(execution, enrollment):
        if execution.kind is ExecutionKind.NO_START:
            run = Execution.NOT_ATTEMPTED
        elif execution.kind is ExecutionKind.STARTED_NO_ACK:
            run = Execution.ACK_UNKNOWN
        elif execution.kind is ExecutionKind.ACKNOWLEDGED:
            run = Execution.ACKNOWLEDGED

    def result(effects=Effect.UNVERIFIED, retention=unknown):
        if run is Execution.NOT_ATTEMPTED:
            return Disposition(run, Effect.NO_START, retention, Pair.HOLD)
        pair = (Pair.RETENTION_EVIDENCE_ONLY if effects is Effect.COMPLETE_AT_READBACK
                else Pair.HOLD)
        return Disposition(run, effects, retention, pair)

    if (type(observation) is not Observation or not _scoped(observation, enrollment)
            or not _scope(observation.scope) or type(observation.effective_tick) is not int
            or observation.effective_tick != TICK or type(observation.status) is not str
            or observation.status != "PUBLICATION_LAG" or observation.current_packet is not None
            or not _sha(observation.pointer_sha256)
            or observation.pointer_sha256 != enrollment.pointer_sha256
            or type(observation.writer_seq) is not int or not _sha(observation.writer_head)
            or type(observation.publication_seq) is not int or not _sha(observation.publication_head)):
        return result()

    c3, c4 = fixture_pins("lag")[2:]
    if (observation.publication_seq, observation.publication_head) != (
            c3.committed_seq, c3.head_sha256):
        return result()
    writer = (observation.writer_seq, observation.writer_head)
    partial_prefix = writer == (7, SEQ7_HEAD)
    if not partial_prefix and writer != (c4.committed_seq, c4.head_sha256):
        return result()

    archive = observation.archive
    if archive is None:
        return result(Effect.PARTIAL if partial_prefix else Effect.UNVERIFIED)
    if (type(archive) is not ArchiveFact or not _scoped(archive, enrollment)
            or not _scope(archive.scope)):
        return result()
    if (archive.kind is ArchiveKind.ABSENT_INDEX and archive.inner_sha256 is None
            and archive.packet is None):
        return result(Effect.PARTIAL, Retention.ABSENT_AT_READBACK)
    if (not partial_prefix and archive.kind is ArchiveKind.EXISTING_INDEX_REOPEN
            and _sha(archive.inner_sha256) and archive.inner_sha256 == c4.receipt_sha256
            and type(archive.packet) is bytes and archive.packet == c4.packet
            and digest(archive.packet) == c4.full_packet_sha256):
        return result(Effect.COMPLETE_AT_READBACK, Retention.RETAINED_AT_READBACK)
    return result()
