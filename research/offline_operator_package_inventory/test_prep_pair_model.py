from dataclasses import replace
from hashlib import sha256
import unittest

from .prep_pair_model import (
    Asset, AssetPin, CleanupObservation, CurrentDecisionContext, FreshOpen, Gate,
    LaneKey, LaneOracle, OpenedAsset, OrderedObservation, PairOracle, ReadKind, RunDecision,
    Stamp, evaluate,
)


def pin(label):
    return sha256(label.encode()).hexdigest()


def fixture():
    common = (pin("pair"), pin("attempt"), pin("fresh evaluation window"))
    producer, cleaner, opener, ordering = (pin(s) for s in ("writer", "cleaner", "reviewer", "order"))
    temp, custody = pin("prep temp not run scratch"), pin("separate protected scope")
    cleanup = CleanupObservation(*common, cleaner, temp, True, Stamp(pin("clean event"), 12, 5))
    lanes, opens = [], []
    for offset, name in enumerate(("healthy", "lag"), start=1):
        key = LaneKey(name, *(pin(f"{name} {s}") for s in ("scope", "case", "run", "retained root")))
        members = tuple(OpenedAsset(role, pin(f"{name} object {role.value}"),
                                   f"{name} actual {role.value} ✓".encode()) for role in Asset)
        assets = tuple(AssetPin(m.role, m.object_id, len(m.raw), sha256(m.raw).hexdigest()) for m in members)
        stamp = Stamp(pin(f"{name} reopen event"), 12 + offset, 5 + offset)
        lanes.append(LaneOracle(key, stamp.event, assets))
        opens.append(FreshOpen(*common, opener, custody, key, ReadKind.FRESH_OPEN, stamp, members))
    oracle = PairOracle(*common, producer, cleaner, opener, ordering, cleanup.stamp.event, temp, custody, 4, 20, tuple(lanes))
    order = OrderedObservation(*common, ordering, (cleanup.stamp, *(r.stamp for r in opens)))
    decision = RunDecision(*common, lanes[0].key, lanes[0].assets[0].digest,
                           pin("decision"), pin("current run decision owner"), pin("generation"), 7, 15)
    now = CurrentDecisionContext(decision.owner, decision.generation, 9, "healthy")
    return dict(oracle=oracle, cleanup=cleanup, opens=tuple(opens), order=order,
                expected_decision=decision, supplied_decision=decision, current=now)


class PairTests(unittest.TestCase):
    def setUp(self):
        self.inputs = fixture()
        self.healthy, self.lag = self.inputs["opens"]

    def gate(self, **overrides):
        return evaluate(**(self.inputs | overrides))

    def test_exact_two_fresh_reopens_and_current_single_case_decision(self):
        self.assertIs(self.gate(), Gate.NEXT_EXISTING_GATE)
        decision = replace(self.inputs["supplied_decision"], key=self.lag.key,
                           plan_digest=self.inputs["oracle"].lanes[1].assets[0].digest)
        now = replace(self.inputs["current"], requested_lane="lag")
        self.assertIs(self.gate(expected_decision=decision, supplied_decision=decision, current=now),
                      Gate.NEXT_EXISTING_GATE)

    def test_missing_swapped_mixed_pair_attempt_foreign_extra_lanes(self):
        for opens in ((self.healthy,), (self.lag, self.healthy), (self.healthy, self.healthy, self.lag),
                      (self.healthy, replace(self.lag, pair=pin("different pair"))),
                      (self.healthy, replace(self.lag, attempt=pin("different attempt"))),
                      (self.healthy, replace(self.lag, key=replace(self.lag.key, lane="foreign")))):
            self.assertIs(self.gate(opens=opens), Gate.HOLD_PREP)

    def test_no_ack_precleanup_handle_or_digest_substitute(self):
        for method in (ReadKind.ACK, ReadKind.DIGEST_ONLY, ReadKind.RETAINED_HANDLE):
            self.assertIs(self.gate(opens=(self.healthy, replace(self.lag, read_kind=method))),
                          Gate.HOLD_PREP)
        digest_only = replace(self.lag.members[0], raw=sha256(self.lag.members[0].raw).digest())
        self.assertIs(self.gate(opens=(self.healthy, replace(self.lag, members=(
            digest_only, *self.lag.members[1:])))), Gate.HOLD_PREP)
        self.assertIs(self.gate(opens=(self.healthy, replace(self.lag, opener=self.inputs["oracle"].producer))),
                      Gate.HOLD_PREP)

    def test_every_raw_member_required_exactly_and_no_expected_wire(self):
        members = self.lag.members
        for n, given in enumerate(members):
            with self.subTest(asset=given.role):
                changed = replace(given, raw=bytes([given.raw[0] ^ 1]) + given.raw[1:])
                for offered in (members[:n] + members[n+1:], members[:n] + (changed,) + members[n+1:]):
                    self.assertIs(self.gate(opens=(self.healthy, replace(self.lag, members=offered))),
                                  Gate.HOLD_PREP)
        wire = replace(members[7], role="expected-wire-digest")
        self.assertIs(self.gate(opens=(self.healthy, replace(self.lag, members=(
            *members[:7], wire, *members[8:])))), Gate.HOLD_PREP)

    def test_clean_before_open_causal_not_just_timestamp(self):
        cleanup, order = self.inputs["cleanup"], self.inputs["order"]
        healthy = replace(self.healthy, stamp=replace(self.healthy.stamp, ordinal=11, tick=5))
        early = replace(order, stamps=(healthy.stamp, cleanup.stamp, self.lag.stamp))
        self.assertIs(self.gate(opens=(healthy, self.lag), order=early), Gate.HOLD_PREP)
        self.assertIs(self.gate(cleanup=replace(cleanup, prep_temp_clean=False)), Gate.HOLD_PREP)
        same_tick = replace(self.healthy, stamp=replace(self.healthy.stamp, tick=cleanup.stamp.tick))
        witnessed = replace(order, stamps=(cleanup.stamp, same_tick.stamp, self.lag.stamp))
        self.assertIs(self.gate(opens=(same_tick, self.lag), order=witnessed), Gate.NEXT_EXISTING_GATE)
        self.assertIs(self.gate(opens=(same_tick, self.lag)), Gate.HOLD_PREP)

    def test_stale_and_late_windows_and_unconfirmed_custody(self):
        current = self.inputs["current"]
        for tick in (3, 6, 20):
            self.assertIs(self.gate(current=replace(current, tick=tick)), Gate.HOLD_PREP)
        self.assertIs(self.gate(opens=(self.healthy, replace(self.lag, window=pin("older window")))),
                      Gate.HOLD_PREP)
        self.assertIs(self.gate(opens=(self.healthy, replace(self.lag, custody=pin("unknown destination")))),
                      Gate.HOLD_PREP)

    def test_matching_pair_never_infers_current_run_decision(self):
        current = self.inputs["current"]
        self.assertIs(self.gate(supplied_decision=None), Gate.HOLD_RUN_DECISION)
        for changed in (replace(current, owner=pin("old owner")), replace(current, generation=pin("old")),
                        replace(current, tick=15), replace(current, requested_lane="lag")):
            self.assertIs(self.gate(current=changed), Gate.HOLD_RUN_DECISION)
        decision = replace(self.inputs["supplied_decision"],
                           plan_digest=self.inputs["oracle"].lanes[1].assets[0].digest)
        self.assertIs(self.gate(expected_decision=decision, supplied_decision=decision), Gate.HOLD_RUN_DECISION)

    def test_unrelated_role_and_retained_root_cannot_enter_trusted_edition(self):
        oracle = self.inputs["oracle"]
        self.assertIs(self.gate(oracle=replace(oracle, opener=oracle.cleanup_observer)), Gate.HOLD_PREP)
        lag_lane = replace(oracle.lanes[1], key=replace(oracle.lanes[1].key, retained_root=oracle.temp_root))
        self.assertIs(self.gate(oracle=replace(oracle, lanes=(oracle.lanes[0], lag_lane))), Gate.HOLD_PREP)
