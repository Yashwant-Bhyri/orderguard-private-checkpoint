import unittest
from dataclasses import replace

from .logical_fixture_oracle import SCOPES, TICK, fixture_pins
from .prep_effects_model import (
    ArchiveFact, ArchiveKind, Effect, Enrollment, Execution, ExecutionFact,
    ExecutionKind, Observation, Pair, Retention, SEQ7_HEAD, classify,
)


class EffectsTest(unittest.TestCase):
    def setUp(self):
        self.e = Enrollment("1" * 64, "2" * 64, "3" * 64, "4" * 64)
        self.scope = SCOPES["lag"]
        c3, self.c4 = fixture_pins("lag")[2:]
        self.reopened = ArchiveFact(self.e.attempt, self.e.witness, self.scope,
                                    ArchiveKind.EXISTING_INDEX_REOPEN,
                                    self.c4.receipt_sha256, self.c4.packet)
        self.observed = Observation(
            self.e.attempt, self.e.witness, self.scope, TICK, 8,
            self.c4.head_sha256, 6, c3.head_sha256, self.e.pointer_sha256,
            None, self.reopened)

    def facts(self, kind):
        return ExecutionFact(self.e.attempt, self.e.witness, kind)

    def test_no_ack_can_coexist_with_exact_retained_reopen(self):
        out = classify(self.e, self.facts(ExecutionKind.STARTED_NO_ACK), self.observed)
        self.assertIs(out.execution, Execution.ACK_UNKNOWN)
        self.assertIs(out.effects, Effect.COMPLETE_AT_READBACK)
        self.assertIs(out.retention, Retention.RETAINED_AT_READBACK)
        self.assertIs(out.pair, Pair.RETENTION_EVIDENCE_ONLY)
        self.assertIn("not_pair_ready", out.pair.value)

    def test_independent_no_start_is_not_inferred_from_absence(self):
        unknown = classify(self.e)
        self.assertIs(unknown.execution, Execution.UNKNOWN)
        self.assertIs(unknown.effects, Effect.UNVERIFIED)
        out = classify(self.e, self.facts(ExecutionKind.NO_START), self.observed)
        self.assertIs(out.effects, Effect.NO_START)
        self.assertIs(out.retention, Retention.RETAINED_AT_READBACK)
        self.assertIs(out.pair, Pair.HOLD)

    def test_same_null_lag_with_partial_prefix_or_absent_archive(self):
        p7 = replace(self.observed, writer_seq=7, writer_head=SEQ7_HEAD, archive=None)
        out = classify(self.e, observation=p7)
        self.assertIs(out.effects, Effect.PARTIAL)
        self.assertIs(out.retention, Retention.UNVERIFIED)
        absent = replace(self.reopened, kind=ArchiveKind.ABSENT_INDEX,
                         inner_sha256=None, packet=None)
        for observed in (replace(p7, archive=absent), replace(self.observed, archive=absent)):
            with self.subTest(seq=observed.writer_seq):
                out = classify(self.e, observation=observed)
                self.assertIs(out.effects, Effect.PARTIAL)
                self.assertIs(out.retention, Retention.ABSENT_AT_READBACK)
                self.assertIs(out.pair, Pair.HOLD)

    def test_ack_or_reconstruction_does_not_supply_archive(self):
        reconstruction = replace(self.reopened, kind=ArchiveKind.RECONSTRUCTED)
        for arch in (None, reconstruction):
            out = classify(self.e, self.facts(ExecutionKind.ACKNOWLEDGED),
                           replace(self.observed, archive=arch))
            self.assertIs(out.execution, Execution.ACKNOWLEDGED)
            self.assertIs(out.effects, Effect.UNVERIFIED)
            self.assertIs(out.retention, Retention.UNVERIFIED)
            self.assertIs(out.pair, Pair.HOLD)

    def test_scope_pointer_receipt_and_cut_are_not_interchangeable(self):
        earlier = fixture_pins("lag")[2]
        other = SCOPES["complete"]
        controls = (
            replace(self.observed, scope=other),
            replace(self.observed, writer_seq=7, writer_head=SEQ7_HEAD),
            replace(self.observed, publication_seq=8, publication_head=self.c4.head_sha256),
            replace(self.observed, pointer_sha256="5" * 64),
            replace(self.observed, status="RESOLVED"),
            replace(self.observed, current_packet=self.c4.packet),
            replace(self.observed, archive=replace(self.reopened, scope=other)),
            replace(self.observed, archive=replace(self.reopened, witness=self.e.producer)),
            replace(self.observed, archive=replace(self.reopened, packet=earlier.packet)),
            replace(self.observed, archive=replace(self.reopened, inner_sha256=earlier.receipt_sha256)),
        )
        for i, obs in enumerate(controls):
            with self.subTest(i=i):
                out = classify(self.e, observation=obs)
                self.assertIs(out.retention, Retention.UNVERIFIED)
                self.assertIs(out.pair, Pair.HOLD)
