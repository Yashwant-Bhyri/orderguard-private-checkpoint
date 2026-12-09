"""Independent synthetic fixtures for the signed source/checkpoint verifier."""
from __future__ import annotations

import hashlib
import json
import sqlite3
from dataclasses import replace

import pytest
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey

from source_checkpoint_verifier import (
    ANCHOR_PROTOCOL,
    GENESIS,
    SOURCE_PROTOCOL,
    HoldError,
    SignedMessage,
    SourceVerifierConfig,
    SyntheticSourceCheckpointVerifier,
)


NOW = 1_800_000_000
SOURCE_DOMAIN = b"OrderGuard/SyntheticSourceObservation/v1\0"
ANCHOR_DOMAIN = b"OrderGuard/SyntheticAnchorObservation/v1\0"
CHECKPOINT_PROTOCOL = "og-memory-synthetic-checkpoint-v1"


def fixture_json(value):
    """Test-owned canonical encoding, deliberately independent of the module."""
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def fixture_sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def fixture_sign(key, domain: bytes, value) -> SignedMessage:
    payload = fixture_json(value)
    return SignedMessage(payload, key.sign(domain + payload))


def checkpoint(artifact: bytes, seq: int = 1, prev_hash: str = GENESIS):
    artifact_sha = fixture_sha(artifact)
    head_hash = fixture_sha(fixture_json({
        "protocol": CHECKPOINT_PROTOCOL,
        "prev_hash": prev_hash,
        "seq": seq,
        "artifact_sha256": artifact_sha,
    }))
    return {"epoch": "epoch-A", "seq": seq, "prev_hash": prev_hash,
            "head_hash": head_hash}


class Fixture:
    def __init__(self, path=":memory:"):
        self.now = [NOW]
        # Test-owned private seeds. Source and anchor principals are independent.
        self.source_key = Ed25519PrivateKey.from_private_bytes(bytes(range(32)))
        self.anchor_key = Ed25519PrivateKey.from_private_bytes(bytes(range(32, 64)))
        self.other_key = Ed25519PrivateKey.from_private_bytes(bytes(reversed(range(32))))
        self.config = SourceVerifierConfig(
            account_id="paper-account-A",
            source_kind="paper-receiver-snapshot",
            source_id="receiver-A",
            source_public_key=self.source_key.public_key(),
            anchor_id="independent-head-witness-A",
            anchor_public_key=self.anchor_key.public_key(),
            epoch="epoch-A",
            max_request_lifetime_s=30,
            max_source_state_age_s=30,
            max_anchor_observation_age_s=30,
            max_clock_skew_s=2,
        )
        self.verifier = SyntheticSourceCheckpointVerifier(self.config, path, lambda: self.now[0])

    def challenge(self, n: int = 1, request_id: str | None = None):
        return self.verifier.issue_challenge(
            request_id or f"request-{n}", fixture_sha(f"action-{n}".encode()),
            nonce=f"{n:064x}")

    def package(self, challenge, artifact=b"synthetic-policy-state-A", *, seq=1,
                prev_hash=GENESIS, coverage="complete", source_signer=None,
                anchor_signer=None, source_changes=None, source_observation_changes=None,
                anchor_changes=None, anchor_observation_changes=None,
                anchor_checkpoint=None):
        cp = checkpoint(artifact, seq, prev_hash)
        source_observation = {"observed_at": self.now[0], "attested_at": self.now[0],
                              "asserts_latest": True}
        source_observation.update(source_observation_changes or {})
        source = {
            "protocol": SOURCE_PROTOCOL,
            "account_id": self.config.account_id,
            "source_kind": self.config.source_kind,
            "source_id": self.config.source_id,
            "source_principal_id": self.config.source_principal_id,
            "request_binding": challenge.as_dict(),
            "checkpoint": cp,
            "coverage": coverage,
            "artifact_sha256": fixture_sha(artifact),
            "source_observation": source_observation,
        }
        source.update(source_changes or {})

        anchor_observation = {"observed_at": self.now[0], "attested_at": self.now[0],
                              "asserts_latest": True}
        anchor_observation.update(anchor_observation_changes or {})
        anchor = {
            "protocol": ANCHOR_PROTOCOL,
            "account_id": self.config.account_id,
            "source_kind": self.config.source_kind,
            "source_id": self.config.source_id,
            "anchor_id": self.config.anchor_id,
            "anchor_principal_id": self.config.anchor_principal_id,
            "request_binding": challenge.as_dict(),
            "checkpoint": anchor_checkpoint or cp,
            "artifact_sha256": fixture_sha(artifact),
            "anchor_observation": anchor_observation,
        }
        anchor.update(anchor_changes or {})
        return (
            artifact,
            fixture_sign(source_signer or self.source_key, SOURCE_DOMAIN, source),
            fixture_sign(anchor_signer or self.anchor_key, ANCHOR_DOMAIN, anchor),
        )

    def reject_without_write(self, challenge, package, code):
        with pytest.raises(HoldError) as err:
            self.verifier.accept(challenge, *package)
        assert err.value.code == code
        assert self.verifier.counts() == {"checkpoints": 0, "receipts": 0, "history": 0}


def test_independent_signed_fixture_is_accepted_and_persisted():
    f = Fixture()
    challenge = f.challenge()
    package = f.package(challenge)
    receipt = f.verifier.accept(challenge, *package)
    assert receipt.artifact == package[0]
    assert receipt.checkpoint_id
    assert not receipt.idempotent_retry
    assert f.verifier.counts() == {"checkpoints": 1, "receipts": 1, "history": 1}
    assert f.verifier.verify_store()


@pytest.mark.parametrize("signer", ["source", "anchor"])
def test_wrong_signer_holds_without_writes(signer):
    f = Fixture()
    challenge = f.challenge()
    package = list(f.package(challenge))
    package[1 if signer == "source" else 2] = f.package(
        challenge, source_signer=f.other_key if signer == "source" else None,
        anchor_signer=f.other_key if signer == "anchor" else None)[1 if signer == "source" else 2]
    f.reject_without_write(challenge, tuple(package), "invalid_signature")


def test_wrong_account_and_action_binding_hold_without_writes():
    f = Fixture()
    challenge = f.challenge()
    pkg = f.package(challenge, source_changes={"account_id": "paper-account-B"})
    f.reject_without_write(challenge, pkg, "scope_mismatch")

    challenge = f.challenge(2)
    other_binding = {**challenge.as_dict(), "action_identity_sha256": fixture_sha(b"other action")}
    pkg = f.package(challenge, source_changes={"request_binding": other_binding})
    f.reject_without_write(challenge, pkg, "request_binding_mismatch")


def test_stale_source_and_stale_independent_anchor_each_hold():
    f = Fixture()
    challenge = f.challenge()
    pkg = f.package(challenge, source_observation_changes={"observed_at": NOW - 100})
    f.reject_without_write(challenge, pkg, "source_state_stale")

    challenge = f.challenge(2)
    pkg = f.package(challenge, anchor_observation_changes={"observed_at": NOW - 100})
    f.reject_without_write(challenge, pkg, "anchor_stale")


def test_mismatched_anchor_head_holds_without_writes():
    f = Fixture()
    challenge = f.challenge()
    alternate = checkpoint(b"different synthetic state")
    pkg = f.package(challenge, anchor_checkpoint=alternate)
    f.reject_without_write(challenge, pkg, "head_mismatch")


@pytest.mark.parametrize("coverage", ["partial", "unknown"])
def test_partial_or_unknown_source_coverage_holds(coverage):
    f = Fixture()
    challenge = f.challenge()
    f.reject_without_write(challenge, f.package(challenge, coverage=coverage), "coverage_incomplete")


def test_same_nonce_exact_retry_is_idempotent_but_changed_evidence_holds():
    f = Fixture()
    challenge = f.challenge()
    package = f.package(challenge)
    first = f.verifier.accept(challenge, *package)
    retry = f.verifier.accept(challenge, *package)
    assert retry.receipt_id == first.receipt_id
    assert retry.idempotent_retry
    assert f.verifier.counts() == {"checkpoints": 1, "receipts": 1, "history": 1}

    changed = f.package(challenge, source_observation_changes={"observed_at": NOW - 1})
    with pytest.raises(HoldError) as err:
        f.verifier.accept(challenge, *changed)
    assert err.value.code == "nonce_reuse"
    assert f.verifier.counts() == {"checkpoints": 1, "receipts": 1, "history": 1}


def test_two_fresh_requests_share_checkpoint_but_have_distinct_receipts():
    f = Fixture()
    first = f.verifier.accept(f.challenge(1), *f.package(f.challenge(1)))
    second_challenge = f.challenge(2)
    second = f.verifier.accept(second_challenge, *f.package(second_challenge))
    assert first.checkpoint_id == second.checkpoint_id
    assert first.receipt_id != second.receipt_id
    assert f.verifier.counts() == {"checkpoints": 1, "receipts": 2, "history": 2}
    assert f.verifier.verify_store()


def test_rollback_and_same_sequence_conflict_hold_atomically():
    f = Fixture()
    c1 = f.challenge(1)
    p1 = f.package(c1, artifact=b"state-1")
    first = f.verifier.accept(c1, *p1)
    second_artifact = b"state-2"
    c2 = f.challenge(2)
    p2 = f.package(c2, artifact=second_artifact, seq=2,
                   prev_hash=checkpoint(b"state-1")["head_hash"])
    f.verifier.accept(c2, *p2)
    counts = f.verifier.counts()

    rollback_challenge = f.challenge(3)
    with pytest.raises(HoldError) as err:
        f.verifier.accept(rollback_challenge,
                          *f.package(rollback_challenge, artifact=b"state-1"))
    assert err.value.code == "checkpoint_rollback"
    assert f.verifier.counts() == counts


def test_same_sequence_with_different_head_is_equivocation():
    f = Fixture()
    challenge = f.challenge(1)
    f.verifier.accept(challenge, *f.package(challenge, artifact=b"state-A"))
    counts = f.verifier.counts()
    conflict = f.challenge(2)
    with pytest.raises(HoldError) as err:
        f.verifier.accept(conflict, *f.package(conflict, artifact=b"state-B"))
    assert err.value.code == "checkpoint_equivocation"
    assert f.verifier.counts() == counts


def test_bad_signature_and_artifact_byte_change_hold_without_writes():
    f = Fixture()
    challenge = f.challenge()
    artifact, source, anchor = f.package(challenge)
    bad_source = SignedMessage(source.payload, bytes([source.signature[0] ^ 1]) + source.signature[1:])
    f.reject_without_write(challenge, (artifact, bad_source, anchor), "invalid_signature")
    f.reject_without_write(challenge, (artifact + b"!", source, anchor), "artifact_mismatch")


def test_reopen_reverifies_history_and_returns_historical_only_after_freshness_expires(tmp_path):
    db_path = tmp_path / "synthetic-attestations.sqlite3"
    f = Fixture(db_path)
    challenge = f.challenge()
    package = f.package(challenge, artifact="policy π\n".encode("utf-8"))
    accepted = f.verifier.accept(challenge, *package)
    f.now[0] += 1_000
    with pytest.raises(HoldError) as err:
        f.verifier.accept(challenge, *package)
    assert err.value.code == "request_stale"
    assert f.verifier.counts() == {"checkpoints": 1, "receipts": 1, "history": 1}
    f.verifier.close()

    reopened = SyntheticSourceCheckpointVerifier(f.config, db_path, lambda: f.now[0])
    assert reopened.verify_store()
    historical = reopened.historical_replay(accepted.receipt_id)
    assert historical.historical_only
    assert historical.artifact == package[0]
    assert historical.checkpoint_id == accepted.checkpoint_id
    assert reopened.counts() == {"checkpoints": 1, "receipts": 1, "history": 1}
    reopened.close()


def test_durable_store_rejects_a_different_pinned_profile(tmp_path):
    db_path = tmp_path / "profile.sqlite3"
    f = Fixture(db_path)
    f.verifier.close()
    other_config = replace(f.config, account_id="paper-account-B")
    with pytest.raises(HoldError) as err:
        SyntheticSourceCheckpointVerifier(other_config, db_path, lambda: NOW)
    assert err.value.code == "store_profile_mismatch"


def test_local_receipt_payload_tamper_is_detected_after_reopen(tmp_path):
    db_path = tmp_path / "tampered.sqlite3"
    f = Fixture(db_path)
    challenge = f.challenge()
    accepted = f.verifier.accept(challenge, *f.package(challenge))
    f.verifier.close()

    raw_db = sqlite3.connect(db_path)
    raw_db.execute("DROP TRIGGER receipts_no_update")
    raw_db.execute("UPDATE receipts SET payload_json=payload_json || 'x'")
    raw_db.commit()
    raw_db.close()

    reopened = SyntheticSourceCheckpointVerifier(f.config, db_path, lambda: NOW)
    with pytest.raises(HoldError) as err:
        reopened.historical_replay(accepted.receipt_id)
    assert err.value.code == "local_history_invalid"
    reopened.close()


def test_source_and_anchor_must_be_distinct_principals():
    f = Fixture()
    with pytest.raises(ValueError, match="must be distinct"):
        replace(f.config, anchor_public_key=f.config.source_public_key)
    f.verifier.close()

