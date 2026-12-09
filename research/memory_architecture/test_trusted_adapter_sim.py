import json
from dataclasses import replace

import pytest

from authority_memory import (
    BriefingPreflight,
    BriefingStatus,
    CoverageStatus,
    DutySnapshot,
    MemoryPrototype,
    OpenDuty,
    PolicyRevisionLink,
    PolicySourceSnapshot,
    PolicyVerifier,
    ReceiverOrder,
    ReceiverSnapshot,
    RevocationSnapshot,
    SignedMandateRecord,
    SnapshotCoverage,
    SourceScopeAssertion,
    TransactionWatermark,
    VerifierConfig,
    synthetic_scope_assertion,
)
from orderguard_guard import gate as policy_gate
from trusted_adapter_sim import (
    ActionRequest,
    AdapterStatus,
    CaptureReader,
    SyntheticInjectedAdapter,
    SyntheticSourceInjection,
    TrustedAdapterContractDraft,
    record_observed_delivery,
    record_render_only,
    render_preflight,
    synthetic_injection,
)


NOW = "2026-12-06T12:00:00Z"
POLICY_SOURCE = "synthetic-policy"
REVOCATION_SOURCE = "synthetic-revocations"
DUTY_SOURCE = "synthetic-duties"
RECEIVER_SOURCE = "synthetic-paper-receiver"


class WhitespaceTokenizer:
    def count(self, text):
        return len(text.split())


def _fixture(account_scope="paper-account-A"):
    owner, pinned_root = policy_gate.generate_keypair()
    request = ActionRequest("request-2026-12-06-001", account_scope,
                            "Place the planned PAPER-A buy limit order")
    action_identity = request.identity_sha256
    envelope = policy_gate.sign_mandate({
        "symbols": ["PAPER-A"],
        "sides": ["buy"],
        "maxOrderNotionalUsd": 4000,
        "maxDailyNotionalUsd": 8000,
        "priceBandPct": 5,
        "expiresAt": "2030-01-01T00:00:00Z",
        "referencePrices": {},
    }, owner)
    policy = PolicySourceSnapshot(
        POLICY_SOURCE, 1, NOW,
        (SignedMandateRecord.from_mapping("policy-event-1", 1, envelope),),
        (), RevocationSnapshot(
            REVOCATION_SOURCE, "rev-1", NOW, frozenset(),
            synthetic_scope_assertion("revocation", REVOCATION_SOURCE, account_scope, action_identity),
        ),
        synthetic_scope_assertion("policy", POLICY_SOURCE, account_scope, action_identity),
    )
    duties = DutySnapshot(
        DUTY_SOURCE, "duty-8", NOW,
        (OpenDuty("duty-monthly-recon", "Send monthly reconciliation", "2026-12-08T00:00:00Z",
                  "owner-visible report record"),),
        SnapshotCoverage(DUTY_SOURCE, "duty-8", CoverageStatus.COMPLETE, "duty-checkpoint-8"),
        synthetic_scope_assertion("duties", DUTY_SOURCE, account_scope, action_identity),
    )
    receiver = ReceiverSnapshot(
        RECEIVER_SOURCE, "paper-ledger-12", NOW,
        (ReceiverOrder("paper-order-77", "pending", "0", "2"),),
        SnapshotCoverage(RECEIVER_SOURCE, "paper-ledger-12", CoverageStatus.COMPLETE,
                         "paper-ledger-checkpoint-12"),
        synthetic_scope_assertion("receiver", RECEIVER_SOURCE, account_scope, action_identity),
    )
    injected = synthetic_injection(request, policy, duties, receiver)
    verifier = PolicyVerifier(VerifierConfig(
        policy_source_id=POLICY_SOURCE,
        revocation_source_id=REVOCATION_SOURCE,
        pinned_root=pinned_root,
        revision="python-mandate-verifier-v1",
        observed_at=NOW,
        max_config_age_s=300,
        max_revocation_age_s=300,
        max_policy_source_age_s=300,
    ))
    contract = TrustedAdapterContractDraft(
        POLICY_SOURCE, REVOCATION_SOURCE, DUTY_SOURCE, RECEIVER_SOURCE,
        account_scope, action_identity,
        max_age_s=300,
    )
    preflight = BriefingPreflight(
        tokenizer=WhitespaceTokenizer(), max_tokens=2000,
        expected_verifier_revision="python-mandate-verifier-v1",
        expected_policy_source=POLICY_SOURCE,
        expected_revocation_source=REVOCATION_SOURCE,
        expected_duty_source=DUTY_SOURCE,
        expected_receiver_source=RECEIVER_SOURCE,
        expected_account_scope=account_scope,
        expected_action_identity_sha256=action_identity,
        max_snapshot_age_s=300,
    )
    return injected, SyntheticInjectedAdapter(contract, verifier), preflight


def _load_durable_inputs(store):
    request_json = store.db.execute(
        "SELECT payload_json FROM history WHERE event_id='request-frame-1'"
    ).fetchone()[0]
    frame_json = store.db.execute(
        "SELECT payload_json FROM history WHERE event_id='source-frame-1'"
    ).fetchone()[0]
    request_payload = json.loads(request_json)
    frame = SyntheticSourceInjection.from_dict(json.loads(frame_json)["frame"])
    assert request_payload["identity_sha256"] == frame.request.identity_sha256
    return frame


def _persist_inputs(store, injection):
    store.append("request-frame-1", NOW, "paper_action_request", {
        "request_id": injection.request.request_id,
        "account_scope": injection.request.account_scope,
        "action": injection.request.action,
        "identity_sha256": injection.request.identity_sha256,
    })
    store.append("source-frame-1", NOW, "synthetic_source_frame", {
        "origin": "synthetic_fixture_injection",
        "frame": injection.to_dict(),
    })


def _change_source_scope(injection, source_name, *, dimension=None, missing=False):
    def changed(assertion):
        if missing:
            return None
        if assertion is None:
            return None
        account_scope = assertion.account_scope
        action_identity = assertion.action_identity_sha256
        if dimension == "account":
            account_scope = "paper-account-B" if account_scope != "paper-account-B" else "paper-account-A"
        elif dimension == "action":
            action_identity = "a" * 64 if action_identity != "a" * 64 else "b" * 64
        elif dimension == "digest":
            return replace(assertion, scope_sha256=(
                "0" * 64 if assertion.scope_sha256 != "0" * 64 else "1" * 64
            ))
        return synthetic_scope_assertion(assertion.source_name, assertion.source_id,
                                         account_scope, action_identity)

    policy = injection.policy
    duties, receiver = injection.duties, injection.receiver
    if source_name == "policy":
        policy = replace(policy, scope=changed(policy.scope))
    elif source_name == "revocation":
        policy = replace(policy, revocations=replace(policy.revocations,
                                                     scope=changed(policy.revocations.scope)))
    elif source_name == "duties":
        duties = replace(duties, scope=changed(duties.scope))
    elif source_name == "receiver":
        receiver = replace(receiver, scope=changed(receiver.scope))
    else:
        raise AssertionError(f"unknown scope source: {source_name}")
    # Recompute payload/checkpoint digests so rejection proves scope enforcement itself.
    return synthetic_injection(injection.request, policy, duties, receiver)


def _incoherent_injection(injection, case):
    duties, receiver = injection.duties, injection.receiver
    if case == "duplicate-order-conflict":
        orders = (
            ReceiverOrder("paper-order-77", "pending", "0", "2"),
            ReceiverOrder("paper-order-77", "filled", "2", "2"),
        )
        receiver = ReceiverSnapshot(receiver.source_id, receiver.watermark, receiver.observed_at,
                                    orders, receiver.coverage, receiver.scope)
    elif case == "overfill":
        receiver = ReceiverSnapshot(receiver.source_id, receiver.watermark, receiver.observed_at,
                                    (ReceiverOrder("paper-order-77", "filled", "3", "2"),),
                                    receiver.coverage, receiver.scope)
    elif case == "duplicate-duty-due-dates":
        duties = DutySnapshot(duties.source_id, duties.watermark, duties.observed_at, (
            OpenDuty("duty-monthly-recon", "Send monthly reconciliation", "2026-12-08T00:00:00Z", "report"),
            OpenDuty("duty-monthly-recon", "Send monthly reconciliation", "2026-12-09T00:00:00Z", "report"),
        ), duties.coverage, duties.scope)
    elif case == "blank-duty-id":
        duties = DutySnapshot(duties.source_id, duties.watermark, duties.observed_at, (
            OpenDuty(" ", "Send monthly reconciliation", "2026-12-08T00:00:00Z", "report"),
        ), duties.coverage, duties.scope)
    elif case == "blank-order-id":
        receiver = ReceiverSnapshot(receiver.source_id, receiver.watermark, receiver.observed_at,
                                    (ReceiverOrder("  ", "pending", "0", "2"),),
                                    receiver.coverage, receiver.scope)
    elif case == "nonfinite-quantity":
        receiver = ReceiverSnapshot(receiver.source_id, receiver.watermark, receiver.observed_at,
                                    (ReceiverOrder("paper-order-77", "pending", "0", "NaN"),),
                                    receiver.coverage, receiver.scope)
    elif case == "underscore-quantity":
        receiver = ReceiverSnapshot(receiver.source_id, receiver.watermark, receiver.observed_at,
                                    (ReceiverOrder("paper-order-77", "pending", "0", "1__0"),),
                                    receiver.coverage, receiver.scope)
    elif case == "nonascii-digit":
        receiver = ReceiverSnapshot(receiver.source_id, receiver.watermark, receiver.observed_at,
                                    (ReceiverOrder("paper-order-77", "pending", "0", "٢"),),
                                    receiver.coverage, receiver.scope)
    elif case == "exponent-quantity":
        receiver = ReceiverSnapshot(receiver.source_id, receiver.watermark, receiver.observed_at,
                                    (ReceiverOrder("paper-order-77", "pending", "0", "1e2"),),
                                    receiver.coverage, receiver.scope)
    elif case == "leading-zero-quantity":
        receiver = ReceiverSnapshot(receiver.source_id, receiver.watermark, receiver.observed_at,
                                    (ReceiverOrder("paper-order-77", "pending", "0", "02"),),
                                    receiver.coverage, receiver.scope)
    elif case == "float-quantity":
        receiver = ReceiverSnapshot(receiver.source_id, receiver.watermark, receiver.observed_at,
                                    (ReceiverOrder("paper-order-77", "pending", "0", 2.0),),
                                    receiver.coverage, receiver.scope)
    elif case == "zero-quantity":
        receiver = ReceiverSnapshot(receiver.source_id, receiver.watermark, receiver.observed_at,
                                    (ReceiverOrder("paper-order-77", "pending", "0", "0"),),
                                    receiver.coverage, receiver.scope)
    elif case == "negative-filled-quantity":
        receiver = ReceiverSnapshot(receiver.source_id, receiver.watermark, receiver.observed_at,
                                    (ReceiverOrder("paper-order-77", "pending", "-1", "2"),),
                                    receiver.coverage, receiver.scope)
    elif case == "filled-status-underfilled":
        receiver = ReceiverSnapshot(receiver.source_id, receiver.watermark, receiver.observed_at,
                                    (ReceiverOrder("paper-order-77", "filled", "1", "2"),),
                                    receiver.coverage, receiver.scope)
    elif case == "pending-status-with-fill":
        receiver = ReceiverSnapshot(receiver.source_id, receiver.watermark, receiver.observed_at,
                                    (ReceiverOrder("paper-order-77", "pending", "1", "2"),),
                                    receiver.coverage, receiver.scope)
    else:
        raise AssertionError(f"unknown test case: {case}")
    return synthetic_injection(injection.request, injection.policy, duties, receiver)


@pytest.mark.parametrize("case", [
    "duplicate-order-conflict",
    "overfill",
    "duplicate-duty-due-dates",
    "blank-duty-id",
    "blank-order-id",
    "nonfinite-quantity",
    "underscore-quantity",
    "nonascii-digit",
    "exponent-quantity",
    "leading-zero-quantity",
    "float-quantity",
    "zero-quantity",
    "negative-filled-quantity",
    "filled-status-underfilled",
    "pending-status-with-fill",
])
def test_incoherent_authoritative_snapshots_fail_adapter_and_direct_preflight(tmp_path, case):
    valid_injection, adapter, preflight = _fixture()
    valid_read = adapter.read(valid_injection, NOW)
    assert valid_read.status is AdapterStatus.ACCEPTED
    malformed = _incoherent_injection(valid_injection, case)

    adapted = adapter.read(malformed, NOW)
    assert adapted.status is AdapterStatus.UNAVAILABLE
    assert adapted.read is None
    store = MemoryPrototype(tmp_path / f"{case}.sqlite")
    through_adapter = render_preflight(preflight, adapted, store, NOW)
    assert through_adapter.result.status is BriefingStatus.UNAVAILABLE
    assert through_adapter.evidence is None
    assert "maxOrderNotionalUsd" not in through_adapter.result.content
    assert store.db.execute("SELECT count(*) FROM history").fetchone()[0] == 0

    # Direct renderer callers get the same content validation; a verifier seal alone is insufficient.
    direct = preflight.render(
        authority=valid_read.read.authority,
        duties=malformed.duties,
        receiver=malformed.receiver,
        owner_chat=(),
        action=malformed.request.briefing_binding(),
        account_scope=malformed.request.account_scope,
        action_identity_sha256=malformed.request.identity_sha256,
        now=NOW,
        transaction_watermark=TransactionWatermark(0, "genesis", "0" * 64),
    )
    assert direct.status is BriefingStatus.UNAVAILABLE
    assert "maxOrderNotionalUsd" not in direct.content
    assert store.db.execute(
        "SELECT count(*) FROM history WHERE kind='memory_briefing_delivery_observed'"
    ).fetchone()[0] == 0
    store.close()


def test_valid_filled_quantity_and_unique_duty_control_remain_ready(tmp_path):
    injection, adapter, preflight = _fixture()
    filled = ReceiverSnapshot(
        RECEIVER_SOURCE, "paper-ledger-filled-1", NOW,
        (ReceiverOrder("paper-order-filled", "filled", "2.000", "2"),),
        SnapshotCoverage(RECEIVER_SOURCE, "paper-ledger-filled-1", CoverageStatus.COMPLETE,
                         "paper-ledger-filled-checkpoint"),
        synthetic_scope_assertion("receiver", RECEIVER_SOURCE, injection.request.account_scope,
                                  injection.request.identity_sha256),
    )
    control = synthetic_injection(injection.request, injection.policy, injection.duties, filled)
    accepted = adapter.read(control, NOW)
    assert accepted.status is AdapterStatus.ACCEPTED
    store = MemoryPrototype(tmp_path / "valid-filled.sqlite")
    rendered = render_preflight(preflight, accepted, store, NOW)
    assert rendered.result.status is BriefingStatus.READY
    assert rendered.evidence is not None
    reply, _ = CaptureReader().receive(rendered.evidence)
    assert reply.receiver_orders == (("paper-order-filled", "filled", "2.000", "2"),)
    assert reply.open_duty_ids == ("duty-monthly-recon",)
    store.close()


def test_account_A_and_B_are_independently_ready_with_equal_local_source_ids(tmp_path):
    injection_a, adapter_a, preflight_a = _fixture("paper-account-A")
    injection_b, adapter_b, preflight_b = _fixture("paper-account-B")
    assert injection_a.request.request_id == injection_b.request.request_id
    assert injection_a.request.identity_sha256 != injection_b.request.identity_sha256
    assert injection_a.policy.source_id == injection_b.policy.source_id
    assert injection_a.policy.mandates[0].event_id == injection_b.policy.mandates[0].event_id
    assert injection_a.duties.open_duties[0].duty_id == injection_b.duties.open_duties[0].duty_id
    assert injection_a.receiver.orders[0].order_id == injection_b.receiver.orders[0].order_id
    assert adapter_a.contract.contract_sha256 != adapter_b.contract.contract_sha256

    local_ids = []
    for suffix, injection, adapter, preflight in (
        ("a", injection_a, adapter_a, preflight_a),
        ("b", injection_b, adapter_b, preflight_b),
    ):
        result = adapter.read(injection, NOW)
        assert result.status is AdapterStatus.ACCEPTED
        assert result.read.adapter_contract_sha256 == adapter.contract.contract_sha256
        store = MemoryPrototype(tmp_path / f"scope-{suffix}.sqlite")
        attempt = render_preflight(preflight, result, store, NOW)
        assert attempt.result.status is BriefingStatus.READY
        assert attempt.evidence is not None
        payload = json.loads(attempt.evidence.content_bytes)
        assert payload["scope_binding"]["account_scope"] == injection.request.account_scope
        assert payload["scope_binding"]["action_identity_sha256"] == injection.request.identity_sha256
        reply, observation = CaptureReader().receive(attempt.evidence)
        assert reply.open_duty_ids == ("duty-monthly-recon",)
        assert reply.receiver_orders == (("paper-order-77", "pending", "0", "2"),)
        assert all(row.account_scope == injection.request.account_scope
                   for row in observation.source_vector)
        local_ids.append((reply.mandate_id, reply.open_duty_ids, reply.receiver_orders))
        store.close()
    assert local_ids[0] == local_ids[1]


@pytest.mark.parametrize("source_name,dimension,missing", [
    (source_name, "account", False)
    for source_name in ("policy", "revocation", "duties", "receiver")
] + [
    (source_name, None, True)
    for source_name in ("policy", "revocation", "duties", "receiver")
] + [
    (source_name, "action", False)
    for source_name in ("policy", "revocation", "duties", "receiver")
] + [
    (source_name, "digest", False)
    for source_name in ("policy", "revocation", "duties", "receiver")
])
def test_each_source_scope_is_independently_pinned_for_adapter_and_direct_preflight(
        tmp_path, source_name, dimension, missing):
    injection, adapter, preflight = _fixture("paper-account-A")
    valid = adapter.read(injection, NOW)
    assert valid.status is AdapterStatus.ACCEPTED
    malformed = _change_source_scope(injection, source_name, dimension=dimension, missing=missing)

    adapted = adapter.read(malformed, NOW)
    assert adapted.status is AdapterStatus.UNAVAILABLE
    assert adapted.read is None
    store = MemoryPrototype(tmp_path / f"scope-{source_name}-{dimension}-{missing}.sqlite")
    through_adapter = render_preflight(preflight, adapted, store, NOW)
    assert through_adapter.result.status is BriefingStatus.UNAVAILABLE
    assert through_adapter.evidence is None

    # Reproject policy/revocation claims so direct preflight, not only the adapter, checks them.
    direct_authority = adapter.verifier.project(malformed.policy, NOW)
    direct = preflight.render(
        authority=direct_authority,
        duties=malformed.duties,
        receiver=malformed.receiver,
        owner_chat=(),
        action=malformed.request.briefing_binding(),
        account_scope=malformed.request.account_scope,
        action_identity_sha256=malformed.request.identity_sha256,
        now=NOW,
        transaction_watermark=TransactionWatermark(0, "genesis", "0" * 64),
    )
    assert direct.status is BriefingStatus.UNAVAILABLE
    assert "PAPER-A" not in direct.content and "maxOrderNotionalUsd" not in direct.content
    assert store.db.execute("SELECT count(*) FROM history").fetchone()[0] == 0
    store.close()


def test_request_cannot_retarget_account_under_another_contract():
    source_injection, adapter, _ = _fixture("paper-account-A")
    request_b = ActionRequest(source_injection.request.request_id, "paper-account-B",
                              source_injection.request.action)
    mixed = synthetic_injection(request_b, source_injection.policy,
                                source_injection.duties, source_injection.receiver)
    assert adapter.read(mixed, NOW).status is AdapterStatus.UNAVAILABLE


@pytest.mark.parametrize("account_scope", ["paper-account-A", "paper-account-B"])
def test_compaction_restart_rebuilds_briefing_and_records_observed_delivery(tmp_path, account_scope):
    injection, adapter, preflight = _fixture(account_scope)
    db_path = tmp_path / "research-restart.sqlite"
    store = MemoryPrototype(db_path)
    _persist_inputs(store, injection)

    accepted_before = adapter.read(injection, NOW)
    assert accepted_before.status is AdapterStatus.ACCEPTED
    rendered_before = render_preflight(preflight, accepted_before, store, NOW)
    assert rendered_before.result.status is BriefingStatus.READY
    assert rendered_before.evidence is not None
    assert rendered_before.evidence.reader_observed is False

    # This is the compaction boundary: neither transient value is persisted or passed to rebuild.
    transcript = ["owner said buy", "assistant summary incorrectly claims the order filled"]
    working_summary = "order filled; duty closed"
    del transcript
    del working_summary
    store.close()

    reopened = MemoryPrototype(db_path)
    assert reopened.verify_history()
    rebuilt_injection = _load_durable_inputs(reopened)
    assert rebuilt_injection.to_dict() == injection.to_dict()
    accepted_after = adapter.read(rebuilt_injection, NOW)
    assert accepted_after.status is AdapterStatus.ACCEPTED
    rendered_after = render_preflight(preflight, accepted_after, reopened, NOW)
    assert rendered_after.result.status is BriefingStatus.READY
    assert rendered_after.evidence is not None
    assert rendered_after.evidence.content_bytes == rendered_before.evidence.content_bytes
    assert rendered_after.evidence.transaction_watermark == rendered_before.evidence.transaction_watermark

    reader = CaptureReader()  # Stateless: it receives only the exact rebuilt preflight bytes.
    reply, observed = reader.receive(rendered_after.evidence)
    assert reply.request_id == injection.request.request_id
    assert reply.signed_policy_body["maxOrderNotionalUsd"] == 4000
    assert reply.open_duty_ids == ("duty-monthly-recon",)
    assert reply.receiver_orders == (("paper-order-77", "pending", "0", "2"),)
    assert observed.briefing_sha256 == rendered_after.evidence.briefing_sha256
    assert observed.briefing_version == "operative-memory-brief-v1"
    assert observed.transaction_watermark == rendered_after.evidence.transaction_watermark
    assert [row.source_name for row in observed.source_vector] == [
        "policy", "revocation", "duties", "receiver",
    ]
    assert all(row.origin == "synthetic_fixture_injection" for row in observed.source_vector)
    assert all(row.account_scope == account_scope for row in observed.source_vector)
    assert all(row.action_identity_sha256 == injection.request.identity_sha256
               for row in observed.source_vector)

    record_render_only(reopened, rendered_after.evidence,
                       recorded_at=NOW, event_id="render-only-1")
    record_observed_delivery(reopened, rendered_after.evidence, observed,
                             recorded_at=NOW, event_id="reader-delivery-1")
    render_event = reopened.db.execute(
        "SELECT payload_json FROM history WHERE event_id='render-only-1'"
    ).fetchone()[0]
    delivery_event = reopened.db.execute(
        "SELECT payload_json FROM history WHERE event_id='reader-delivery-1'"
    ).fetchone()[0]
    render_payload, delivery_payload = json.loads(render_event), json.loads(delivery_event)
    assert render_payload["delivery_observed"] is False
    assert delivery_payload["delivery_observed"] is True
    assert delivery_payload["observation_method"] == "capture_reader_received_exact_bytes"
    assert delivery_payload["request_identity_sha256"] == injection.request.identity_sha256
    assert delivery_payload["account_scope"] == account_scope
    assert delivery_payload["action_identity_sha256"] == injection.request.identity_sha256
    assert delivery_payload["adapter_contract_sha256"] == accepted_after.read.adapter_contract_sha256
    assert delivery_payload["briefing_sha256"] == rendered_after.evidence.briefing_sha256
    assert delivery_payload["passed_bytes_base64"] == observed.passed_bytes_base64
    assert delivery_payload["source_vector_sha256"] == observed.source_vector_sha256
    assert reopened.verify_history()
    assert reopened.verify_receipts()
    reopened.close()


@pytest.mark.parametrize("case", [
    "missing-duty",
    "missing-receiver",
    "stale-duty",
    "stale-receiver",
    "stale-policy",
    "incomplete-duty-coverage",
])
def test_missing_or_stale_source_fails_closed_without_partial_policy(tmp_path, case):
    injection, adapter, preflight = _fixture()
    if case == "missing-duty":
        injection = synthetic_injection(injection.request, injection.policy, None, injection.receiver)
    elif case == "missing-receiver":
        injection = synthetic_injection(injection.request, injection.policy, injection.duties, None)
    elif case == "stale-duty":
        stale = DutySnapshot(injection.duties.source_id, injection.duties.watermark,
                             "2026-12-06T11:00:00Z", injection.duties.open_duties,
                             injection.duties.coverage, injection.duties.scope)
        injection = synthetic_injection(injection.request, injection.policy, stale, injection.receiver)
    elif case == "stale-receiver":
        stale = ReceiverSnapshot(injection.receiver.source_id, injection.receiver.watermark,
                                 "2026-12-06T11:00:00Z", injection.receiver.orders,
                                 injection.receiver.coverage, injection.receiver.scope)
        injection = synthetic_injection(injection.request, injection.policy, injection.duties, stale)
    elif case == "stale-policy":
        stale_policy = PolicySourceSnapshot(
            injection.policy.source_id, injection.policy.watermark, "2026-12-06T11:00:00Z",
            injection.policy.mandates, injection.policy.links, injection.policy.revocations,
            injection.policy.scope,
        )
        injection = synthetic_injection(injection.request, stale_policy, injection.duties, injection.receiver)
    elif case == "incomplete-duty-coverage":
        incomplete = DutySnapshot(
            injection.duties.source_id, injection.duties.watermark, injection.duties.observed_at,
            injection.duties.open_duties,
            SnapshotCoverage(DUTY_SOURCE, "duty-8", CoverageStatus.PARTIAL, "partial-checkpoint"),
            injection.duties.scope,
        )
        injection = synthetic_injection(injection.request, injection.policy, incomplete, injection.receiver)

    result = adapter.read(injection, NOW)
    assert result.status is AdapterStatus.UNAVAILABLE
    assert result.read is None
    store = MemoryPrototype(tmp_path / f"{case}.sqlite")
    attempted = render_preflight(preflight, result, store, NOW)
    assert attempted.result.status is BriefingStatus.UNAVAILABLE
    assert attempted.evidence is None
    assert "mandate_id" not in attempted.result.content
    assert "maxOrderNotionalUsd" not in attempted.result.content
    store.close()


def test_render_only_cannot_be_recorded_as_delivery_without_capture_observation(tmp_path):
    injection, adapter, preflight = _fixture()
    store = MemoryPrototype(tmp_path / "render-only.sqlite")
    accepted = adapter.read(injection, NOW)
    attempted = render_preflight(preflight, accepted, store, NOW)
    assert attempted.evidence is not None
    reader_reply, observation = CaptureReader().receive(attempted.evidence)
    assert reader_reply.request_id == injection.request.request_id
    with pytest.raises(ValueError, match="genesis watermark"):
        record_render_only(store, attempted.evidence, recorded_at=NOW, event_id="genesis-render")
    with pytest.raises(ValueError, match="genesis watermark"):
        record_observed_delivery(store, attempted.evidence, observation,
                                 recorded_at=NOW, event_id="genesis-delivery")
    assert store.db.execute("SELECT count(*) FROM history").fetchone()[0] == 0

    _persist_inputs(store, injection)
    attempted = render_preflight(preflight, accepted, store, NOW)
    assert attempted.evidence is not None
    with pytest.raises((ValueError, TypeError)):
        record_observed_delivery(store, attempted.evidence, object(),
                                 recorded_at=NOW, event_id="forged-delivery")
    record_render_only(store, attempted.evidence, recorded_at=NOW, event_id="render-only")
    row = store.db.execute(
        "SELECT payload_json FROM history WHERE event_id='render-only'"
    ).fetchone()[0]
    assert json.loads(row)["delivery_observed"] is False
    assert store.db.execute(
        "SELECT count(*) FROM history WHERE kind='memory_briefing_delivery_observed'"
    ).fetchone()[0] == 0
    store.close()


def test_records_reject_foreign_prefix_and_accept_matching_earlier_prefix_after_reopen(tmp_path):
    injection, adapter, preflight = _fixture()
    source_store_path = tmp_path / "source-prefix.sqlite"
    source_store = MemoryPrototype(source_store_path)
    _persist_inputs(source_store, injection)
    accepted = adapter.read(injection, NOW)
    artifact = render_preflight(preflight, accepted, source_store, NOW).evidence
    assert artifact is not None
    _, observed = CaptureReader().receive(artifact)
    referenced_mark = artifact.transaction_watermark
    assert referenced_mark.seq == 2

    # Even on the same store and same watermark, an unpersisted alternate source frame is foreign.
    changed_receiver = ReceiverSnapshot(
        injection.receiver.source_id, injection.receiver.watermark, injection.receiver.observed_at,
        (ReceiverOrder("paper-order-77", "accepted", "0", "2"),),
        injection.receiver.coverage, injection.receiver.scope,
    )
    alternate_frame = synthetic_injection(
        injection.request, injection.policy, injection.duties, changed_receiver,
    )
    alternate_read = adapter.read(alternate_frame, NOW)
    assert alternate_read.status is AdapterStatus.ACCEPTED
    alternate_artifact = render_preflight(preflight, alternate_read, source_store, NOW).evidence
    assert alternate_artifact is not None
    assert alternate_artifact.transaction_watermark == referenced_mark
    _, alternate_observation = CaptureReader().receive(alternate_artifact)
    before_alternate = source_store.db.execute("SELECT count(*) FROM history").fetchone()[0]
    with pytest.raises(ValueError, match="lacks the matching persisted request and source frame"):
        record_render_only(source_store, alternate_artifact,
                           recorded_at=NOW, event_id="alternate-render")
    with pytest.raises(ValueError, match="lacks the matching persisted request and source frame"):
        record_observed_delivery(source_store, alternate_artifact, alternate_observation,
                                 recorded_at=NOW, event_id="alternate-delivery")
    assert source_store.db.execute("SELECT count(*) FROM history").fetchone()[0] == before_alternate

    foreign_injection, _, _ = _fixture()
    foreign_request = ActionRequest("foreign-request", "paper-account-B", "Review a different paper action")
    foreign_injection = synthetic_injection(
        foreign_request, foreign_injection.policy, foreign_injection.duties, foreign_injection.receiver,
    )
    foreign_store = MemoryPrototype(tmp_path / "foreign-prefix.sqlite")
    _persist_inputs(foreign_store, foreign_injection)
    assert foreign_store.watermark(2) != referenced_mark
    before_count = foreign_store.db.execute("SELECT count(*) FROM history").fetchone()[0]
    with pytest.raises(ValueError, match="not in the receiving store"):
        record_render_only(foreign_store, artifact, recorded_at=NOW, event_id="foreign-render")
    with pytest.raises(ValueError, match="not in the receiving store"):
        record_observed_delivery(foreign_store, artifact, observed,
                                 recorded_at=NOW, event_id="foreign-delivery")
    assert foreign_store.db.execute("SELECT count(*) FROM history").fetchone()[0] == before_count
    assert foreign_store.verify_history()
    foreign_store.close()

    # A legitimate earlier prefix remains referenceable after later events and process restart.
    source_store.append("later-event", NOW, "ordinary_note", {"body": "later harmless event"})
    source_store.close()
    reopened = MemoryPrototype(source_store_path)
    assert reopened.verify_history()
    assert reopened.watermark(2) == referenced_mark
    record_render_only(reopened, artifact, recorded_at=NOW, event_id="valid-earlier-render")
    record_observed_delivery(reopened, artifact, observed,
                             recorded_at=NOW, event_id="valid-earlier-delivery")
    delivery_json = reopened.db.execute(
        "SELECT payload_json FROM history WHERE event_id='valid-earlier-delivery'"
    ).fetchone()[0]
    delivery = json.loads(delivery_json)
    assert delivery["transaction_watermark"]["seq"] == 2
    assert reopened.watermark().seq == 5
    assert reopened.verify_history()
    reopened.close()
