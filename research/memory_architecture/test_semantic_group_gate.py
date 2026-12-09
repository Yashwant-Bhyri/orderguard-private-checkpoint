"""Synthetic one-scenario integration of anchored source evidence and policy semantics."""
from __future__ import annotations

import base64
import hashlib
import json
from datetime import datetime, timezone

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PrivateKey
import pytest

from authority_memory import PolicyVerifier, VerifierConfig, synthetic_scope_assertion
from orderguard_guard import gate as policy_gate
from semantic_group_gate import (
    HistoricalReplayStatus,
    SemanticStatus,
    SyntheticPaperSemanticGate,
)
from source_group_gate import ROLE_ORDER, GroupHoldError, SyntheticSourceGroupGate
from test_source_group_gate import NOW, Rig, fixture_json
from trusted_adapter_sim import ActionRequest


ACTION = "Review pending PAPER-A paper order; do not submit or fill it."
REVISION = "paper-verifier-config-v1"


class ByteTokenizer:
    def count(self, text: str) -> int:
        return len(text.encode("utf-8"))


def stamp(epoch: int) -> str:
    return datetime.fromtimestamp(epoch, timezone.utc).isoformat().replace("+00:00", "Z")


def private(seed: int) -> Ed25519PrivateKey:
    return Ed25519PrivateKey.from_private_bytes(bytes((seed + i) % 256 for i in range(32)))


def signed_mandate(key: Ed25519PrivateKey, *, cap: int = 1000,
                   expires: str = "2030-01-01T00:00:00Z") -> dict:
    return policy_gate.sign_mandate({
        "symbols": ["PAPER-A"],
        "sides": ["buy"],
        "maxOrderNotionalUsd": cap,
        "maxDailyNotionalUsd": cap * 2,
        "priceBandPct": 5,
        "expiresAt": expires,
        "referencePrices": {},
    }, key)


def make_artifacts(rig: Rig, request: ActionRequest, owner: Ed25519PrivateKey, *,
                   policy_key: Ed25519PrivateKey | None = None,
                   expires: str = "2030-01-01T00:00:00Z",
                   extra_mandates: tuple[dict, ...] = (),
                   receiver_status: str = "pending", filled: str = "0",
                   revocation_ids: tuple[str, ...] = (),
                   policy_account: str | None = None,
                   malformed_role: str | None = None) -> tuple[dict[str, bytes], str]:
    ids = {row.role: row.source_id for row in rig.bindings}
    scope = lambda role, account=None: synthetic_scope_assertion(
        role, ids[role], account or rig.config.account_id, request.identity_sha256).as_dict()
    envelope = signed_mandate(policy_key or owner, expires=expires)
    mandate_id = policy_gate.Mandate.from_dict(envelope).id
    rows = [{"event_id": "policy-event-1", "transaction_seq": 1, "envelope": envelope}]
    for index, extra in enumerate(extra_mandates, start=2):
        rows.append({"event_id": f"policy-event-{index}", "transaction_seq": index,
                     "envelope": extra})
    policy = {
        "source_id": ids["policy"],
        "watermark": len(rows),
        "observed_at": stamp(NOW),
        "scope": scope("policy", policy_account),
        "mandates": rows,
        "links": [],
    }
    revocation = {
        "status": "revoked" if mandate_id in revocation_ids else "active",
        "source_id": ids["revocation"],
        "watermark": "revocation-1",
        "observed_at": stamp(NOW + 1),
        "revoked_ids": list(revocation_ids),
        "scope": scope("revocation"),
    }
    duty_mark = "duty-checkpoint-1"
    duties = {
        "source_id": ids["duties"],
        "watermark": "duty-1",
        "observed_at": stamp(NOW + 2),
        "scope": scope("duties"),
        "open_duties": [{
            "duty_id": "duty-verify-settlement",
            "text": "Verify the paper receiver settlement record.",
            "due_at": stamp(NOW + 3600),
            "evidence_required": "A matching receiver lifecycle record",
        }],
        "coverage": {"source_id": ids["duties"], "watermark": "duty-1",
                     "status": "complete_through_watermark",
                     "checkpoint_event_id": duty_mark},
    }
    receiver = {
        "source_id": ids["receiver"],
        "watermark": "receiver-1",
        "observed_at": stamp(NOW + 3),
        "scope": scope("receiver"),
        "orders": [{"order_id": "paper-order-17", "status": receiver_status,
                    "filled_quantity": filled, "quantity": "1"}],
        "coverage": {"source_id": ids["receiver"], "watermark": "receiver-1",
                     "status": "complete_through_watermark",
                     "checkpoint_event_id": "receiver-checkpoint-1"},
    }
    values = {"policy": policy, "revocation": revocation, "duties": duties, "receiver": receiver}
    artifacts = {role: fixture_json(values[role]) for role in ROLE_ORDER}
    if malformed_role is not None:
        artifacts[malformed_role] = b'{"unclosed":'
    return artifacts, mandate_id


def setup(*, path=":memory:", expires="2030-01-01T00:00:00Z", extra_mandates=(),
          receiver_status="pending", filled="0", policy_key=None, policy_account=None,
          malformed_role=None, expected_id=None, max_tokens=100_000):
    rig = Rig(path)
    owner = private(91)
    request = ActionRequest("paper-request-1", rig.config.account_id, ACTION)
    attempt = rig.gate.issue_attempt(request.request_id, request.identity_sha256,
                                    "paper-semantic-attempt-1", nonce="a" * 64)
    extras = tuple(extra_mandates)
    artifacts, mandate_id = make_artifacts(
        rig, request, owner, policy_key=policy_key, expires=expires,
        extra_mandates=extras, receiver_status=receiver_status, filled=filled,
        policy_account=policy_account, malformed_role=malformed_role)
    members, _ = rig.build(attempt, artifacts=artifacts)
    rig.now[0] = NOW + 4
    semantic = make_semantic(rig, owner,
                             mandate_id if expected_id is None else expected_id,
                             max_tokens=max_tokens)
    return rig, owner, request, attempt, members, semantic, mandate_id


def make_semantic(rig: Rig, owner: Ed25519PrivateKey, mandate_id: str, *,
                  max_tokens: int = 100_000, tokenizer_version: str = "utf8-byte-v1"):
    group_gate = rig.gate if isinstance(rig, Rig) else rig
    bindings = group_gate.config.sources
    config = VerifierConfig(
        policy_source_id=next(row.source_id for row in bindings if row.role == "policy"),
        revocation_source_id=next(row.source_id for row in bindings if row.role == "revocation"),
        pinned_root=owner.public_key(), revision=REVISION, observed_at=stamp(NOW),
        max_config_age_s=300, max_revocation_age_s=300, max_policy_source_age_s=300)
    verifier = PolicyVerifier(config)
    return SyntheticPaperSemanticGate(
        group_gate, owner_public_key=owner.public_key(), policy_verifier=verifier,
        expected_account_scope=group_gate.config.account_id,
        expected_mandate_id=mandate_id,
        action_description=ACTION, tokenizer=ByteTokenizer(), tokenizer_id="utf8-byte-count",
        tokenizer_version=tokenizer_version, max_tokens=max_tokens, max_snapshot_age_s=30)


def test_valid_anchored_group_yields_one_exact_semantic_paper_briefing(tmp_path):
    path = tmp_path / "semantic-group.sqlite"
    rig, _, _, attempt, members, semantic, mandate_id = setup(path=path)
    result = semantic.accept(attempt, members)

    assert result.status is SemanticStatus.READY
    assert result.mandate_id == mandate_id
    assert result.group_decision is not None
    assert result.group_decision.success_receipt_id
    payload = json.loads(result.briefing_content)
    assert payload["briefing_version"] == "operative-memory-brief-v1"
    assert payload["authority_projection"]["policies"][0]["mandate_id"] == mandate_id
    assert payload["unresolved_duties"]["items"][0]["duty_id"] == "duty-verify-settlement"
    assert payload["receiver_lifecycle"]["orders"][0] == {
        "order_id": "paper-order-17", "status": "pending",
        "filled_quantity": "0", "quantity": "1"}
    assert "do not submit" in payload["action"]
    assert rig.gate.counts() == {"group_receipts": 1, "success_receipts": 1,
                                 "history": 1, "source_heads": 4}
    assert rig.gate.verify_store()

    wrapper = json.loads(rig.gate.db.execute(
        "SELECT payload_json FROM group_receipts").fetchone()[0])
    assert wrapper["briefing_kind"] == "semantic"
    encoded = json.loads(base64.b64decode(wrapper["briefing_b64"]))
    exact_preflight = base64.b64decode(encoded["preflight_content_b64"])
    assert hashlib.sha256(exact_preflight).hexdigest() == encoded["preflight_content_sha256"]
    assert exact_preflight == result.briefing_content

    rig.gate.close()
    reopened = SyntheticSourceGroupGate(rig.config, path, lambda: rig.now[0])
    assert reopened.verify_store()
    assert reopened.counts() == {"group_receipts": 1, "success_receipts": 1,
                                 "history": 1, "source_heads": 4}
    reopened.close()


def test_validly_attested_expired_policy_has_no_ready_or_success_receipt():
    rig, _, _, attempt, members, semantic, _ = setup(expires="2026-01-01T00:00:00Z")
    result = semantic.accept(attempt, members)
    assert result.status is SemanticStatus.UNAVAILABLE
    assert "policy_unavailable" in result.reason
    assert result.group_decision is None
    assert rig.gate.counts() == {"group_receipts": 0, "success_receipts": 0,
                                 "history": 0, "source_heads": 0}


def test_policy_expiring_at_exact_acceptance_time_is_rejected_without_receipt():
    rig, _, _, attempt, members, semantic, _ = setup(expires=stamp(NOW + 4))
    result = semantic.accept(attempt, members)
    assert result.status is SemanticStatus.UNAVAILABLE
    assert "policy_unavailable" in result.reason
    assert result.group_decision is None
    assert rig.gate.counts() == {"group_receipts": 0, "success_receipts": 0,
                                 "history": 0, "source_heads": 0}


def test_validly_attested_contradictory_receiver_has_no_ready_or_success_receipt():
    rig, _, _, attempt, members, semantic, _ = setup(filled="0.5")
    result = semantic.accept(attempt, members)
    assert result.status is SemanticStatus.UNAVAILABLE
    assert "snapshot_incoherent" in result.reason
    assert result.group_decision is None
    assert rig.gate.counts()["group_receipts"] == 0
    assert rig.gate.counts()["success_receipts"] == 0


def test_unparseable_mandatory_source_artifact_has_no_receipt():
    rig, _, _, attempt, members, semantic, _ = setup(malformed_role="duties")
    result = semantic.accept(attempt, members)
    assert result.status is SemanticStatus.UNAVAILABLE
    assert "unparseable" in result.reason
    assert result.group_decision is None
    assert rig.gate.counts() == {"group_receipts": 0, "success_receipts": 0,
                                 "history": 0, "source_heads": 0}


def test_conflicting_individually_valid_mandates_have_no_receipt():
    owner = private(91)
    alternate = signed_mandate(owner, cap=1200)
    rig, _, _, attempt, members, semantic, _ = setup(extra_mandates=(alternate,))
    result = semantic.accept(attempt, members)
    assert result.status is SemanticStatus.UNAVAILABLE
    assert "policy_unavailable" in result.reason
    assert result.group_decision is None
    assert rig.gate.counts()["success_receipts"] == 0


def test_policy_signed_by_source_like_unpinned_key_is_not_owner_authority():
    attacker = private(33)
    rig, _, _, attempt, members, semantic, _ = setup(policy_key=attacker)
    result = semantic.accept(attempt, members)
    assert result.status is SemanticStatus.UNAVAILABLE
    assert "policy_unavailable" in result.reason
    assert result.group_decision is None
    assert rig.gate.counts()["group_receipts"] == 0


def test_artifact_scope_must_match_the_independently_pinned_paper_account():
    rig, _, _, attempt, members, semantic, _ = setup(policy_account="different-paper-account")
    result = semantic.accept(attempt, members)
    assert result.status is SemanticStatus.UNAVAILABLE
    assert "scope_mismatch" in result.reason
    assert result.group_decision is None
    assert rig.gate.counts()["success_receipts"] == 0


def test_expected_active_policy_identity_is_an_explicit_pin():
    rig, _, _, attempt, members, semantic, _ = setup(expected_id="0" * 16)
    result = semantic.accept(attempt, members)
    assert result.status is SemanticStatus.UNAVAILABLE
    assert "active_policy_mismatch" in result.reason
    assert result.group_decision is None
    assert rig.gate.counts()["group_receipts"] == 0


def test_capacity_overflow_holds_without_partial_policy_or_receipt():
    rig, _, _, attempt, members, semantic, _ = setup(max_tokens=1)
    result = semantic.accept(attempt, members)
    assert result.status is SemanticStatus.HOLD
    assert result.briefing_content is None
    assert result.group_decision is None
    assert rig.gate.counts()["success_receipts"] == 0


def test_synthetic_source_revocation_denies_without_success_receipt():
    # The group gate's explicit revocation vocabulary durably records DENY.
    rig, owner, request, attempt, _, semantic, mandate_id = setup()
    artifacts, _ = make_artifacts(rig, request, owner, revocation_ids=(mandate_id,))
    members, _ = rig.build(attempt, artifacts=artifacts)
    result = semantic.accept(attempt, members)
    assert result.status is SemanticStatus.DENY
    assert result.group_decision is not None and result.group_decision.status == "DENY"
    assert rig.gate.counts() == {"group_receipts": 1, "success_receipts": 0,
                                 "history": 1, "source_heads": 4}
    assert rig.gate.verify_store()


def test_constructor_requires_owner_principal_separate_from_source_witnesses():
    rig = Rig()
    source_owner = rig.keys["policy"].public_key()
    config = VerifierConfig("synthetic-policy-source", "synthetic-revocation-source",
                            source_owner, REVISION, stamp(NOW), 300, 300, 300)
    with pytest.raises(ValueError, match="separate"):
        SyntheticPaperSemanticGate(
            rig.gate, owner_public_key=source_owner,
            policy_verifier=PolicyVerifier(config),
            expected_account_scope=rig.config.account_id,
            expected_mandate_id="0" * 16, action_description=ACTION,
            tokenizer=ByteTokenizer(), tokenizer_id="utf8-byte-count",
            tokenizer_version="utf8-byte-v1", max_tokens=100_000)


def test_historical_replay_reconstructs_exact_bytes_after_live_expiry_without_authority(tmp_path):
    path = tmp_path / "historical-replay.sqlite"
    rig, owner, _, attempt, members, semantic, mandate_id = setup(path=path)
    accepted = semantic.accept(attempt, members)
    assert accepted.status is SemanticStatus.READY
    receipt_id = accepted.group_decision.observation_receipt_id
    original_bytes = accepted.briefing_content
    counts = rig.gate.counts()
    profile_id = semantic.profile_sha256
    rig.gate.close()

    live_expiry = int(datetime.fromisoformat("2030-01-01T00:00:00+00:00").timestamp()) + 1
    reopened = SyntheticSourceGroupGate(rig.config, path, lambda: live_expiry)
    historical_gate = make_semantic(reopened, owner, mandate_id)
    assert historical_gate.profile_sha256 == profile_id
    replay = historical_gate.replay_historical(receipt_id)

    assert replay.status is HistoricalReplayStatus.HISTORICAL_ONLY
    assert replay.verified is True
    assert replay.authority_eligible is False
    assert replay.acceptance_time == NOW + 4
    assert replay.verifier_profile_sha256 == profile_id
    assert replay.briefing_content == original_bytes
    assert reopened.counts() == counts
    reopened.close()


def test_reopening_with_changed_tokenizer_profile_is_rejected_before_replay(tmp_path):
    path = tmp_path / "profile-mismatch.sqlite"
    rig, owner, _, attempt, members, semantic, mandate_id = setup(path=path)
    accepted = semantic.accept(attempt, members)
    assert accepted.status is SemanticStatus.READY
    receipt_id = accepted.group_decision.observation_receipt_id
    before = rig.gate.counts()
    rig.gate.close()

    reopened = SyntheticSourceGroupGate(rig.config, path, lambda: NOW + 20)
    with pytest.raises(GroupHoldError) as err:
        make_semantic(reopened, owner, mandate_id, tokenizer_version="utf8-byte-v2")
    assert err.value.code == "semantic_profile_mismatch"
    assert reopened.counts() == before
    assert reopened.db.execute(
        "SELECT COUNT(*) FROM group_receipts WHERE receipt_id=?", (receipt_id,)
    ).fetchone()[0] == 1
    reopened.close()


def test_historical_replay_rejects_a_tampered_stored_briefing(tmp_path):
    path = tmp_path / "tampered-briefing.sqlite"
    rig, _, _, attempt, members, semantic, _ = setup(path=path)
    accepted = semantic.accept(attempt, members)
    receipt_id = accepted.group_decision.observation_receipt_id
    rig.gate.db.execute("DROP TRIGGER success_receipts_no_update")
    rig.gate.db.execute(
        "UPDATE success_receipts SET briefing_b64=? WHERE group_receipt_id=?",
        (base64.b64encode(b'{"unverified":true}').decode("ascii"), receipt_id),
    )

    replay = semantic.replay_historical(receipt_id)
    assert replay.status is HistoricalReplayStatus.UNAVAILABLE
    assert replay.verified is False
    assert replay.authority_eligible is False
    assert replay.briefing_content is None
    assert "failed verification" in replay.reason


def test_group_only_baseline_cannot_create_or_replay_semantic_success():
    rig, _, _, attempt, members, semantic, _ = setup()
    baseline = rig.gate.accept(attempt, members)
    assert baseline.status == "GROUP_ONLY"
    assert baseline.briefing is None
    assert baseline.success_receipt_id is None
    assert rig.gate.counts()["success_receipts"] == 0

    replay = semantic.replay_historical(baseline.observation_receipt_id)
    assert replay.status is HistoricalReplayStatus.UNAVAILABLE
    assert replay.verified is False
    assert replay.authority_eligible is False


def test_semantic_commit_requires_bound_semantic_verifier_capability():
    rig, _, _, attempt, members, semantic, _ = setup()
    candidate = rig.gate.prepare_group(attempt, members)
    with pytest.raises(GroupHoldError) as err:
        rig.gate.commit_semantic(candidate, b"{}", semantic.revision,
                                 semantic.profile_sha256, candidate.accepted_at,
                                 capability=object())
    assert err.value.code == "semantic_commit_unverified"
    assert rig.gate.counts()["group_receipts"] == 0
    assert rig.gate.counts()["success_receipts"] == 0

