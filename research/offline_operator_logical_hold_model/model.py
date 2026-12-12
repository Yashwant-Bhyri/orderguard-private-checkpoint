"""Synthetic comparison of enrolled logical-hold evidence at two endpoints."""

from dataclasses import dataclass
from enum import Enum
import re


class Outcome(str, Enum):
    MATCHED_ENDPOINTS = "MATCHED_ENDPOINTS"
    OBSERVED_MISMATCH = "OBSERVED_MISMATCH"
    UNVERIFIED = "UNVERIFIED"


class Phase(str, Enum):
    BEFORE = "before"
    AFTER = "after"


@dataclass(frozen=True)
class Binding:
    case: str
    book: str
    generation: str
    review: str
    job: str
    attempt: str


@dataclass(frozen=True)
class Pending:
    notice_id: str
    seq: int
    head: str
    receipt_digest: str


@dataclass(frozen=True)
class JobValues:
    target: Pending
    target_completion: bytes
    sibling_job: str
    sibling_completion: bytes
    # False means positively observed absent in this store snapshot.
    # Missing/unknown must not be represented as False.
    sibling_pending: bool


@dataclass(frozen=True)
class Position:
    seq: int
    head: str
    tick: int


@dataclass(frozen=True)
class Notice:
    notice_id: str
    position: Position
    reason: str
    acknowledged: bool


@dataclass(frozen=True)
class InboxValues:
    notice: Notice
    watermark: Position


@dataclass(frozen=True)
class Enrollment:
    binding: Binding
    jobs_store: str
    inbox_store: str
    jobs: JobValues
    inbox: InboxValues


@dataclass(frozen=True)
class JobEndpoint:
    binding: Binding
    phase: Phase
    store: str
    values: JobValues


@dataclass(frozen=True)
class InboxEndpoint:
    binding: Binding
    phase: Phase
    store: str
    values: InboxValues


@dataclass(frozen=True)
class Endpoints:
    jobs: JobEndpoint | None
    inbox: InboxEndpoint | None


def _label(value):
    return type(value) is str and bool(value) and not value.isspace()


def _number(value):
    return type(value) is int and value >= 0


def _bytes(value):
    return type(value) is bytes and bool(value)


def _sha256(value):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def _position(value):
    return (type(value) is Position and _number(value.seq)
            and _label(value.head) and _number(value.tick))


def _binding(value):
    return type(value) is Binding and all(
        _label(v) for v in (
            value.case, value.book, value.generation, value.review,
            value.job, value.attempt
        )
    )


def _jobs(values):
    if type(values) is not JobValues or type(values.target) is not Pending:
        return False
    target = values.target
    return (
        _label(target.notice_id) and _number(target.seq) and _label(target.head)
        and _sha256(target.receipt_digest) and _bytes(values.target_completion)
        and _label(values.sibling_job) and _bytes(values.sibling_completion)
        and type(values.sibling_pending) is bool
    )


def _inbox(values):
    if type(values) is not InboxValues or type(values.notice) is not Notice:
        return False
    notice = values.notice
    return (
        _label(notice.notice_id) and _position(notice.position)
        and _label(notice.reason) and type(notice.acknowledged) is bool
        and _position(values.watermark)
    )


def _enrolled(expected):
    if (
        type(expected) is not Enrollment or not _binding(expected.binding)
        or not _label(expected.jobs_store) or not _label(expected.inbox_store)
        or expected.jobs_store == expected.inbox_store
        or not _jobs(expected.jobs) or not _inbox(expected.inbox)
    ):
        return False
    target, notice = expected.jobs.target, expected.inbox.notice
    return (
        expected.jobs.sibling_job != expected.binding.job
        and not expected.jobs.sibling_pending and not notice.acknowledged
        and target.notice_id == notice.notice_id
        and (target.seq, target.head) == (notice.position.seq, notice.position.head)
        and expected.inbox.watermark == notice.position
    )


def _captured(endpoints, phase, expected):
    if type(endpoints) is not Endpoints:
        return False
    jobs, inbox = endpoints.jobs, endpoints.inbox
    return (
        type(jobs) is JobEndpoint and type(inbox) is InboxEndpoint
        and _binding(jobs.binding) and _binding(inbox.binding)
        and jobs.binding == inbox.binding == expected.binding
        and jobs.phase is phase and inbox.phase is phase
        and _label(jobs.store) and _label(inbox.store)
        and jobs.store == expected.jobs_store and inbox.store == expected.inbox_store
        and _jobs(jobs.values) and _inbox(inbox.values)
        # A substitute row does not observe the enrolled sibling or notice.
        and jobs.values.sibling_job == expected.jobs.sibling_job
        and inbox.values.notice.notice_id == expected.inbox.notice.notice_id
    )


def compare_hold_endpoints(expected, before, after) -> Outcome:
    """Compare injected values; not an observer, authenticator, or action gate."""
    if (
        not _enrolled(expected)
        or not _captured(before, Phase.BEFORE, expected)
        or not _captured(after, Phase.AFTER, expected)
    ):
        return Outcome.UNVERIFIED
    if all(
        view.jobs.values == expected.jobs and view.inbox.values == expected.inbox
        for view in (before, after)
    ):
        return Outcome.MATCHED_ENDPOINTS
    return Outcome.OBSERVED_MISMATCH
