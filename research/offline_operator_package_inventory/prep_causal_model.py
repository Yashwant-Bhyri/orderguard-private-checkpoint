"""Pure online eligibility over synthetic attempt prefixes; no effect ports."""
from dataclasses import dataclass
from enum import Enum

from .prep_operation_model import Cut, Step, _cut, _step, _valid_oracle
from .prep_phase_model import PhaseFacts, _facts_shape, _phase_oracle, _sha


class State(str, Enum):
    NEXT = "next_child_eligible"
    WAIT = "await_independent_evidence"
    PAIR = "synthetic_pair_eligible"
    STOP = "stop_unverified"


class Kind(Enum):
    START = "child_start"
    EOF = "child_eof"
    WAIT = "child_wait"
    READBACK = "scoped_readback"
    APPEND = "in_process_lag_append"


@dataclass(frozen=True, slots=True)
class Enrollment:
    attempt: str
    observer: str
    order_witness: str


@dataclass(frozen=True, slots=True)
class Start:
    step: Step
    before: Cut


@dataclass(frozen=True, slots=True)
class Wait:
    exit_code: int
    after: Cut


@dataclass(frozen=True, slots=True)
class Append:
    before: Cut
    after: Cut


@dataclass(frozen=True, slots=True)
class Event:
    attempt: str
    reporter: str
    event_id: str
    kind: Kind
    tick: int
    scope: str
    child: int | None
    process: str | None
    detail: Start | Wait | Append | PhaseFacts | str


@dataclass(frozen=True, slots=True)
class OrderFact:
    witness: str
    ordinal: int
    exact_event: Event


@dataclass(frozen=True, slots=True)
class Eligibility:
    state: State
    accepted_events: int
    next_child: int | None = None


_PHASE_BY_CHILD = {3: 0, 4: 1, 7: 2, 8: 3}
_MAX_EVENTS = 30


def _event_shape(e):
    if (type(e) is not Event or type(e.kind) is not Kind or type(e.tick) is not int or e.tick < 0
            or not all(_sha(v) for v in (e.attempt, e.reporter, e.event_id, e.scope))
            or (e.child is not None and (type(e.child) is not int or not 1 <= e.child <= 8))
            or (e.process is not None and not _sha(e.process))):
        return False
    v = e.detail
    if e.kind is Kind.START:
        return type(v) is Start and _step(v.step) and _cut(v.before)
    if e.kind is Kind.WAIT:
        return type(v) is Wait and type(v.exit_code) is int and _cut(v.after)
    if e.kind is Kind.EOF:
        return _sha(v)
    if e.kind is Kind.READBACK:
        return _facts_shape(v)
    return type(v) is Append and _cut(v.before) and _cut(v.after)


def _valid_orders(enrollment, events, orders):
    return (type(enrollment) is Enrollment
            and all(_sha(v) for v in (enrollment.attempt, enrollment.observer, enrollment.order_witness))
            and enrollment.observer != enrollment.order_witness and type(events) is tuple
            and type(orders) is tuple and len(events) == len(orders) <= _MAX_EVENTS)


def assess_prefix(enrollment, expected_ops, expected_phases, events, independent_order):
    """Return only eligibility, using exact as-supplied event order.

    The two identities and ordering facts are independently enrolled fake
    observations; this function cannot authenticate them. Callers cannot
    use a tick alone, a caller's position alone, or a duplicate fact.
    It performs no dispatch, write, or pair seal.
    """
    if (not _valid_orders(enrollment, events, independent_order)
            or not _valid_oracle(expected_ops) or not _phase_oracle(expected_phases, expected_ops)):
        return Eligibility(State.STOP, 0)
    step, phase = 1, "start"
    eof_seen, wait_seen = False, False
    event_ids, process_ids = set(), set()
    process, last_tick = None, -1

    for i, (event, ordering) in enumerate(zip(events, independent_order)):
        stop = Eligibility(State.STOP, i)
        if (not _event_shape(event) or event.attempt != enrollment.attempt
                or event.reporter != enrollment.observer or event.tick < last_tick
                or event.event_id in event_ids or type(ordering) is not OrderFact
                or not _sha(ordering.witness) or ordering.witness != enrollment.order_witness
                or type(ordering.ordinal) is not int or ordering.ordinal != i + 1
                or not _event_shape(ordering.exact_event) or ordering.exact_event != event):
            return stop
        event_ids.add(event.event_id)
        last_tick = event.tick

        if phase in ("append", "lag_readback"):
            c3, c4 = expected_phases[3:]
            if event.scope != c4.scope or event.child is not None or event.process is not None:
                return stop
            if phase == "append":
                before = Cut(6, c3.prefix[-1].head, c3.pointer)
                after = Cut(8, c4.prefix[-1].head, c4.pointer)
                if event.kind is not Kind.APPEND or event.detail != Append(before, after):
                    return stop
                phase = "lag_readback"
            else:
                if event.kind is not Kind.READBACK or event.detail != c4:
                    return stop
                phase = "complete"
            continue
        if phase == "complete":
            return stop

        expected = expected_ops[step - 1]
        if event.scope != expected.step.scope or event.child != step:
            return stop
        if phase == "start":
            if (event.kind is not Kind.START or event.process is None or event.process in process_ids
                    or event.detail != Start(expected.step, expected.before)):
                return stop
            process = event.process
            process_ids.add(process)
            eof_seen, wait_seen = False, False
            phase = "close"
        elif phase == "close":
            if event.process != process:
                return stop
            if event.kind is Kind.EOF and not eof_seen and event.detail == expected.output:
                eof_seen = True
            elif event.kind is Kind.WAIT and not wait_seen and event.detail == Wait(0, expected.after):
                wait_seen = True
            else:
                return stop
            if eof_seen and wait_seen:
                if step in _PHASE_BY_CHILD:
                    phase = "readback"
                else:
                    step, phase = step + 1, "start"
        else:
            if (event.kind is not Kind.READBACK or event.process is not None
                    or event.detail != expected_phases[_PHASE_BY_CHILD[step]]):
                return stop
            if step == 8:
                phase = "append"
            else:
                step, phase = step + 1, "start"

    if phase == "complete":
        return Eligibility(State.PAIR, len(events))
    if phase == "start":
        return Eligibility(State.NEXT, len(events), step)
    return Eligibility(State.WAIT, len(events))
