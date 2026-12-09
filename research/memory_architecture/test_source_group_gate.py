"""Independent synthetic fixtures for the four-source group gate."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import replace

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
from cryptography.hazmat.primitives import serialization

from source_group_gate import (
    GENESIS,
    ROLE_ORDER,
    GroupGateConfig,
    GroupHoldError,
    GroupMember,
    GroupSignedMessage,
    GroupSourceBinding,
    SyntheticSourceGroupGate,
)


NOW = 1_800_000_000
MEMBER_DOMAIN = b"OrderGuard/SyntheticGroupMember/v1\0"
MEMBER_PROTOCOL = "og-memory-synthetic-group-member-v1"
CHECKPOINT_PROTOCOL = "og-memory-synthetic-group-checkpoint-v1"
ANCHOR_DOMAIN = b"OrderGuard/SyntheticGroupAnchor/v1\0"


def fixture_json(value):
    """Test-owned codec so signatures are assembled independently of gate helpers."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def fixture_sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def fixture_head(role, account_id, source_id, principal, epoch, seq, prev_head, artifact):
    return fixture_sha(fixture_json({
        "protocol": CHECKPOINT_PROTOCOL,
        "role": role,
        "account_id": account_id,
        "source_id": source_id,
        "principal_id": principal,
        "epoch": epoch,
        "seq": seq,
        "prev_head": prev_head,
        "artifact_sha256": fixture_sha(artifact),
    }))


def fixture_sign(key, payload, *, domain=MEMBER_DOMAIN):
    raw = fixture_json(payload)
    return GroupSignedMessage(raw, key.sign(domain + raw))


class Rig:
    def __init__(self, path=":memory:"):
        self.path = path
        self.now = [NOW]
        self.keys = {
            role: Ed25519PrivateKey.from_private_bytes(bytes((i * 17 + j) % 256 for j in range(32)))
            for i, role in enumerate(ROLE_ORDER, start=1)
        }
        self.anchor_keys = {
            role: Ed25519PrivateKey.from_private_bytes(bytes(((i + 4) * 17 + j) % 256 for j in range(32)))
            for i, role in enumerate(ROLE_ORDER, start=1)
        }
        self.other_anchor_key = Ed25519PrivateKey.from_private_bytes(bytes((213 + j) % 256 for j in range(32)))
        self.bindings = tuple(
            GroupSourceBinding(role, f"synthetic-{role}-source", self.keys[role].public_key(),
                               f"{role}-epoch", f"synthetic-{role}-anchor",
                               self.anchor_keys[role].public_key(),
                               max_observation_age_s=20 if role == "duties" else 200,
                               max_anchor_observation_age_s=20)
            for role in ROLE_ORDER
        )
        self.config = GroupGateConfig("paper-account-synthetic-A", self.bindings,
                                      max_attempt_lifetime_s=60, max_clock_skew_s=3)
        self.gate = SyntheticSourceGroupGate(self.config, path, lambda: self.now[0])

    def attempt(self, n=1, *, request_id=None, action=None):
        return self.gate.issue_attempt(
            request_id or f"request-{n}",
            fixture_sha((action or f"paper-action-{n}").encode()),
            f"attempt-{n}", nonce=f"{n:064x}")

    def artifacts(self, revocation="active"):
        return {
            "policy": b'{"scope":"paper-only"}',
            "revocation": fixture_json({"status": revocation}),
            "duties": b'{"open_duties":["duty-1"]}',
            "receiver": b'{"pending_orders":["order-1"]}',
        }

    def build(self, attempt, *, artifacts=None, seqs=None, prev_heads=None,
              observed_times=None, attested_times=None, changes=None,
              anchor_observed_times=None, anchor_attested_times=None,
              anchor_changes=None, anchor_signers=None):
        artifacts = dict(artifacts or self.artifacts())
        seqs = dict(seqs or {})
        prev_heads = dict(prev_heads or {})
        observed_times = dict(observed_times or {})
        attested_times = dict(attested_times or {})
        changes = dict(changes or {})
        anchor_observed_times = dict(anchor_observed_times or {})
        anchor_attested_times = dict(anchor_attested_times or {})
        anchor_changes = dict(anchor_changes or {})
        anchor_signers = dict(anchor_signers or {})
        members = {}
        checkpoints = {}
        attempt_body = attempt.as_dict()
        for ordinal, binding in enumerate(self.bindings, start=1):
            role = binding.role
            artifact = artifacts[role]
            seq = seqs.get(role, 1)
            prev = prev_heads.get(role, GENESIS)
            cp = {
                "epoch": binding.epoch,
                "seq": seq,
                "prev_head": prev,
                "head_hash": fixture_head(role, self.config.account_id, binding.source_id,
                                           self.principal(role), binding.epoch, seq, prev, artifact),
            }
            observed_at = observed_times.get(role, attempt.issued_at + ordinal - 1)
            attested_at = attested_times.get(role, observed_at)
            payload = {
                "protocol": MEMBER_PROTOCOL,
                "role": role,
                "account_id": self.config.account_id,
                "source_id": binding.source_id,
                "principal_id": self.principal(role),
                "request_binding": attempt_body,
                "checkpoint": cp,
                "coverage": "complete",
                "artifact_sha256": fixture_sha(artifact),
                "source_observation": {
                    "read_ordinal": ordinal,
                    "observed_at": observed_at,
                    "attested_at": attested_at,
                    "asserts_latest": True,
                },
            }
            payload.update(changes.get(role, {}))
            source_message = fixture_sign(self.keys[role], payload)
            anchor_observed_at = anchor_observed_times.get(role, observed_at + 1)
            anchor_attested_at = anchor_attested_times.get(role, anchor_observed_at)
            anchor_payload = {
                "protocol": "og-memory-synthetic-group-anchor-v1",
                "role": role,
                "account_id": self.config.account_id,
                "source_id": binding.source_id,
                "source_principal_id": self.principal(role),
                "anchor_id": binding.anchor_id,
                "anchor_principal_id": self.principal(role, anchor=True),
                "request_binding": attempt_body,
                "checkpoint": cp,
                "artifact_sha256": fixture_sha(artifact),
                "anchor_observation": {
                    "observed_at": anchor_observed_at,
                    "attested_at": anchor_attested_at,
                    "asserts_latest": True,
                },
            }
            anchor_payload.update(anchor_changes.get(role, {}))
            anchor_message = fixture_sign(anchor_signers.get(role, self.anchor_keys[role]), anchor_payload,
                                          domain=ANCHOR_DOMAIN)
            members[role] = GroupMember(artifact, source_message, anchor_message)
            checkpoints[role] = cp
        return members, checkpoints

    def principal(self, role, *, anchor=False):
        key = self.anchor_keys[role] if anchor else self.keys[role]
        raw = key.public_key().public_bytes(
            serialization.Encoding.Raw, serialization.PublicFormat.Raw)
        return "ed25519:" + fixture_sha(raw)

    def accept_after_ordered_reads(self, attempt, members):
        self.now[0] = max(self.now[0], attempt.issued_at + 4)
        return self.gate.accept(attempt, members)

    def reject_without_write(self, attempt, members, code):
        self.now[0] = max(self.now[0], attempt.issued_at + 4)
        before = self.gate.counts()
        with pytest.raises(GroupHoldError) as err:
            self.gate.accept(attempt, members)
        assert err.value.code == code
        assert self.gate.counts() == before


def test_four_complete_sources_join_as_group_only_without_semantic_success():
    rig = Rig()
    attempt = rig.attempt()
    members, _ = rig.build(attempt)
    decision = rig.accept_after_ordered_reads(attempt, members)
    assert decision.status == "GROUP_ONLY"
    assert decision.observation_receipt_id
    assert decision.success_receipt_id is None
    assert decision.briefing is None
    assert [item["role"] for item in decision.checkpoint_vector] == list(ROLE_ORDER)
    assert len({item["head_hash"] for item in decision.checkpoint_vector}) == 4
    assert [item[1] for item in decision.observation_times] == [NOW, NOW + 1, NOW + 2, NOW + 3]
    assert [item[3] for item in decision.observation_times] == [NOW + 1, NOW + 2, NOW + 3, NOW + 4]
    # The observations are ordered and distinct; this baseline does not make a semantic READY claim.
    assert rig.gate.counts() == {"group_receipts": 1, "success_receipts": 0,
                                 "history": 1, "source_heads": 4}
    assert rig.gate.verify_store()


def test_missing_role_holds_without_group_or_success_receipt():
    rig = Rig()
    attempt = rig.attempt()
    members, _ = rig.build(attempt)
    members.pop("duties")
    rig.reject_without_write(attempt, members, "role_set_mismatch")


def test_missing_or_wrong_per_source_anchor_holds_without_writes():
    rig = Rig()
    attempt = rig.attempt()
    members, _ = rig.build(attempt)
    original = members["duties"]
    members["duties"] = GroupMember(original.artifact, original.message, None)
    rig.reject_without_write(attempt, members, "anchor_missing")

    wrong_signer, _ = rig.build(attempt, anchor_signers={"receiver": rig.other_anchor_key})
    rig.reject_without_write(attempt, wrong_signer, "anchor_signature_invalid")


def test_anchor_must_pin_independent_key_and_exact_scope_and_head():
    rig = Rig()
    source_binding = rig.bindings[0]
    with pytest.raises(ValueError, match="different principals"):
        replace(source_binding, anchor_public_key=source_binding.public_key)

    attempt = rig.attempt()
    wrong_scope, _ = rig.build(attempt, anchor_changes={"policy": {"account_id": "paper-account-B"}})
    rig.reject_without_write(attempt, wrong_scope, "anchor_scope_mismatch")

    other_head = {"epoch": "policy-epoch", "seq": 1, "prev_head": GENESIS,
                  "head_hash": fixture_sha(b"head from another state")}
    mismatched, _ = rig.build(attempt, anchor_changes={"duties": {"checkpoint": other_head}})
    rig.reject_without_write(attempt, mismatched, "anchor_head_mismatch")


def test_stale_anchor_observation_with_fresh_wrapper_holds_without_writes():
    rig = Rig()
    attempt = rig.attempt()
    members, _ = rig.build(attempt,
                          anchor_observed_times={"revocation": NOW - 100},
                          anchor_attested_times={"revocation": NOW + 1})
    rig.now[0] = NOW + 4
    rig.reject_without_write(attempt, members, "anchor_stale")


def test_mixed_attempt_and_cross_account_member_hold_without_writes():
    rig = Rig()
    first = rig.attempt(1)
    second = rig.attempt(2)
    first_members, _ = rig.build(first)
    second_members, _ = rig.build(second)
    mixed = dict(first_members)
    mixed["duties"] = second_members["duties"]
    rig.reject_without_write(first, mixed, "attempt_mismatch")

    wrong_scope, _ = rig.build(first, changes={"receiver": {"account_id": "paper-account-B"}})
    rig.reject_without_write(first, wrong_scope, "scope_mismatch")


def test_wrong_action_binding_holds_without_writes():
    rig = Rig()
    attempt = rig.attempt()
    wrong_binding = {**attempt.as_dict(), "action_identity_sha256": fixture_sha(b"different action")}
    members, _ = rig.build(attempt, changes={"policy": {"request_binding": wrong_binding}})
    rig.reject_without_write(attempt, members, "attempt_mismatch")


def test_stale_configured_member_holds_without_writes():
    rig = Rig()
    attempt = rig.attempt()
    observed = {role: NOW - 100 + index for index, role in enumerate(ROLE_ORDER)}
    attested = {role: NOW + 1 for role in ROLE_ORDER}
    anchor_observed = {role: NOW + 1 for role in ROLE_ORDER}
    anchor_attested = {role: NOW + 1 for role in ROLE_ORDER}
    members, _ = rig.build(attempt, observed_times=observed, attested_times=attested,
                          anchor_observed_times=anchor_observed,
                          anchor_attested_times=anchor_attested)
    rig.now[0] = NOW + 4
    rig.reject_without_write(attempt, members, "source_stale")


def test_late_member_holds_even_when_the_other_three_are_fresh():
    rig = Rig()
    attempt = rig.attempt()
    attested = {"receiver": attempt.expires_at}
    members, _ = rig.build(attempt, attested_times=attested)
    rig.now[0] = attempt.issued_at + 4
    rig.reject_without_write(attempt, members, "member_late")


def test_nonordered_observations_hold_without_writes():
    rig = Rig()
    attempt = rig.attempt()
    observed = {"policy": NOW, "revocation": NOW + 2, "duties": NOW + 1, "receiver": NOW + 3}
    members, _ = rig.build(attempt, observed_times=observed)
    rig.now[0] = NOW + 4
    rig.reject_without_write(attempt, members, "read_order_invalid")


def test_unknown_revocation_state_holds_and_revoked_state_denies_without_success(tmp_path):
    db_path = tmp_path / "denied-group.sqlite3"
    rig = Rig(db_path)
    attempt = rig.attempt(1)
    artifacts = rig.artifacts()
    artifacts["revocation"] = fixture_json({"status": "unknown"})
    members, _ = rig.build(attempt, artifacts=artifacts)
    rig.reject_without_write(attempt, members, "revocation_unknown")

    denied_attempt = rig.attempt(2)
    members, _ = rig.build(denied_attempt, artifacts=rig.artifacts(revocation="revoked"))
    decision = rig.accept_after_ordered_reads(denied_attempt, members)
    assert decision.status == "DENY"
    assert decision.briefing is None
    assert decision.success_receipt_id is None
    assert decision.observation_receipt_id
    assert rig.gate.counts() == {"group_receipts": 1, "success_receipts": 0,
                                 "history": 1, "source_heads": 4}
    assert rig.gate.verify_store()
    rig.gate.close()
    rig.gate = SyntheticSourceGroupGate(rig.config, db_path, lambda: rig.now[0])
    assert rig.gate.verify_store()
    assert rig.gate.counts() == {"group_receipts": 1, "success_receipts": 0,
                                 "history": 1, "source_heads": 4}


def test_rollback_in_one_member_rejects_entire_group_without_partial_write(tmp_path):
    db_path = tmp_path / "rollback-group.sqlite3"
    rig = Rig(db_path)
    first = rig.attempt(1)
    artifacts_v1 = rig.artifacts()
    first_members, first_cps = rig.build(first, artifacts=artifacts_v1)
    rig.accept_after_ordered_reads(first, first_members)
    counts_before_rollback_sequence = rig.gate.counts()

    second = rig.attempt(2)
    artifacts_v2 = rig.artifacts()
    artifacts_v2["policy"] = b'{"scope":"paper-only-v2"}'
    second_members, second_cps = rig.build(
        second, artifacts=artifacts_v2, seqs={"policy": 2},
        prev_heads={"policy": first_cps["policy"]["head_hash"]})
    rig.accept_after_ordered_reads(second, second_members)
    counts_after_head_advance = rig.gate.counts()
    assert counts_after_head_advance["group_receipts"] == counts_before_rollback_sequence["group_receipts"] + 1
    rig.gate.close()
    rig.gate = SyntheticSourceGroupGate(rig.config, db_path, lambda: rig.now[0])
    assert rig.gate.verify_store()

    rollback = rig.attempt(3)
    old_members, _ = rig.build(rollback, artifacts=artifacts_v1)
    before = rig.gate.counts()
    with pytest.raises(GroupHoldError) as err:
        rig.accept_after_ordered_reads(rollback, old_members)
    assert err.value.code == "checkpoint_rollback"
    assert rig.gate.counts() == before
    assert rig.gate.verify_store()


def test_retry_is_idempotent_and_restart_preserves_group_vector(tmp_path):
    db_path = tmp_path / "group-gate.sqlite3"
    rig = Rig(db_path)
    attempt = rig.attempt()
    members, _ = rig.build(attempt)
    first = rig.accept_after_ordered_reads(attempt, members)
    retry = rig.gate.accept(attempt, members)
    assert retry.observation_receipt_id == first.observation_receipt_id
    assert first.status == retry.status == "GROUP_ONLY"
    assert retry.success_receipt_id is None
    assert retry.briefing is None
    assert retry.idempotent_retry
    expected = rig.gate.counts()
    rig.gate.close()

    reopened = SyntheticSourceGroupGate(rig.config, db_path, lambda: rig.now[0])
    assert reopened.verify_store()
    assert reopened.counts() == expected
    reopened.close()


def test_unanchored_v1_store_is_not_silently_upgraded(tmp_path):
    db_path = tmp_path / "unanchored-v1.sqlite3"
    raw = sqlite3.connect(db_path)
    raw.execute("PRAGMA user_version=1")
    raw.close()

    rig = Rig()
    with pytest.raises(RuntimeError, match="lacks per-source anchor evidence"):
        SyntheticSourceGroupGate(rig.config, db_path, lambda: NOW)
    rig.gate.close()

