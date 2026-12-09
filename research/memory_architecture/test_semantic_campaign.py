"""Run the bounded deterministic semantic stability campaign and print local metrics."""
from __future__ import annotations

import json
from collections import Counter

import pytest

from semantic_campaign import _effective_case, run_campaign
from test_source_group_gate import NOW


def test_chronological_campaign_reports_correctness_and_hardware_local_latency():
    report = run_campaign(48)
    assert report["fixture"] == "synthetic-paper-only"
    assert report["attempted_events"] == 48
    assert report["committed_group_receipts"] == 16
    assert report["success_receipts"] == 8
    assert report["outcomes"] == {
        "READY": 8,
        "GROUP_HOLD": 16,
        "SEMANTIC_HOLD": 16,
        "DENY": 8,
    }
    assert report["failure_types"] == {
        "missing_role": 8,
        "contradictory_receiver": 8,
        "expired_at_acceptance": 8,
        "bad_signature": 8,
    }
    assert report["sample_counts"] == {
        "acceptance": 48,
        "reopen": 12,
        "historical_replay": 24,
    }
    assert report["elapsed_s"] < 180
    assert report["latency_ms"]["acceptance_all"]["p50_ms"] is not None
    assert report["latency_ms"]["acceptance_all"]["p95_ms"] is not None
    assert report["latency_ms"]["reopen"]["p50_ms"] is not None
    assert report["latency_ms"]["full_history_replay"]["p95_ms"] is not None
    assert report["latency_ms"]["terminal_earliest_replay"]["n"] == 4
    assert report["latency_ms"]["terminal_latest_replay"]["n"] == 4
    print("SEMANTIC_CAMPAIGN_METRICS=" + json.dumps(report, sort_keys=True))


@pytest.mark.parametrize("event_count", [14, 15, 17])
def test_non_multiple_prefix_counts_use_actual_committed_group_totals(event_count):
    report = run_campaign(event_count)
    cases = Counter(_effective_case(index, NOW + 300) for index in range(event_count))
    assert report["attempted_events"] == event_count
    assert report["outcomes"] == {
        "READY": cases["valid"],
        "GROUP_HOLD": cases["missing_role"] + cases["bad_signature"],
        "SEMANTIC_HOLD": cases["contradictory_receiver"] + cases["expired_at_acceptance"],
        "DENY": cases["revoked"],
    }
    actual_committed = report["outcomes"]["READY"] + report["outcomes"]["DENY"]
    assert report["committed_group_receipts"] == actual_committed
    terminal = report["latency_ms"]["by_history_checkpoint"][str(event_count)]
    assert terminal["attempted_events"] == event_count
    assert terminal["committed_group_receipts"] == actual_committed
