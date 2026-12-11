"""Pure synthetic two-case PREP admission diagnostic, never a RUN gate."""
from dataclasses import dataclass
from enum import Enum
from hashlib import sha256


class Asset(Enum):
    PLAN = "plan"
    CENSUS = "census"
    PICKUP = "pickup-role-input"
    SYSTEM_ONE = "system-one-role-input"
    RECIPIENT = "recipient-role-input"
    FRONTIER = "frontier"
    POINTER = "pointer"
    PHASE_OBSERVATIONS = "phase-observations"
    ORDER_LINKS = "phase-order-links"
    PHASE_ORACLE = "phase-oracle"


class ReadKind(Enum):
    FRESH_OPEN = "fresh-open"
    RETAINED_HANDLE = "pre-cleanup-handle"
    ACK = "transport-ack"
    DIGEST_ONLY = "digest-only"


class Gate(str, Enum):
    HOLD_PREP = "hold-prep-pair"
    HOLD_RUN_DECISION = "hold-run-decision"
    NEXT_EXISTING_GATE = "diagnostic-next-existing-gate-only"


@dataclass(frozen=True, slots=True)
class LaneKey:
    lane: str
    scope: str
    case: str
    run: str
    retained_root: str


@dataclass(frozen=True, slots=True)
class AssetPin:
    role: Asset
    object_id: str
    length: int
    digest: str


@dataclass(frozen=True, slots=True)
class OpenedAsset:
    role: Asset
    object_id: str
    raw: bytes


@dataclass(frozen=True, slots=True)
class Stamp:
    event: str
    ordinal: int
    tick: int


@dataclass(frozen=True, slots=True)
class LaneOracle:
    key: LaneKey
    reopen_event: str
    assets: tuple[AssetPin, ...]


@dataclass(frozen=True, slots=True)
class PairOracle:
    pair: str
    attempt: str
    window: str
    producer: str
    cleanup_observer: str
    opener: str
    order_observer: str
    cleanup_event: str
    temp_root: str
    custody: str
    window_start: int
    window_end: int
    lanes: tuple[LaneOracle, LaneOracle]


@dataclass(frozen=True, slots=True)
class CleanupObservation:
    pair: str
    attempt: str
    window: str
    observer: str
    temp_root: str
    prep_temp_clean: bool
    stamp: Stamp


@dataclass(frozen=True, slots=True)
class FreshOpen:
    pair: str
    attempt: str
    window: str
    opener: str
    custody: str
    key: LaneKey
    read_kind: ReadKind
    stamp: Stamp
    members: tuple[OpenedAsset, ...]


@dataclass(frozen=True, slots=True)
class OrderedObservation:
    pair: str
    attempt: str
    window: str
    observer: str
    stamps: tuple[Stamp, ...]


@dataclass(frozen=True, slots=True)
class RunDecision:
    pair: str
    attempt: str
    window: str
    key: LaneKey
    plan_digest: str
    decision_id: str
    owner: str
    generation: str
    valid_from: int
    valid_until: int


@dataclass(frozen=True, slots=True)
class CurrentDecisionContext:
    owner: str
    generation: str
    tick: int
    requested_lane: str


_HEX = frozenset("0123456789abcdef")
_ASSETS = tuple(Asset)
_MAX_MEMBER = 65536


def _id(value):
    return type(value) is str and len(value) == 64 and all(c in _HEX for c in value)


def _int(value):
    return type(value) is int and value >= 0


def _key(value):
    return (type(value) is LaneKey and type(value.lane) is str and value.lane in ("healthy", "lag")
            and all(_id(v) for v in (value.scope, value.case, value.run, value.retained_root)))


def _stamp(value):
    return (type(value) is Stamp and _id(value.event) and _int(value.ordinal) and _int(value.tick))


def _oracle(p):
    if (type(p) is not PairOracle or not all(_id(v) for v in (
            p.pair, p.attempt, p.window, p.producer, p.cleanup_observer, p.opener, p.order_observer,
            p.cleanup_event, p.temp_root, p.custody))
            or len({p.producer, p.cleanup_observer, p.opener, p.order_observer}) != 4
            or not _int(p.window_start) or not _int(p.window_end) or p.window_start >= p.window_end
            or type(p.lanes) is not tuple or len(p.lanes) != 2):
        return False
    all_objects, all_peers, events = set(), set(), {p.cleanup_event}
    for name, lane in zip(("healthy", "lag"), p.lanes):
        if (type(lane) is not LaneOracle or not _key(lane.key) or lane.key.lane != name
                or not _id(lane.reopen_event) or lane.reopen_event in events
                or type(lane.assets) is not tuple or len(lane.assets) != len(_ASSETS)):
            return False
        ids = {lane.key.scope, lane.key.case, lane.key.run, lane.key.retained_root}
        if len(ids) != 4 or ids & (all_peers | {p.temp_root}):
            return False
        all_peers.update(ids)
        events.add(lane.reopen_event)
        for role, member in zip(_ASSETS, lane.assets):
            if (type(member) is not AssetPin or member.role is not role or not _id(member.object_id)
                    or not _id(member.digest) or not _int(member.length) or not 1 <= member.length <= _MAX_MEMBER
                    or member.object_id in all_objects or member.object_id in {p.temp_root, p.custody}):
                return False
            all_objects.add(member.object_id)
    return not all_objects & all_peers


def _scope(p, observation):
    # Called only on closed exact dataclass shapes.
    return (all(_id(v) for v in (observation.pair, observation.attempt, observation.window))
            and (observation.pair, observation.attempt, observation.window) ==
            (p.pair, p.attempt, p.window))


def _fresh(p, lane, opened):
    if (type(opened) is not FreshOpen or not _scope(p, opened) or not _key(opened.key)
            or opened.key != lane.key or not _id(opened.opener) or opened.opener != p.opener
            or not _id(opened.custody) or opened.custody != p.custody
            or opened.read_kind is not ReadKind.FRESH_OPEN or not _stamp(opened.stamp)
            or opened.stamp.event != lane.reopen_event
            or type(opened.members) is not tuple or len(opened.members) != len(_ASSETS)):
        return False
    for expected, actual in zip(lane.assets, opened.members):
        if (type(actual) is not OpenedAsset or actual.role is not expected.role
                or not _id(actual.object_id) or actual.object_id != expected.object_id
                or type(actual.raw) is not bytes or len(actual.raw) != expected.length
                or sha256(actual.raw).hexdigest() != expected.digest):
            return False
    return True


def _pair(p, cleanup, opens, order, now):
    if (not _oracle(p) or type(cleanup) is not CleanupObservation or not _scope(p, cleanup)
            or not _id(cleanup.observer) or cleanup.observer != p.cleanup_observer
            or not _id(cleanup.temp_root) or cleanup.temp_root != p.temp_root
            or cleanup.prep_temp_clean is not True or not _stamp(cleanup.stamp)
            or cleanup.stamp.event != p.cleanup_event or type(opens) is not tuple or len(opens) != 2
            or type(order) is not OrderedObservation or not _scope(p, order)
            or not _id(order.observer) or order.observer != p.order_observer
            or type(order.stamps) is not tuple or len(order.stamps) != 3 or not _int(now)
            or not p.window_start <= now < p.window_end):
        return False
    if not all(_fresh(p, lane, opened) for lane, opened in zip(p.lanes, opens)):
        return False
    actual = (cleanup.stamp, opens[0].stamp, opens[1].stamp)
    # Canonical lane tuple is not arrival order; the independent event
    # stamps may establish either order between the two actual reopens.
    expected_order = tuple(sorted(actual, key=lambda s: s.ordinal))
    if (any(not _stamp(stamp) for stamp in order.stamps) or order.stamps != expected_order
            or expected_order[0] != cleanup.stamp):
        return False
    prior_ordinal, prior_tick = -1, p.window_start
    for stamp in expected_order:
        if stamp.ordinal <= prior_ordinal or not prior_tick <= stamp.tick <= now:
            return False
        prior_ordinal, prior_tick = stamp.ordinal, stamp.tick
    return True


def _decision_shape(decision):
    return (type(decision) is RunDecision and _key(decision.key)
            and all(_id(v) for v in (decision.pair, decision.attempt, decision.window, decision.plan_digest,
                                     decision.decision_id, decision.owner, decision.generation))
            and _int(decision.valid_from) and _int(decision.valid_until) and decision.valid_from < decision.valid_until)


def evaluate(oracle, cleanup, opens, order, expected_decision, supplied_decision, current):
    """Bounded diagnostic only: no usable plan, launch inputs or effects.

    Oracle pins, independent actor/ordering roles and current decision
    context are trusted *inputs* to the synthetic model, not authenticated
    by it. No check here can observe cleanup or fresh storage by itself.
    """
    now = current.tick if type(current) is CurrentDecisionContext else None
    if not _pair(oracle, cleanup, opens, order, now):
        return Gate.HOLD_PREP
    if (not _decision_shape(expected_decision) or not _decision_shape(supplied_decision)
            or expected_decision != supplied_decision or not _scope(oracle, supplied_decision)
            or not _id(current.owner) or not _id(current.generation)
            or type(current.requested_lane) is not str
            or (supplied_decision.owner, supplied_decision.generation, supplied_decision.key.lane)
                != (current.owner, current.generation, current.requested_lane)
            or not supplied_decision.valid_from <= now < supplied_decision.valid_until):
        return Gate.HOLD_RUN_DECISION
    chosen = oracle.lanes[0 if current.requested_lane == "healthy" else 1]
    if (supplied_decision.key != chosen.key
            or supplied_decision.plan_digest != chosen.assets[0].digest):
        return Gate.HOLD_RUN_DECISION
    return Gate.NEXT_EXISTING_GATE
