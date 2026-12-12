"""Private synthetic discriminator for archive creation attribution."""

from dataclasses import dataclass
from enum import Enum
import re


class Attribution(Enum):
    ATTRIBUTED_MODEL = "ATTRIBUTED_MODEL"
    UNVERIFIED = "UNVERIFIED"


class InsertKind(Enum):
    DURABLE_INDEX_INSERT = "DURABLE_INDEX_INSERT"
    ACKNOWLEDGEMENT = "ACKNOWLEDGEMENT"
    IGNORE_OR_DEDUP = "IGNORE_OR_DEDUP"


@dataclass(frozen=True)
class Identity:
    scope: str
    case: str
    generation: str
    object_id: str
    lineage: str
    inner_digest: str


@dataclass(frozen=True)
class EnrolledAttempt:
    identity: Identity
    attempt: str
    observer: str
    writer: str
    packet_digest: str


@dataclass(frozen=True)
class Before:
    identity: Identity
    attempt: str
    observer: str
    seq: int
    complete: bool
    index_absent: bool


@dataclass(frozen=True)
class Insert:
    identity: Identity
    attempt: str
    writer: str
    seq: int
    event_id: str
    packet_digest: str
    kind: InsertKind
    durable: bool


@dataclass(frozen=True)
class After:
    identity: Identity
    attempt: str
    observer: str
    seq: int
    complete: bool
    indexed: bool
    packet_digest: str
    origin_event_id: str


def _label(value):
    return type(value) is str and bool(value) and not value.isspace()


def _digest(value):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _identity(value):
    return (
        type(value) is Identity
        and all(_label(label) for label in (
            value.scope, value.case, value.generation, value.object_id, value.lineage,
        ))
        and _digest(value.inner_digest)
    )


def _sequence(value):
    return type(value) is int and value >= 0


def attribute_archive_creation(enrolled, before, insertion, after):
    """Compare injected same-lineage evidence; never observe or authorize work."""
    if not (
        type(enrolled) is EnrolledAttempt
        and _identity(enrolled.identity)
        and all(_label(label) for label in (enrolled.attempt, enrolled.observer, enrolled.writer))
        and enrolled.observer != enrolled.writer
        and _digest(enrolled.packet_digest)
        and type(before) is Before
        and type(insertion) is Insert
        and type(after) is After
    ):
        return Attribution.UNVERIFIED
    for record in (before, insertion, after):
        if not (
            _identity(record.identity) and record.identity == enrolled.identity
            and _label(record.attempt) and record.attempt == enrolled.attempt
            and _sequence(record.seq)
        ):
            return Attribution.UNVERIFIED
    if not (
        before.seq < insertion.seq < after.seq
        and _label(before.observer) and _label(after.observer)
        and before.observer == after.observer == enrolled.observer
        and _label(insertion.writer) and insertion.writer == enrolled.writer
        and before.complete is True and before.index_absent is True
        and insertion.kind is InsertKind.DURABLE_INDEX_INSERT and insertion.durable is True
        and _label(insertion.event_id)
        and _digest(insertion.packet_digest) and insertion.packet_digest == enrolled.packet_digest
        and after.complete is True and after.indexed is True
        and _digest(after.packet_digest) and after.packet_digest == enrolled.packet_digest
        and _label(after.origin_event_id) and after.origin_event_id == insertion.event_id
    ):
        return Attribution.UNVERIFIED
    return Attribution.ATTRIBUTED_MODEL
