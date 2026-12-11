"""Synthetic C3 pointer continuity across independently observed pair cleanup."""
from dataclasses import asdict, dataclass
from enum import Enum

from . import fixture_manifest as logical
from . import prep_pair_model as pair
from .logical_fixture_oracle import SCOPES, digest, fixture_pins, wire


class PointerGate(str, Enum):
    HOLD_BOTH = "hold-both-c3-pointer-evidence"
    MATCHED_MODELED_PAIR_ONLY = "matched-modeled-c3-pointer-pair-only"


@dataclass(frozen=True, slots=True)
class CaptureEnrollment:
    custodian: str
    healthy_event: str
    lag_event: str


@dataclass(frozen=True, slots=True)
class Capture:
    pair: str
    attempt: str
    window: str
    custodian: str
    custody: str
    key: pair.LaneKey
    stamp: pair.Stamp
    frontier: pair.OpenedAsset
    pointer: pair.OpenedAsset


def _identity(value):
    return type(value) is str and len(value) == 64 and all(c in "0123456789abcdef" for c in value)


def _stamp(stamp):
    return (type(stamp) is pair.Stamp and _identity(stamp.event)
            and type(stamp.ordinal) is int and stamp.ordinal >= 0
            and type(stamp.tick) is int and stamp.tick >= 0)


def _envelopes(label):
    c3 = fixture_pins(label)[2]
    cut = {"scope": asdict(SCOPES[label]), "sequence": c3.committed_seq, "head_sha256": c3.head_sha256}
    frontier = wire({"schema": "orderguard.synthetic-c3-frontier/v1", **cut})
    pointer = wire({"schema": "orderguard.synthetic-c3-pointer/v1", **cut,
                    "frontier_sha256": digest(frontier)})
    return frontier, pointer


def _member(members, role):
    # Only called on complete member lists screened by the existing pair model.
    return next(member for member in members if member.role is role)


def _capture_matches(oracle, enrollment, capture, lane, opened, event, scope):
    if (type(capture) is not Capture or not _stamp(capture.stamp)
            or capture.stamp.event != event or not all(_identity(field) for field in (
                capture.pair, capture.attempt, capture.window, capture.custody, capture.custodian))
            or (capture.pair, capture.attempt, capture.window, capture.custody, capture.custodian) != (
                oracle.pair, oracle.attempt, oracle.window, oracle.custody, enrollment.custodian)
            or type(capture.key) is not pair.LaneKey or capture.key != lane.key):
        return False
    for actual, role, raw in zip((capture.frontier, capture.pointer),
                                 (pair.Asset.FRONTIER, pair.Asset.POINTER), _envelopes(scope)):
        after = _member(opened.members, role)
        if (type(actual) is not pair.OpenedAsset or actual.role is not role
                or not _identity(actual.object_id) or actual.object_id != after.object_id
                or type(actual.raw) is not bytes or actual.raw != raw or after.raw != raw):
            return False
    return True


def evaluate(oracle, enrollment, captures, cleanup, opens, order, now, manifest, comparisons):
    """No authentication, observed facts, operation arguments or RUN authority.

    Independent actors, event order, retained object identities, and enrolled
    digest facts are modeled inputs. The older pair comparator is recomputed,
    not accepted as a supplied trusted verdict. No RUN decision is offered.
    """
    bad = PointerGate.HOLD_BOTH
    if (type(enrollment) is not CaptureEnrollment or type(oracle) is not pair.PairOracle
            or type(now) is not int or type(captures) is not tuple or len(captures) != 2
            or type(comparisons) is not tuple or len(comparisons) != 2
            or type(order) is not pair.OrderedObservation or type(order.stamps) is not tuple
            or len(order.stamps) != 5 or not all(_stamp(stamp) for stamp in order.stamps)
            or not all(_identity(v) for v in (enrollment.custodian, enrollment.healthy_event,
                                             enrollment.lag_event))):
        return bad

    # In the pinned pair model, absent decisions can never pass the decision
    # gate. HOLD_RUN_DECISION therefore marks a successful *modeled* byte gate.
    scope = pair.CurrentDecisionContext("", "", now, "")
    base_order = pair.OrderedObservation(order.pair, order.attempt, order.window,
                                          order.observer, order.stamps[2:])
    if pair.evaluate(oracle, cleanup, opens, base_order, None, None, scope) is not pair.Gate.HOLD_RUN_DECISION:
        return bad
    actors = (oracle.producer, oracle.cleanup_observer, oracle.opener, oracle.order_observer)
    if enrollment.custodian in actors:
        return bad
    for i, (label, event, desired) in enumerate((
            ("complete", enrollment.healthy_event, logical.Comparison.MATCHED_MODELED_HEALTHY),
            ("lag", enrollment.lag_event, logical.Comparison.MATCHED_MODELED_LAG))):
        lane, capture, opened, comparison = oracle.lanes[i], captures[i], opens[i], comparisons[i]
        if (lane.key.scope != digest(wire(asdict(SCOPES[label])))
                or not _capture_matches(oracle, enrollment, capture, lane, opened, event, label)
                or type(comparison) is not tuple or len(comparison) != 2):
            return bad
        ctx, read = comparison
        if (type(ctx) is not logical.ComparisonContext
                or (ctx.lane, ctx.attempt, ctx.producer, ctx.witness)
                != (label, oracle.attempt, oracle.producer, oracle.opener)
                or (label == "lag" and ctx.retained_pointer_sha256 != digest(capture.pointer.raw))
                or logical.compare(ctx, manifest, read) is not desired):
            return bad

    preserved = (captures[0].stamp, captures[1].stamp)
    ordered_captures = tuple(sorted(preserved, key=lambda stamp: stamp.ordinal))
    if (order.stamps[:2] != ordered_captures or len({stamp.event for stamp in order.stamps}) != 5
            or ordered_captures[0].tick < oracle.window_start):
        return bad
    for prior, later in zip(order.stamps, order.stamps[1:]):
        if prior.ordinal >= later.ordinal or prior.tick > later.tick:
            return bad
    return PointerGate.MATCHED_MODELED_PAIR_ONLY
