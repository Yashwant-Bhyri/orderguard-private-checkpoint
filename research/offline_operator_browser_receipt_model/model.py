"""Pure, synthetic comparator for an offline retirement observation window."""
from dataclasses import dataclass
from enum import Enum
import re


class Outcome(Enum):
    PASS_MODEL = "PASS_MODEL"
    STALE_OBSERVED = "STALE_OBSERVED"
    UNVERIFIED = "UNVERIFIED"


class Arm(Enum):
    WITHDRAWAL = "WITHDRAWAL"
    BFCACHE = "BFCACHE"


class Source(Enum):
    DOM = "DOM"
    PRESENTED_FRAME = "PRESENTED_FRAME"
    RAF = "RAF"
    SCREENSHOT = "SCREENSHOT"


class State(Enum):
    NEUTRAL = "NEUTRAL"
    STALE = "STALE"
    UNKNOWN = "UNKNOWN"


@dataclass(frozen=True)
class Binding:
    trial: str
    fixture: str
    host_run: str
    capture: str
    arm: Arm
    document: str


@dataclass(frozen=True)
class Enrollment:
    binding: Binding
    window_id: str
    observer: str
    start: int
    stop: int


@dataclass(frozen=True)
class Window:
    binding: Binding
    window_id: str
    observer: str
    start: int
    stop: int
    boundary_witnessed: bool
    stop_before_reconciliation: bool


@dataclass(frozen=True)
class Observation:
    binding: Binding
    window_id: str
    observer: str
    source: Source
    ordinal: int
    coverage_from_boundary: bool
    first: bool
    state: State


@dataclass(frozen=True)
class Restore:
    binding: Binding
    window_id: str
    observer: str
    departure_ordinal: int
    restored_event_ordinal: int
    retired_on_departure: bool
    native_trusted_pageshow: bool
    persisted: bool


def _label(value):
    return type(value) is str and bool(value) and not value.isspace()


def _ordinal(value):
    return type(value) is int and value >= 0


def _binding(value):
    return (
        type(value) is Binding
        and all(_label(x) for x in (value.trial, value.host_run, value.capture, value.document))
        and type(value.fixture) is str
        and re.fullmatch(r"[0-9a-f]{40}|[0-9a-f]{64}", value.fixture) is not None
        and type(value.arm) is Arm
    )


def _same(record, enrolled):
    return (
        _binding(record.binding) and record.binding == enrolled.binding
        and _label(record.window_id) and record.window_id == enrolled.window_id
        and _label(record.observer) and record.observer == enrolled.observer
    )


def _observed(sample, enrolled, source):
    if (
        type(sample) is not Observation or not _same(sample, enrolled)
        or sample.source is not source
        or not _ordinal(sample.ordinal)
        or not enrolled.start < sample.ordinal < enrolled.stop
        or sample.coverage_from_boundary is not True or sample.first is not True
        or type(sample.state) is not State
    ):
        return State.UNKNOWN
    return sample.state


def evaluate(enrolled, window, dom, frame, restore=None):
    """Apply only to independently supplied synthetic facts, not browser input collection."""
    if not (
        type(enrolled) is Enrollment and _binding(enrolled.binding)
        and _label(enrolled.window_id) and _label(enrolled.observer)
        and _ordinal(enrolled.start) and _ordinal(enrolled.stop)
        and enrolled.start < enrolled.stop
        and type(window) is Window and _same(window, enrolled)
        and _ordinal(window.start) and _ordinal(window.stop)
        and window.start == enrolled.start and window.stop == enrolled.stop
        and window.boundary_witnessed is True and window.stop_before_reconciliation is True
    ):
        return Outcome.UNVERIFIED
    if enrolled.binding.arm is Arm.BFCACHE:
        if not (
            type(restore) is Restore and _same(restore, enrolled)
            and _ordinal(restore.departure_ordinal) and _ordinal(restore.restored_event_ordinal)
            and restore.departure_ordinal < enrolled.start <= restore.restored_event_ordinal < enrolled.stop
            and restore.retired_on_departure is True
            and restore.native_trusted_pageshow is True and restore.persisted is True
        ):
            return Outcome.UNVERIFIED
    elif restore is not None:
        return Outcome.UNVERIFIED

    dom_state = _observed(dom, enrolled, Source.DOM)
    frame_state = _observed(frame, enrolled, Source.PRESENTED_FRAME)
    # A confirmed stale first observation is adverse even if its peer is missing.
    # A neutral DOM is not a proxy for a picture, or vice versa.
    if State.STALE in (dom_state, frame_state):
        return Outcome.STALE_OBSERVED
    if dom_state is frame_state is State.NEUTRAL:
        return Outcome.PASS_MODEL
    return Outcome.UNVERIFIED
