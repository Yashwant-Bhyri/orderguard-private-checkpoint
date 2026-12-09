"""Synthetic fixtures for the candidate-only receiver export evidence audit."""

import json

from receiver_export_audit import Kind, classify_export


def export_fixture(*, activated: bool = False) -> dict:
    parent = "synthetic-parent-id"
    active = "synthetic-child-id" if activated else parent
    policy = {
        "ledgerId": "synthetic-ledger-id",
        "parentId": parent,
        "revision": 1 if activated else 0,
        "activeId": active,
        "scope": {
            "symbols": ["AAPL"],
            "sides": ["buy"],
            "maxOrderNotionalUsd": 10000,
            "maxDailyNotionalUsd": 20000,
            "priceBandPct": 5,
            "expiresAt": "2030-01-01T00:00:00Z",
            "referencePrices": {"AAPL": 222.7},
        },
    }
    events = []
    if activated:
        events.append({
            "seq": 1,
            "type": "policy_activated",
            "order_id": None,
            "payload": json.dumps({
                "parentId": parent,
                "activeId": active,
                "revision": 1,
                "authorizationDigest": "synthetic-digest-only",
                "cancelled": 0,
            }, separators=(",", ":")),
            "prev_hash": "synthetic-prev-hash",
            "hash": "synthetic-event-hash",
        })
    return {
        "format": "orderguard-ledger-export/1",
        "exportedAt": "2026-12-07T00:00:00Z",
        # This is fixture data, not a result from verifyLedgerDb.
        "verification": {
            "ok": True,
            "problems": [],
            "head": {"seq": len(events), "hash": "synthetic-head"},
            "events": len(events),
            "orders": 0,
            "revoked": False,
        },
        "meta": {
            "schema": "3",
            "mandate_id": "synthetic-mandate",
            "max_daily_cents": "2000000",
            "paper_policy": json.dumps(policy, separators=(",", ":")),
        },
        "orders": [],
        "events": events,
    }


def test_parent_only_export_cannot_prove_signed_parent_authority() -> None:
    result = classify_export(export_fixture())
    assert result.kind is Kind.PARENT_PROOF_NOT_EXPORTED
    assert result.authority_available is False


def test_child_activation_digest_without_original_proof_stays_unavailable() -> None:
    result = classify_export(export_fixture(activated=True))
    assert result.kind is Kind.ACTIVATION_PROOF_NOT_EXPORTED
    assert result.authority_available is False


def test_incomplete_or_unknown_export_stays_unavailable() -> None:
    fixture = export_fixture()
    del fixture["meta"]["paper_policy"]
    result = classify_export(fixture)
    assert result.kind is Kind.INCOMPLETE_OR_UNKNOWN
    assert result.authority_available is False


def test_reported_integrity_failure_stays_unavailable() -> None:
    fixture = export_fixture(activated=True)
    fixture["verification"]["ok"] = False
    result = classify_export(fixture)
    assert result.kind is Kind.REPORTED_LEDGER_FAILURE
    assert result.authority_available is False


def test_revision_activation_mismatch_is_not_treated_as_a_child() -> None:
    fixture = export_fixture(activated=True)
    fixture["events"].clear()
    result = classify_export(fixture)
    assert result.kind is Kind.INCONSISTENT_EXPORT
    assert result.authority_available is False
