"""Pure PREP operation-receipt model; reads no clock, host, file, or process."""
from dataclasses import dataclass
from enum import Enum


class Status(str, Enum):
    COMPLETE = "complete_operation_pair"
    REFUSED_ORACLE = "refused_oracle"
    UNKNOWN = "unknown_effects_or_evidence"
    PARTIAL = "observed_partial_failure"


@dataclass(frozen=True, slots=True)
class Step:
    lane: str
    scope: str
    ordinal: int
    role: str
    mode: str
    argv_config: str


@dataclass(frozen=True, slots=True)
class Cut:
    writer_seq: int
    writer_head: str
    pointer: str | None


@dataclass(frozen=True, slots=True)
class Expected:
    step: Step
    before: Cut
    after: Cut
    output: str


@dataclass(frozen=True, slots=True)
class Observed:
    step: Step
    before: Cut | None
    after: Cut | None
    output: str | None
    start_tick: int | None
    eof_tick: int | None
    wait_tick: int | None
    exit_code: int | None
    # The input model has only observed exits or uncertainty (including signals,
    # timeout, cancellation, or pending waits), never inferred no-effect.
    ended: str


@dataclass(frozen=True, slots=True)
class Result:
    status: Status
    confirmed: int
    stop_at: int | None
    operation_pair: tuple[Expected, Expected] | None = None


_HEX = frozenset("0123456789abcdef")
_SCHEDULE = (("prepare", "none", 2), ("publish", "initial", 2),
             ("publish", "previous", 4), ("publish", "previous", 6))


def _digest(value):
    return type(value) is str and len(value) == 64 and all(c in _HEX for c in value)


def _cut(value):
    return (type(value) is Cut and type(value.writer_seq) is int and value.writer_seq >= 0
            and _digest(value.writer_head) and (value.pointer is None or _digest(value.pointer)))


def _step(value):
    return (type(value) is Step and type(value.lane) is str and _digest(value.scope)
            and type(value.ordinal) is int and type(value.role) is str and type(value.mode) is str
            and _digest(value.argv_config))


def _valid_oracle(rows):
    if type(rows) is not tuple or len(rows) != 8:
        return False
    scopes = set()
    for offset, lane in ((0, "healthy"), (4, "lag")):
        scope, previous = None, None
        for local, (role, mode, writer_seq) in enumerate(_SCHEDULE):
            expected = rows[offset + local]
            if (type(expected) is not Expected or not _step(expected.step)
                    or not _cut(expected.before) or not _cut(expected.after)
                    or not _digest(expected.output)):
                return False
            step, before, after = expected.step, expected.before, expected.after
            if local == 0:
                scope = step.scope
                if scope in scopes:
                    return False
                scopes.add(scope)
            if ((step.lane, step.scope, step.ordinal, step.role, step.mode)
                    != (lane, scope, offset + local + 1, role, mode)
                    or before.writer_seq != writer_seq or after.writer_seq != writer_seq
                    or before.writer_head != after.writer_head
                    or before.pointer != (previous.after.pointer if previous else None)):
                return False
            if ((role == "prepare" and after.pointer is not None)
                    or (role == "publish" and (after.pointer is None or after.pointer == before.pointer))):
                return False
            # C1 was already appended before layout prepare. Later in-process
            # appends lie between child rows and are not observed here.
            if local == 1 and before.writer_head != previous.after.writer_head:
                return False
            previous = expected
    return True


def verify_operations(expected, observations):
    """Assess one supplied attempt in order; never start a step or release a seal.

    The caller supplies independently pinned expected rows and inert receipts
    from a synthetic observer. Timestamp fields are fake monotonic ticks in
    one clock domain. Missing or contradictory receipts leave effects unknown;
    a scoped nonzero exit with observed pre/post state is a partial failure,
    not rollback proof. Rows after that point are not validated.
    """
    if not _valid_oracle(expected):
        return Result(Status.REFUSED_ORACLE, 0, None)
    if type(observations) is not tuple:
        return Result(Status.UNKNOWN, 0, 1)
    confirmed, previous, closed = 0, None, 0
    for index, want in enumerate(expected):
        unknown = Result(Status.UNKNOWN, confirmed, index + 1)
        if index >= len(observations):
            return unknown
        got = observations[index]
        if (type(got) is not Observed or not _step(got.step) or got.step != want.step
                or not _cut(got.before) or got.before != want.before or not _cut(got.after)
                or not _digest(got.output) or type(got.ended) is not str or got.ended != "exited"
                or type(got.exit_code) is not int or not 0 <= got.exit_code <= 255):
            return unknown
        if previous is not None and got.before.pointer != previous.after.pointer:
            return unknown
        ticks = got.start_tick, got.eof_tick, got.wait_tick
        if (any(type(t) is not int or t < 0 for t in ticks)
                or got.start_tick < closed or min(got.eof_tick, got.wait_tick) < got.start_tick):
            return unknown
        if got.exit_code != 0:
            return Result(Status.PARTIAL, confirmed, index + 1)
        if got.after != want.after or got.output != want.output:
            return unknown
        confirmed += 1
        previous = got if index != 3 else None  # Only pointer linkage is per lane.
        closed = max(got.eof_tick, got.wait_tick)  # Global operation order.
    if len(observations) != 8:
        return Result(Status.UNKNOWN, confirmed, 9)
    return Result(Status.COMPLETE, confirmed, None, (expected[3], expected[7]))
