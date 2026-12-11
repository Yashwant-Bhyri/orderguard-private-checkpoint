from dataclasses import asdict, replace
import unittest

from . import fixture_manifest as logical
from . import prep_pair_model as pair
from . import prep_pointer_model as model
from .logical_fixture_oracle import SCOPES, TICK, digest, fixture_pins, wire


def token(value):
    return digest(value.encode())


def envelope(label, phase):
    p = fixture_pins(label)[phase - 1]
    shared = {"scope": asdict(SCOPES[label]), "sequence": p.committed_seq, "head_sha256": p.head_sha256}
    frontier = wire(shared | {"schema": "orderguard.synthetic-c3-frontier/v1"})
    pointer = wire(shared | {"schema": "orderguard.synthetic-c3-pointer/v1", "frontier_sha256": digest(frontier)})
    return {pair.Asset.FRONTIER: frontier, pair.Asset.POINTER: pointer}


def fixture(phases=(3, 3)):
    manifest = logical.manifest_bytes()
    common = tuple(map(token, ("pair", "attempt", "window")))
    producer, cleanup_agent, opener, order_agent, custodian, temp, custody = tuple(map(
        token, ("producer", "cleanup", "opener", "order", "custodian", "temp", "custody")))
    clean = pair.CleanupObservation(*common, cleanup_agent, temp, True, pair.Stamp(token("clean"), 7, 20))
    lanes, captures, opens, comparisons = [], [], [], []
    for i, (name, label, phase) in enumerate(zip(("healthy", "lag"), ("complete", "lag"), phases)):
        key = pair.LaneKey(name, digest(wire(asdict(SCOPES[label]))), *(token(label + s) for s in ("case", "run", "root")))
        bytes_by_role = envelope(label, phase)
        members = tuple(pair.OpenedAsset(role, token(name + role.value), bytes_by_role.get(role, role.value.encode()))
                        for role in pair.Asset)
        pins = tuple(pair.AssetPin(m.role, m.object_id, len(m.raw), digest(m.raw)) for m in members)
        opened = pair.FreshOpen(*common, opener, custody, key, pair.ReadKind.FRESH_OPEN,
                                pair.Stamp(token(name + "open"), 8 + i, 21 + i), members)
        capture = pair_record(*common, custodian, custody, key,
                              pair.Stamp(token(name + "capture"), 5 + i, 18 + i), members)
        lanes.append(pair.LaneOracle(key, opened.stamp.event, pins))
        captures.append(capture)
        opens.append(opened)
        c3, c4 = fixture_pins(label)[2:]
        writer = c4 if i else c3
        pointer = digest(bytes_by_role[pair.Asset.POINTER]) if i else None
        comparisons.append((
            logical.ComparisonContext(label, SCOPES[label], common[1], producer, opener, digest(manifest), pointer),
            logical.ModeledRead(label, SCOPES[label], common[1], opener, TICK,
                               logical.Status.PUBLICATION_LAG if i else logical.Status.RESOLVED,
                               writer.committed_seq, writer.head_sha256, c3.committed_seq, c3.head_sha256,
                               None if i else c3.packet, c3.packet if i else None, pointer)))
    oracle = pair.PairOracle(*common, producer, cleanup_agent, opener, order_agent, clean.stamp.event,
                             temp, custody, 17, 30, tuple(lanes))
    enrollment = model.CaptureEnrollment(custodian, *(capture.stamp.event for capture in captures))
    order = pair.OrderedObservation(*common, order_agent,
                                    tuple(c.stamp for c in captures) + (clean.stamp,) + tuple(r.stamp for r in opens))
    return dict(oracle=oracle, enrollment=enrollment, captures=tuple(captures), cleanup=clean,
                opens=tuple(opens), order=order, now=23, manifest=manifest, comparisons=tuple(comparisons))


def pair_record(pair_id, attempt, window, custodian, custody, key, stamp, members):
    by_role = {member.role: member for member in members}
    return model.Capture(pair_id, attempt, window, custodian, custody, key, stamp,
                         by_role[pair.Asset.FRONTIER], by_role[pair.Asset.POINTER])


class PointerTests(unittest.TestCase):
    def setUp(self):
        self.args = fixture()
        self.healthy, self.lag = self.args["captures"]

    def expect_hold(self, **changes):
        self.assertIs(model.evaluate(**(self.args | changes)), model.PointerGate.HOLD_BOTH)

    def test_exact_two_lane_diagnostic(self):
        self.assertIs(model.evaluate(**self.args), model.PointerGate.MATCHED_MODELED_PAIR_ONLY)

    def test_matching_healthy_logical_result_cannot_replace_protected_pointer(self):
        ctx, read = self.args["comparisons"][0]
        self.assertIs(logical.compare(ctx, self.args["manifest"], read), logical.Comparison.MATCHED_MODELED_HEALTHY)
        for candidate in (None, replace(self.healthy, pointer=None),
                          replace(self.healthy, pointer=self.lag.pointer)):
            with self.subTest(candidate=candidate):
                self.expect_hold(captures=(candidate, self.lag))

    def test_matching_resealed_c4_bytes_are_not_c3_in_either_lane(self):
        for phases in ((4, 3), (3, 4), (4, 4)):
            with self.subTest(phases=phases):
                rebaked = fixture(phases)
                self.assertIs(model.evaluate(**rebaked), model.PointerGate.HOLD_BOTH)

    def test_missing_or_unbound_lag_pointer_despite_exact_logical_match(self):
        ctx, read = self.args["comparisons"][1]
        for digest_value in (None, token("independently wrong lag pointer")):
            altered = (replace(ctx, retained_pointer_sha256=digest_value),
                       replace(read, retained_pointer_sha256=digest_value))
            self.expect_hold(comparisons=(self.args["comparisons"][0], altered))
        self.expect_hold(captures=(self.healthy, replace(self.lag, pointer=None)))

    def test_cross_lane_and_wrong_capture_identity(self):
        self.expect_hold(captures=(self.lag, self.healthy))
        for k in ("pair", "attempt", "window", "custody", "custodian"):
            with self.subTest(field=k):
                self.expect_hold(captures=(replace(self.healthy, **{k: token("wrong")}), self.lag))
        self.expect_hold(captures=(replace(self.healthy, frontier=self.lag.frontier), self.lag))

    def test_no_ack_or_untrusted_capture_actor(self):
        opens = self.args["opens"]
        for kind in (pair.ReadKind.ACK, pair.ReadKind.DIGEST_ONLY, pair.ReadKind.RETAINED_HANDLE):
            self.expect_hold(opens=(replace(opens[0], read_kind=kind), opens[1]))
        for role in ("producer", "opener", "cleanup_observer", "order_observer"):
            actor = getattr(self.args["oracle"], role)
            self.expect_hold(enrollment=replace(self.args["enrollment"], custodian=actor),
                             captures=tuple(replace(c, custodian=actor) for c in (self.healthy, self.lag)))

    def test_observed_order_not_timestamp_inference(self):
        order = self.args["order"]
        first, second, clean, healthy_open, lag_open = order.stamps
        for stamps in ((first, clean, second, healthy_open, lag_open),
                       (first, replace(second, tick=clean.tick + 1), clean, healthy_open, lag_open),
                       (first, second, clean, lag_open, healthy_open),
                       (first, second, clean, healthy_open), (first, first, clean, healthy_open, lag_open)):
            self.expect_hold(order=replace(order, stamps=stamps))
        self.expect_hold(now=self.args["oracle"].window_end)

    def test_case_tuple_is_not_arrival_order(self):
        capture1, capture2, clean, _, _ = self.args["order"].stamps
        a, b = self.args["opens"]
        captures = (replace(self.healthy, stamp=replace(capture1, ordinal=6, tick=19)),
                    replace(self.lag, stamp=replace(capture2, ordinal=5, tick=18)))
        opens = (replace(a, stamp=replace(a.stamp, ordinal=9, tick=22)),
                 replace(b, stamp=replace(b.stamp, ordinal=8, tick=21)))
        order = replace(self.args["order"], stamps=(captures[1].stamp, captures[0].stamp, clean,
                                                    opens[1].stamp, opens[0].stamp))
        self.assertIs(model.evaluate(**(self.args | dict(captures=captures, opens=opens, order=order))),
                      model.PointerGate.MATCHED_MODELED_PAIR_ONLY)


if __name__ == "__main__":
    unittest.main()
