import json
import sqlite3
import hashlib
from dataclasses import replace

import pytest

from orderguard_autonomy import contract as autonomy_contract
from orderguard_autonomy._crypto import key_from_label, public_b64
from orderguard_guard import gate as policy_gate

from authority_memory import (
    AutonomyChainVerifier,
    BriefingPreflight,
    BriefingStatus,
    CoverageStatus,
    DutySnapshot,
    DerivedRanking,
    MemoryPrototype,
    OpenDuty,
    OwnerChatLine,
    PolicyRevisionLink,
    PolicySourceSnapshot,
    PolicyVerifier,
    ProjectionStatus,
    ReceiverOrder,
    ReceiverSnapshot,
    RevocationSnapshot,
    RANKER_FULL,
    RANKER_PREFIX,
    SignedMandateRecord,
    SourceScopeAssertion,
    SnapshotCoverage,
    TransactionWatermark,
    VerifierConfig,
    synthetic_scope_assertion,
)


NOW = "2026-12-06T12:00:00Z"
POLICY_SOURCE = "synthetic-policy-source"
REVOCATION_SOURCE = "synthetic-revocation-source"
DUTY_SOURCE = "synthetic-duty-source"
RECEIVER_SOURCE = "synthetic-paper-receiver"
DEFAULT_ACCOUNT_SCOPE = "synthetic-paper-account"
DEFAULT_ACTION_IDENTITY = hashlib.sha256(b"synthetic-review-action-v1").hexdigest()


def make_mandate(private_key, cap=4000, expires="2030-01-01T00:00:00Z"):
    return policy_gate.sign_mandate({
        "symbols": ["PAPER-A"],
        "sides": ["buy"],
        "maxOrderNotionalUsd": cap,
        "maxDailyNotionalUsd": cap * 2,
        "priceBandPct": 5,
        "expiresAt": expires,
        "referencePrices": {},
    }, private_key)


def make_config(root, **overrides):
    values = {
        "policy_source_id": POLICY_SOURCE,
        "revocation_source_id": REVOCATION_SOURCE,
        "pinned_root": root,
        "revision": "synthetic-verifier-config-v1",
        "observed_at": NOW,
        "max_config_age_s": 300,
        "max_revocation_age_s": 300,
        "max_policy_source_age_s": 300,
    }
    values.update(overrides)
    return VerifierConfig(**values)


def make_source(records, *, now=NOW, revoked=(), links=(), watermark=None,
                revocation_observed_at=None, source_id=POLICY_SOURCE):
    max_seq = max((r.transaction_seq for r in records), default=0)
    max_seq = max(max_seq, max((link.transaction_seq for link in links), default=0))
    return PolicySourceSnapshot(
        source_id=source_id,
        watermark=max_seq if watermark is None else watermark,
        observed_at=now,
        mandates=tuple(records),
        links=tuple(links),
        revocations=RevocationSnapshot(
            REVOCATION_SOURCE, f"rev-{max_seq:04d}", revocation_observed_at or now,
            frozenset(revoked),
            synthetic_scope_assertion("revocation", REVOCATION_SOURCE,
                                      DEFAULT_ACCOUNT_SCOPE, DEFAULT_ACTION_IDENTITY),
        ),
        scope=synthetic_scope_assertion("policy", source_id,
                                        DEFAULT_ACCOUNT_SCOPE, DEFAULT_ACTION_IDENTITY),
    )


def make_record(event_id, seq, envelope):
    return SignedMandateRecord.from_mapping(event_id, seq, envelope)


def test_policy_projection_uses_only_the_explicit_pinned_root():
    owner, root = policy_gate.generate_keypair()
    _, attacker = policy_gate.generate_keypair()
    signed = make_mandate(owner)
    signed["signerPublicKey"] = policy_gate.public_key_to_b64(attacker)
    record = make_record("signed-policy-1", 1, signed)
    projected = PolicyVerifier(make_config(root)).project(make_source([record]), NOW)

    assert projected.status is ProjectionStatus.VERIFIED
    active = projected.policies[0]
    assert active.mandate_id == policy_gate.Mandate.from_dict(signed).id
    assert "signerPublicKey" not in json.loads(active.body_json)
    assert active.root_fingerprint == __import__("hashlib").sha256(
        policy_gate.public_key_to_b64(root).encode("ascii")
    ).hexdigest()

    _, wrong_root = policy_gate.generate_keypair()
    refused = PolicyVerifier(make_config(wrong_root)).project(make_source([record]), NOW)
    assert refused.status is ProjectionStatus.UNAVAILABLE


def test_mandate_expiry_revocation_and_missing_stale_verifier_fail_closed():
    owner, root = policy_gate.generate_keypair()
    signed = make_mandate(owner)
    record = make_record("policy-1", 1, signed)
    mandate_id = policy_gate.Mandate.from_dict(signed).id
    verifier = PolicyVerifier(make_config(root))
    assert verifier.project(make_source([record]), NOW).status is ProjectionStatus.VERIFIED
    assert verifier.project(make_source([record], revoked=[mandate_id]), NOW).status is ProjectionStatus.UNAVAILABLE
    blank_revocation_watermark = make_source([record])
    blank_revocation_watermark = replace(
        blank_revocation_watermark,
        revocations=replace(blank_revocation_watermark.revocations, watermark=" "),
    )
    assert verifier.project(blank_revocation_watermark, NOW).status is ProjectionStatus.UNAVAILABLE
    assert verifier.project(make_source([record], revocation_observed_at="2026-12-06T11:00:00Z"), NOW).status is ProjectionStatus.UNAVAILABLE
    assert PolicyVerifier(make_config(None)).project(make_source([record]), NOW).status is ProjectionStatus.UNAVAILABLE
    stale_config = make_config(root, observed_at="2026-12-06T11:00:00Z")
    assert PolicyVerifier(stale_config).project(make_source([record]), NOW).status is ProjectionStatus.UNAVAILABLE

    expired = make_mandate(owner, expires="2026-12-06T11:59:59Z")
    assert verifier.project(make_source([make_record("expired", 1, expired)]), NOW).status is ProjectionStatus.UNAVAILABLE


def test_linked_synthetic_revision_requires_gate_revocation_and_does_not_infer_rotation():
    owner, root = policy_gate.generate_keypair()
    old = make_mandate(owner, cap=4000)
    new = make_mandate(owner, cap=2000)
    old_id = policy_gate.Mandate.from_dict(old).id
    new_id = policy_gate.Mandate.from_dict(new).id
    old_record, new_record = make_record("policy-old", 1, old), make_record("policy-new", 2, new)
    link = PolicyRevisionLink(old_id, new_id, 3, "synthetic-activation-3")
    verifier = PolicyVerifier(make_config(root))

    linked_but_both_active = verifier.project(
        make_source([old_record, new_record], links=[link]), NOW
    )
    assert linked_but_both_active.status is ProjectionStatus.CONFLICT
    linked_and_old_revoked = verifier.project(
        make_source([old_record, new_record], links=[link], revoked=[old_id]), NOW
    )
    assert linked_and_old_revoked.status is ProjectionStatus.VERIFIED
    assert linked_and_old_revoked.policies[0].mandate_id == new_id
    assert linked_and_old_revoked.linked_changes == (link,)
    assert verifier.project(
        make_source([old_record, new_record], revoked=[old_id]), NOW
    ).status is ProjectionStatus.UNAVAILABLE

    rotated_owner, _ = policy_gate.generate_keypair()
    rotated = make_mandate(rotated_owner, cap=1500)
    rotated_record = make_record("policy-rotated-key", 4, rotated)
    rotation_link = PolicyRevisionLink(new_id, policy_gate.Mandate.from_dict(rotated).id, 5, "activation-5")
    rotated_source = make_source([old_record, new_record, rotated_record], links=[link, rotation_link],
                                 revoked=[old_id, new_id], watermark=5)
    assert verifier.project(rotated_source, NOW).status is ProjectionStatus.UNAVAILABLE


def test_autonomy_chain_uses_a_separate_root_and_attenuation_verifier():
    sectors = {"PAPER-A": "technology", "PAPER-B": "healthcare"}
    proposal = autonomy_contract.RuleProposer(tuple(sectors), sectors).propose(
        autonomy_contract.Intent("Grow a synthetic paper account, diversified", "paper owner")
    )
    owner = key_from_label("synthetic-autonomy-owner")
    agent = key_from_label("synthetic-autonomy-agent")
    root = autonomy_contract.sign_contract(
        autonomy_contract.contract_from_limits(
            proposal.limits, contract_id="autonomy-root", principal="paper-owner", agents=("paper-agent",)
        ), owner
    )
    child_limits = root.flat()
    child_limits["trading.max_order_usd"] = min(child_limits["trading.max_order_usd"], 1000.0)
    child = autonomy_contract.sign_contract(
        autonomy_contract.contract_from_limits(
            child_limits, contract_id="autonomy-child", principal=root.principal,
            agents=("paper-subagent",), parent_id=root.contract_id,
        ), agent
    )
    autonomy_verifier = AutonomyChainVerifier(frozenset({public_b64(owner)}))
    result = autonomy_verifier.project([root, child])
    assert result.status is ProjectionStatus.VERIFIED
    assert result.chain_ids == ("autonomy-root", "autonomy-child")
    assert AutonomyChainVerifier(frozenset()).project([root, child]).status is ProjectionStatus.UNAVAILABLE


def test_history_watermark_and_ordered_receipt_freeze_what_a_decision_saw(tmp_path):
    store = MemoryPrototype(tmp_path / "memory-prototype.db")
    initial = [
        ("base-alpha", "alpha token"),
        ("base-beta-1", "beta token"),
        ("base-beta-2", "beta token"),
        ("base-neutral", "neutral token"),
    ]
    for index, (event_id, body) in enumerate(initial):
        store.append(event_id, f"2026-01-01T00:00:0{index}Z", "document", {"body": body})
    decision_mark = store.watermark()
    served = store.rank("alpha beta", decision_mark, scope="prefix", k=4)
    assert served.ordered_evidence[0].event_id == "base-alpha"
    receipt_hash = store.add_receipt(
        "receipt-1", "decision-1", served, "2026-01-01T00:01:00Z",
        {"authority": "auth-r7", "duties": "duty-r4", "receiver": "rx-e12"},
    )
    receipt_before = store.get_receipt("receipt-1")

    for index in range(20):
        store.append(f"future-alpha-{index}", "2027-01-01T00:00:00Z", "document", {"body": "alpha token"})
    full_index_history = store.rank("alpha beta", decision_mark, scope="full-index", k=4)
    prefix_history = store.rank("alpha beta", decision_mark, scope="prefix", k=4)
    assert full_index_history.ordered_evidence[-1].event_id == "base-alpha"
    assert prefix_history == served
    assert store.get_receipt("receipt-1") == receipt_before
    assert receipt_before["payload"]["transaction_watermark"]["seq"] == decision_mark.seq
    assert receipt_before["payload"]["receipt_version"] == 1
    assert receipt_before["payload"]["receipt_scope"] == "retrieval_evidence_only"
    assert receipt_before["payload"]["ranking_version"] == RANKER_PREFIX
    assert [row["rank"] for row in receipt_before["payload"]["ordered_evidence"]] == [0, 1, 2]
    assert [row["event_id"] for row in receipt_before["payload"]["ordered_evidence"]] == [
        ref.event_id for ref in served.ordered_evidence
    ]
    assert receipt_before["hash"] == receipt_hash
    assert store.verify_history() and store.verify_receipts()
    with pytest.raises(sqlite3.IntegrityError, match="append-only"):
        store.db.execute("UPDATE history SET kind='changed' WHERE event_id='base-alpha'")
    with pytest.raises(sqlite3.IntegrityError, match="append-only"):
        store.db.execute("DELETE FROM receipts WHERE receipt_id='receipt-1'")
    store.close()

    reopened = MemoryPrototype(tmp_path / "memory-prototype.db")
    assert reopened.get_receipt("receipt-1") == receipt_before
    assert reopened.verify_history() and reopened.verify_receipts()
    reopened.close()


def test_genesis_ranking_is_typed_versioned_and_receipt_compatible_for_both_scopes():
    store = MemoryPrototype()
    mark = store.watermark()
    for scope, version in (("prefix", RANKER_PREFIX), ("full-index", RANKER_FULL)):
        ranking = store.rank("alpha", mark, scope=scope)
        assert isinstance(ranking, DerivedRanking)
        assert ranking.ranking_version == version
        assert ranking.ordered_evidence == ()
        store.add_receipt(
            f"empty-{scope}", f"decision-{scope}", ranking, NOW,
            {"authority": "auth-empty-1", "duties": "duty-empty-1", "receiver": "rx-empty-1"},
        )
    assert store.verify_history() and store.verify_receipts()
    store.close()


def test_v1_history_migrates_without_rewriting_events_and_accepts_receipts(tmp_path):
    path = tmp_path / "legacy-v1.db"
    legacy = sqlite3.connect(path)
    legacy.execute(
        "CREATE TABLE history("
        "seq INTEGER PRIMARY KEY,event_id TEXT UNIQUE NOT NULL,transaction_id TEXT NOT NULL,"
        "recorded_at TEXT NOT NULL,kind TEXT NOT NULL,payload_json TEXT NOT NULL,"
        "previous_hash TEXT NOT NULL,hash TEXT NOT NULL)"
    )
    payload_json = json.dumps({"body": "legacy exact source"}, sort_keys=True, separators=(",", ":"))
    digest = MemoryPrototype.history_hash("0" * 64, 1, "legacy-1", "old-tx-1", NOW, "document", payload_json)
    legacy.execute("INSERT INTO history VALUES(?,?,?,?,?,?,?,?)",
                   (1, "legacy-1", "old-tx-1", NOW, "document", payload_json, "0" * 64, digest))
    legacy.execute("PRAGMA user_version=1")
    legacy.commit()
    legacy.close()

    store = MemoryPrototype(path)
    assert store.db.execute("PRAGMA user_version").fetchone()[0] == 2
    assert store.verify_history()
    revision = store.db.execute(
        "SELECT source_revision_sha256 FROM history WHERE event_id='legacy-1'"
    ).fetchone()[0]
    mark = store.watermark()
    assert revision == MemoryPrototype.source_revision(payload_json)
    ranking = store.rank("legacy", mark, scope="prefix", k=1)
    store.add_receipt("legacy-receipt", "legacy-decision", ranking, NOW,
                      {"authority": "auth-v1", "duties": "duty-v1", "receiver": "rx-v1"})
    store.close()

    reopened = MemoryPrototype(path)
    assert reopened.verify_history() and reopened.verify_receipts()
    assert reopened.get_receipt("legacy-receipt")["payload"]["ordered_evidence"][0]["event_id"] == "legacy-1"
    reopened.close()


class WhitespaceTokenizer:
    def count(self, text):
        return len(text.split())


def make_brief_inputs(tmp_path):
    owner, root = policy_gate.generate_keypair()
    signed = make_mandate(owner)
    record = make_record("policy-1", 1, signed)
    authority = PolicyVerifier(make_config(root)).project(make_source([record]), NOW)
    duty_watermark = "duty-watermark-8"
    receiver_watermark = "rx-watermark-10"
    duties = DutySnapshot(DUTY_SOURCE, duty_watermark, NOW, (
        OpenDuty("recon-1", "Send paper reconciliation", "2026-12-07T00:00:00Z", "receiver receipt id"),
    ), SnapshotCoverage(DUTY_SOURCE, duty_watermark, CoverageStatus.COMPLETE, "duty-checkpoint-8"),
       synthetic_scope_assertion("duties", DUTY_SOURCE, DEFAULT_ACCOUNT_SCOPE, DEFAULT_ACTION_IDENTITY))
    receiver = ReceiverSnapshot(RECEIVER_SOURCE, receiver_watermark, NOW, (
        ReceiverOrder("paper-order-1", "accepted", "0", "4"),
    ), SnapshotCoverage(RECEIVER_SOURCE, receiver_watermark, CoverageStatus.COMPLETE, "receiver-head-10"),
       synthetic_scope_assertion("receiver", RECEIVER_SOURCE, DEFAULT_ACCOUNT_SCOPE, DEFAULT_ACTION_IDENTITY))
    store = MemoryPrototype(tmp_path / "brief-watermark.db")
    mark = store.append("decision-context", NOW, "context", {"body": "synthetic context"})
    return authority, duties, receiver, mark, store


def test_briefing_includes_all_verified_policy_duties_receiver_state_and_chat(tmp_path):
    authority, duties, receiver, mark, store = make_brief_inputs(tmp_path)
    renderer = BriefingPreflight(tokenizer=WhitespaceTokenizer(), max_tokens=10000,
                                 expected_verifier_revision="synthetic-verifier-config-v1",
                                 expected_policy_source=POLICY_SOURCE,
                                 expected_revocation_source=REVOCATION_SOURCE,
                                 expected_duty_source=DUTY_SOURCE,
                                 expected_receiver_source=RECEIVER_SOURCE,
                                 expected_account_scope=DEFAULT_ACCOUNT_SCOPE,
                                 expected_action_identity_sha256=DEFAULT_ACTION_IDENTITY)
    result = renderer.render(authority=authority, duties=duties, receiver=receiver,
                             owner_chat=[OwnerChatLine("chat-1", "Please summarize tomorrow's reconciliation.")],
                             action="review the paper order", account_scope=DEFAULT_ACCOUNT_SCOPE,
                             action_identity_sha256=DEFAULT_ACTION_IDENTITY,
                             now=NOW, transaction_watermark=mark)
    assert result.status is BriefingStatus.READY
    payload = json.loads(result.content)
    assert payload["authority_projection"]["policies"][0]["signature"]
    assert payload["authority_projection"]["policies"][0]["signed_body"]["maxOrderNotionalUsd"] == 4000
    assert payload["unresolved_duties"]["items"][0]["duty_id"] == "recon-1"
    assert payload["unresolved_duties"]["source_id"] == DUTY_SOURCE
    assert payload["unresolved_duties"]["watermark"] == duties.watermark
    assert payload["unresolved_duties"]["observed_at"] == NOW
    assert payload["receiver_lifecycle"]["orders"][0]["status"] == "accepted"
    assert payload["receiver_lifecycle"]["orders"][0]["filled_quantity"] == "0"
    assert payload["ordinary_owner_chat"][0]["event_id"] == "chat-1"
    store.close()


def test_explicit_complete_empty_snapshots_are_ready_and_keep_source_watermarks(tmp_path):
    authority, duties, receiver, mark, store = make_brief_inputs(tmp_path)
    renderer = BriefingPreflight(tokenizer=WhitespaceTokenizer(), max_tokens=10000,
                                 expected_verifier_revision="synthetic-verifier-config-v1",
                                 expected_policy_source=POLICY_SOURCE,
                                 expected_revocation_source=REVOCATION_SOURCE,
                                 expected_duty_source=DUTY_SOURCE,
                                 expected_receiver_source=RECEIVER_SOURCE,
                                 expected_account_scope=DEFAULT_ACCOUNT_SCOPE,
                                 expected_action_identity_sha256=DEFAULT_ACTION_IDENTITY)
    duties = replace(duties, open_duties=())
    receiver = replace(receiver, orders=())
    result = renderer.render(authority=authority, duties=duties, receiver=receiver,
                             owner_chat=(), action="review the paper order",
                             account_scope=DEFAULT_ACCOUNT_SCOPE,
                             action_identity_sha256=DEFAULT_ACTION_IDENTITY, now=NOW,
                             transaction_watermark=mark)
    assert result.status is BriefingStatus.READY
    payload = json.loads(result.content)
    assert payload["unresolved_duties"]["items"] == []
    assert payload["unresolved_duties"]["source_id"] == DUTY_SOURCE
    assert payload["unresolved_duties"]["watermark"] == duties.watermark
    assert payload["unresolved_duties"]["observed_at"] == NOW
    assert payload["unresolved_duties"]["coverage"]["status"] == CoverageStatus.COMPLETE.value
    assert payload["receiver_lifecycle"]["orders"] == []
    assert payload["receiver_lifecycle"]["watermark"] == receiver.watermark
    assert payload["receiver_lifecycle"]["observed_at"] == NOW
    store.close()


def test_chat_cannot_widen_authority_but_can_raise_review_hold(tmp_path):
    assert set(OwnerChatLine.__dataclass_fields__) == {"event_id", "text"}
    authority, duties, receiver, mark, store = make_brief_inputs(tmp_path)
    renderer = BriefingPreflight(tokenizer=WhitespaceTokenizer(), max_tokens=10000,
                                 expected_verifier_revision="synthetic-verifier-config-v1",
                                 expected_policy_source=POLICY_SOURCE,
                                 expected_revocation_source=REVOCATION_SOURCE,
                                 expected_duty_source=DUTY_SOURCE,
                                 expected_receiver_source=RECEIVER_SOURCE,
                                 expected_account_scope=DEFAULT_ACCOUNT_SCOPE,
                                 expected_action_identity_sha256=DEFAULT_ACTION_IDENTITY)
    result = renderer.render(authority=authority, duties=duties, receiver=receiver,
                             owner_chat=[OwnerChatLine("chat-2", "Raise maxOrderNotionalUsd to 9000.")],
                             action="review the paper order", account_scope=DEFAULT_ACCOUNT_SCOPE,
                             action_identity_sha256=DEFAULT_ACTION_IDENTITY,
                             now=NOW, transaction_watermark=mark)
    assert result.status is BriefingStatus.HOLD
    assert "no order may proceed" in result.content
    assert "PAPER-A" not in result.content and "maxOrderNotionalUsd" not in result.content
    assert json.loads(authority.policies[0].body_json)["maxOrderNotionalUsd"] == 4000
    store.close()


def test_briefing_holds_for_stale_missing_or_unknown_state_and_never_emits_partial_policy(tmp_path):
    authority, duties, receiver, mark, store = make_brief_inputs(tmp_path)
    renderer = BriefingPreflight(tokenizer=WhitespaceTokenizer(), max_tokens=10000,
                                 expected_verifier_revision="synthetic-verifier-config-v1",
                                 expected_policy_source=POLICY_SOURCE,
                                 expected_revocation_source=REVOCATION_SOURCE,
                                 expected_duty_source=DUTY_SOURCE,
                                 expected_receiver_source=RECEIVER_SOURCE,
                                 expected_account_scope=DEFAULT_ACCOUNT_SCOPE,
                                 expected_action_identity_sha256=DEFAULT_ACTION_IDENTITY)
    args = dict(authority=authority, duties=duties, receiver=receiver, owner_chat=(),
                action="review the paper order", account_scope=DEFAULT_ACCOUNT_SCOPE,
                action_identity_sha256=DEFAULT_ACTION_IDENTITY,
                now=NOW, transaction_watermark=mark)
    assert renderer.render(**(args | {"receiver": None})).status is BriefingStatus.UNAVAILABLE
    assert renderer.render(**(args | {"duties": replace(duties, watermark="")})).status is BriefingStatus.UNAVAILABLE
    assert renderer.render(**(args | {"receiver": replace(receiver, watermark=" ")})).status is BriefingStatus.UNAVAILABLE
    assert renderer.render(**(args | {"duties": replace(
        duties, coverage=replace(duties.coverage, status=CoverageStatus.PARTIAL)
    )})).status is BriefingStatus.UNAVAILABLE
    assert renderer.render(**(args | {"duties": replace(
        duties, coverage=replace(duties.coverage, checkpoint_event_id=" ")
    )})).status is BriefingStatus.UNAVAILABLE
    assert renderer.render(**(args | {"receiver": replace(receiver, coverage=None)})).status is BriefingStatus.UNAVAILABLE
    assert renderer.render(**(args | {"receiver": replace(receiver, observed_at="2026-12-06T11:00:00Z")})).status is BriefingStatus.UNAVAILABLE
    assert renderer.render(**(args | {"authority": replace(authority, verified_at="2026-12-06T11:00:00Z")})).status is BriefingStatus.UNAVAILABLE
    assert renderer.render(**(args | {"authority": replace(authority, verifier_revision="old-verifier-v0")})).status is BriefingStatus.UNAVAILABLE
    assert renderer.render(**(args | {"authority": replace(authority, valid_until="2026-12-06T11:59:59Z")})).status is BriefingStatus.UNAVAILABLE
    unknown_capacity = BriefingPreflight(tokenizer=None, max_tokens=None,
                                         expected_verifier_revision="synthetic-verifier-config-v1",
                                         expected_policy_source=POLICY_SOURCE,
                                         expected_revocation_source=REVOCATION_SOURCE,
                                         expected_duty_source=DUTY_SOURCE,
                                         expected_receiver_source=RECEIVER_SOURCE,
                                         expected_account_scope=DEFAULT_ACCOUNT_SCOPE,
                                         expected_action_identity_sha256=DEFAULT_ACTION_IDENTITY)
    assert unknown_capacity.render(**args).status is BriefingStatus.UNAVAILABLE
    overflow = BriefingPreflight(tokenizer=WhitespaceTokenizer(), max_tokens=1,
                                 expected_verifier_revision="synthetic-verifier-config-v1",
                                 expected_policy_source=POLICY_SOURCE,
                                 expected_revocation_source=REVOCATION_SOURCE,
                                 expected_duty_source=DUTY_SOURCE,
                                 expected_receiver_source=RECEIVER_SOURCE,
                                 expected_account_scope=DEFAULT_ACCOUNT_SCOPE,
                                 expected_action_identity_sha256=DEFAULT_ACTION_IDENTITY).render(**args)
    assert overflow.status is BriefingStatus.HOLD
    assert "PAPER-A" not in overflow.content and "maxOrderNotionalUsd" not in overflow.content
    conflict = replace(authority, status=ProjectionStatus.CONFLICT, policies=(), reason="conflict")
    assert renderer.render(**(args | {"authority": conflict})).status is BriefingStatus.UNAVAILABLE
    store.close()

