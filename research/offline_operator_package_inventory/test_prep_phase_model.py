from dataclasses import replace
from hashlib import sha256
import unittest

from .prep_operation_model import Cut, Expected, Observed, Status, Step
from .prep_phase_model import (
    Diagnostic, Disposition, PhaseFacts, PhaseObservation, WriterRow, verify_phases,
)


def sha(text):
    return sha256(text.encode()).hexdigest()


def fixture():
    ops, observed_ops, phases, observations = [], [], [], []
    for lane in ("healthy", "lag"):
        scope = sha(lane + " greenhouse")
        heads = [sha(f"{lane} writer row {seq}") for seq in range(1, 9)]
        prefix = tuple(WriterRow(seq, head, heads[seq - 2] if seq > 1 else None)
                       for seq, head in enumerate(heads, 1))
        pointer = None
        for seq, role, mode in ((2, "prepare", "none"), (2, "publish", "initial"),
                                (4, "publish", "previous"), (6, "publish", "previous")):
            n = len(ops) + 1
            step = Step(lane, scope, n, role, mode, sha(f"{scope} {role} {seq} argv"))
            before = Cut(seq, heads[seq - 1], pointer)
            pointer = None if role == "prepare" else sha(f"{scope} pointer {seq}")
            after = Cut(seq, heads[seq - 1], pointer)
            output = sha(f"{scope} observed bytes {role} {seq}")
            ops.append(Expected(step, before, after, output))
            observed_ops.append(Observed(step, before, after, output,
                                         n * 10, n * 10 + 1, n * 10 + 2, 0, "exited"))
            if seq in (4, 6):
                receipt = sha(f"{scope} literal receipt {seq}")
                facts = PhaseFacts(lane, scope, f"c{seq//2}", prefix[:seq], pointer, "RESOLVED",
                                   sha(f"{scope} packet {seq}"), receipt, sha(f"{scope} c1 archive"))
                if lane == "lag" and seq == 6:
                    facts = replace(facts, archived_c3=sha("exact historical bytes"), pending_c3_notice=sha("pending notice"),
                                    pending_c3_job=sha("pending job"), sibling_c2_completion=sha("sibling c2"))
                phases.append(facts)
                observations.append(PhaseObservation(facts, n * 10 + 4))
        if lane == "lag":
            facts = replace(phases[-1], phase="c4", prefix=prefix, status="PUBLICATION_LAG",
                            current_packet=None, current_receipt=None)
            phases.append(facts)
            observations.append(PhaseObservation(facts, 88))
    return tuple(ops), tuple(observed_ops), tuple(phases), tuple(observations)


class PhaseTests(unittest.TestCase):
    def setUp(self):
        self.ops, self.observed_ops, self.phases, self.observations = fixture()

    def disposition(self, expected, count, **overrides):
        fields = {"expected_ops": self.ops, "observed_ops": self.observed_ops,
                  "expected_phases": self.phases, "observed_phases": self.observations}
        fields.update(overrides)
        got = verify_phases(**fields)
        self.assertIs(type(got), Diagnostic)
        self.assertEqual((got.disposition, got.last_confirmed_phase), (expected, count))
        self.assertFalse(hasattr(got, "operation_pair"))
        return got

    def observe(self, i, **overrides):
        seen = self.observations[i]
        return self.observations[:i] + (replace(seen, facts=replace(seen.facts, **overrides)),) + self.observations[i+1:]

    def test_exact_all_phases_compatible_with_operation_receipts(self):
        got = self.disposition(Disposition.MATCH, 5)
        self.assertEqual(got.operation_status, Status.COMPLETE)

    def test_prior_operation_result_is_mandatory_even_with_all_phase_proof(self):
        got = self.disposition(Disposition.OPERATION_STOP, 0, observed_ops=self.observed_ops[:-1])
        self.assertEqual(got.operation_status, Status.UNKNOWN)
        self.disposition(Disposition.OPERATION_STOP, 0, observed_ops=self.observed_ops + self.observed_ops[:1])

    def test_readbacks_must_finish_in_order_before_next_effect(self):
        for i, tick in ((0, 31), (0, 40), (1, 50), (2, 80), (4, 83)):
            with self.subTest(index=i, tick=tick):
                changed = self.observations[:i] + (replace(self.observations[i], tick=tick),) + self.observations[i+1:]
                self.disposition(Disposition.OBSERVATION_STOP, i, observed_phases=changed)

    def test_full_prefix_wrong_head_even_at_same_sequence_refuses(self):
        final = self.phases[-1].prefix
        for position in (0, 4, 5, 7):
            bad = final[:position] + (replace(final[position], head=sha(f"other {position}")),) + final[position+1:]
            self.disposition(Disposition.OBSERVATION_STOP, 4, observed_phases=self.observe(4, prefix=bad))
        self.disposition(Disposition.OBSERVATION_STOP, 4,
                         observed_phases=self.observe(4, prefix=final[:2] + final[3:]))

    def test_reenrolled_unrelated_c3_even_with_contiguous_heads_refuses_oracle(self):
        final = self.phases[-1]
        prefix = final.prefix
        alternative = sha("other c3 writer head")
        modified = prefix[:5] + (replace(prefix[5], head=alternative),
                                 replace(prefix[6], previous=alternative), prefix[7])
        self.disposition(Disposition.ORACLE_STOP, 0,
                         expected_phases=self.phases[:-1] + (replace(final, prefix=modified),),
                         observed_phases=self.observe(4, prefix=modified))

    def test_missing_extra_reordered_and_wrong_scope_are_not_partial_success(self):
        for n in range(5):
            self.disposition(Disposition.OBSERVATION_STOP, n,
                             observed_phases=self.observations[:n] + self.observations[n+1:])
        self.disposition(Disposition.OBSERVATION_STOP, 5,
                         observed_phases=self.observations + self.observations[:1])
        self.disposition(Disposition.OBSERVATION_STOP, 0,
                         observed_phases=(self.observations[1], self.observations[0]) + self.observations[2:])
        self.disposition(Disposition.OBSERVATION_STOP, 0,
                         observed_phases=self.observe(0, scope=self.phases[-1].scope))

    def test_lag_current_null_and_exact_historical_pending_identity(self):
        for name in ("current_packet", "current_receipt", "pointer", "archived_c3",
                     "pending_c3_notice", "pending_c3_job", "sibling_c2_completion"):
            with self.subTest(name=name):
                new = self.phases[-2].current_packet if name == "current_packet" else sha("other " + name)
                self.disposition(Disposition.OBSERVATION_STOP, 4,
                                 observed_phases=self.observe(4, **{name: new}))
        self.disposition(Disposition.OBSERVATION_STOP, 4,
                         observed_phases=self.observe(4, status="UNAVAILABLE"))

    def test_healthy_requires_resolved_packet_and_exact_history(self):
        self.disposition(Disposition.OBSERVATION_STOP, 0,
                         observed_phases=self.observe(0, current_packet=None))
        self.disposition(Disposition.OBSERVATION_STOP, 1,
                         observed_phases=self.observe(1, archived_c1=self.phases[2].archived_c1))
