"""Small deterministic timing/correctness campaign for the synthetic semantic gate."""
from __future__ import annotations

import json
import math
import platform
import sqlite3
import sys
import time
import argparse
from collections import Counter
from dataclasses import replace
from pathlib import Path
from tempfile import TemporaryDirectory
from typing import Any

from semantic_group_gate import (
    HistoricalReplayStatus,
    SemanticStatus,
    SyntheticPaperSemanticGate,
)
from source_group_gate import GroupSignedMessage, SyntheticSourceGroupGate
from authority_memory import PolicyVerifier, VerifierConfig
from test_semantic_group_gate import (
    ACTION,
    ByteTokenizer,
    REVISION,
    make_artifacts,
    private,
    stamp,
)
from test_source_group_gate import NOW, Rig, fixture_json
from trusted_adapter_sim import ActionRequest


def _percentile(samples: list[float], percentile: float) -> float | None:
    if not samples:
        return None
    values = sorted(samples)
    rank = max(0, math.ceil(percentile * len(values)) - 1)
    return round(values[rank], 4)


def _summary(samples: list[float]) -> dict[str, float | int | None]:
    return {
        "n": len(samples),
        "p50_ms": _percentile(samples, 0.50),
        "p95_ms": _percentile(samples, 0.95),
    }


def _retime(artifacts: dict[str, bytes], index: int, base_time: int) -> dict[str, bytes]:
    values = {role: json.loads(raw) for role, raw in artifacts.items()}
    values["policy"]["observed_at"] = stamp(base_time)
    values["revocation"]["watermark"] = f"revocation-{index}"
    values["revocation"]["observed_at"] = stamp(base_time + 1)
    values["duties"]["watermark"] = f"duty-{index}"
    values["duties"]["observed_at"] = stamp(base_time + 2)
    values["duties"]["open_duties"][0]["due_at"] = stamp(base_time + 3600)
    values["duties"]["coverage"]["watermark"] = f"duty-{index}"
    values["duties"]["coverage"]["checkpoint_event_id"] = f"duty-checkpoint-{index}"
    values["receiver"]["watermark"] = f"receiver-{index}"
    values["receiver"]["observed_at"] = stamp(base_time + 3)
    values["receiver"]["coverage"]["watermark"] = f"receiver-{index}"
    values["receiver"]["coverage"]["checkpoint_event_id"] = f"receiver-checkpoint-{index}"
    return {role: fixture_json(value) for role, value in values.items()}


def _case_for(index: int) -> str:
    return ("valid", "missing_role", "contradictory_receiver", "revoked",
            "expired_at_acceptance", "bad_signature")[index % 6]


def _effective_case(index: int, campaign_expiry: int) -> str:
    fixture_case = _case_for(index)
    acceptance_time = NOW + index * 5 + 4
    if (fixture_case in {"valid", "contradictory_receiver"}
            and acceptance_time >= campaign_expiry):
        return "policy_expired_during_campaign"
    return fixture_case


def _make_semantic(group_gate, owner, mandate_id: str, event_count: int):
    config = VerifierConfig(
        policy_source_id=next(row.source_id for row in group_gate.config.sources
                              if row.role == "policy"),
        revocation_source_id=next(row.source_id for row in group_gate.config.sources
                                  if row.role == "revocation"),
        pinned_root=owner.public_key(),
        revision=REVISION,
        observed_at=stamp(NOW),
        max_config_age_s=max(300, event_count * 5 + 60),
        max_revocation_age_s=300,
        max_policy_source_age_s=300,
    )
    return SyntheticPaperSemanticGate(
        group_gate,
        owner_public_key=owner.public_key(),
        policy_verifier=PolicyVerifier(config),
        expected_account_scope=group_gate.config.account_id,
        expected_mandate_id=mandate_id,
        action_description=ACTION,
        tokenizer=ByteTokenizer(),
        tokenizer_id="utf8-byte-count",
        tokenizer_version="utf8-byte-v1",
        max_tokens=100_000,
        max_snapshot_age_s=30,
    )


def _checkpoint_links(rig: Rig) -> tuple[dict[str, int], dict[str, str]]:
    heads = rig.gate._validated_heads_from_store()
    if not heads:
        return {}, {}
    return (
        {role: head["seq"] + 1 for role, head in heads.items()},
        {role: head["head_hash"] for role, head in heads.items()},
    )


def _reopen_samples(rig: Rig, owner, mandate_id: str, path: Path,
                    expected_counts: dict[str, int], event_count: int,
                    repeats: int = 4) -> tuple[list[float], Any]:
    rig.gate.close()
    samples = []
    for _ in range(repeats):
        started = time.perf_counter_ns()
        reopened = SyntheticSourceGroupGate(rig.config, path, lambda: rig.now[0])
        assert reopened.verify_store()
        _make_semantic(reopened, owner, mandate_id, event_count)
        elapsed = (time.perf_counter_ns() - started) / 1_000_000
        assert reopened.counts() == expected_counts
        samples.append(elapsed)
        reopened.close()
    rig.gate = SyntheticSourceGroupGate(rig.config, path, lambda: rig.now[0])
    semantic = _make_semantic(rig.gate, owner, mandate_id, event_count)
    return samples, semantic


def run_campaign(event_count: int = 48) -> dict[str, Any]:
    if type(event_count) is not int or event_count < 12 or event_count > 192:
        raise ValueError("campaign size must be 12..192 synthetic events")
    with TemporaryDirectory(prefix="orderguard-semantic-campaign-") as scratch:
        path = Path(scratch) / "campaign.sqlite"
        rig = Rig(path)
        owner = private(91)
        campaign_expiry = NOW + 300
        seed_request = ActionRequest("paper-campaign-seed", rig.config.account_id, ACTION)
        _, mandate_id = make_artifacts(rig, seed_request, owner,
                                       expires=stamp(campaign_expiry))
        semantic = _make_semantic(rig.gate, owner, mandate_id, event_count)

        acceptance_samples: list[float] = []
        acceptance_by_case: dict[str, list[float]] = {}
        outcomes = {case: 0 for case in (
            "READY", "GROUP_HOLD", "SEMANTIC_HOLD", "DENY")}
        receipts: list[tuple[str, bytes]] = []
        failure_types: dict[str, int] = {}
        reopen_by_checkpoint: dict[str, list[float]] = {}
        replay_by_checkpoint: dict[str, list[float]] = {}
        replay_positions: dict[str, dict[str, list[float]]] = {}
        committed_by_checkpoint: dict[str, int] = {}
        checkpoints = {12, 24, 48, event_count // 2, event_count}
        campaign_started = time.perf_counter()

        for index in range(event_count):
            fixture_case = _case_for(index)
            case = _effective_case(index, campaign_expiry)
            base_time = NOW + index * 5
            rig.now[0] = base_time
            request = ActionRequest(f"paper-campaign-{index + 1}",
                                    rig.config.account_id, ACTION)
            attempt = rig.gate.issue_attempt(
                request.request_id, request.identity_sha256,
                f"paper-campaign-attempt-{index + 1}",
                nonce=f"{index + 1:064x}")

            expires = (stamp(base_time + 4) if fixture_case == "expired_at_acceptance"
                       else stamp(campaign_expiry))
            revocations = (mandate_id,) if fixture_case == "revoked" else ()
            filled = "0.5" if fixture_case == "contradictory_receiver" else "0"
            artifacts, _ = make_artifacts(
                rig, request, owner, expires=expires, revocation_ids=revocations,
                filled=filled)
            artifacts = _retime(artifacts, index + 1, base_time)
            seqs, prev_heads = _checkpoint_links(rig)
            members, _ = rig.build(attempt, artifacts=artifacts,
                                   seqs=seqs, prev_heads=prev_heads)
            if fixture_case == "missing_role":
                members.pop("duties")
            elif fixture_case == "bad_signature":
                original = members["receiver"]
                signature = bytearray(original.message.signature)
                signature[-1] ^= 1
                bad_message = GroupSignedMessage(original.message.payload, bytes(signature))
                members["receiver"] = replace(original, message=bad_message)

            before_counts = rig.gate.counts()
            before_heads = rig.gate._validated_heads_from_store()
            rig.now[0] = base_time + 4
            started = time.perf_counter_ns()
            result = semantic.accept(attempt, members)
            elapsed = (time.perf_counter_ns() - started) / 1_000_000
            acceptance_samples.append(elapsed)
            acceptance_by_case.setdefault(case, []).append(elapsed)

            if case == "valid":
                assert result.status is SemanticStatus.READY
                assert result.group_decision is not None and result.success_receipt_id
                outcomes["READY"] += 1
                receipts.append((result.group_decision.observation_receipt_id,
                                 result.briefing_content))
            elif fixture_case == "revoked":
                assert result.status is SemanticStatus.DENY
                assert result.group_decision is not None
                assert result.success_receipt_id is None
                outcomes["DENY"] += 1
            else:
                assert result.status is SemanticStatus.UNAVAILABLE
                assert result.group_decision is None
                assert result.success_receipt_id is None
                if case == "contradictory_receiver":
                    assert "snapshot_incoherent" in result.reason
                if case in {"expired_at_acceptance", "policy_expired_during_campaign"}:
                    assert "policy_unavailable" in result.reason
                outcomes["GROUP_HOLD" if fixture_case in {"missing_role", "bad_signature"}
                         else "SEMANTIC_HOLD"] += 1
                failure_types[case] = failure_types.get(case, 0) + 1

            after_counts = rig.gate.counts()
            after_heads = rig.gate._validated_heads_from_store()
            if result.status in {SemanticStatus.READY, SemanticStatus.DENY}:
                assert after_counts["group_receipts"] == before_counts["group_receipts"] + 1
                assert after_counts["history"] == before_counts["history"] + 1
                assert after_heads != before_heads
            else:
                assert after_counts == before_counts
                assert after_heads == before_heads

            event_number = index + 1
            if event_number in checkpoints:
                key = str(event_number)
                snapshot_counts = rig.gate.counts()
                committed_by_checkpoint[key] = snapshot_counts["group_receipts"]
                reopen_by_checkpoint[key], semantic = _reopen_samples(
                    rig, owner, mandate_id, path, snapshot_counts, event_count)
                # Replay the oldest and newest accepted briefings. Each call verifies
                # the full history, then reconstructs the chosen receipt at its time.
                targets = [("earliest", receipts[0]), ("latest", receipts[-1])]
                samples = []
                by_position = {"earliest": [], "latest": []}
                for position, (receipt_id, expected_content) in targets:
                    for _ in range(4):
                        started = time.perf_counter_ns()
                        replay = semantic.replay_historical(receipt_id)
                        elapsed = (time.perf_counter_ns() - started) / 1_000_000
                        samples.append(elapsed)
                        by_position[position].append(elapsed)
                        assert replay.status is HistoricalReplayStatus.HISTORICAL_ONLY
                        assert replay.verified and not replay.authority_eligible
                        assert replay.briefing_content == expected_content
                replay_by_checkpoint[key] = samples
                replay_positions[key] = by_position

        elapsed_campaign = time.perf_counter() - campaign_started
        assert rig.gate.verify_store()
        case_counts = Counter(_effective_case(index, campaign_expiry)
                              for index in range(event_count))
        expected_outcomes = {
            "READY": case_counts["valid"],
            "GROUP_HOLD": case_counts["missing_role"] + case_counts["bad_signature"],
            "SEMANTIC_HOLD": (case_counts["contradictory_receiver"]
                              + case_counts["expired_at_acceptance"]
                              + case_counts["policy_expired_during_campaign"]),
            "DENY": case_counts["revoked"],
        }
        expected_failures = {case: case_counts[case] for case in (
            "missing_role", "contradictory_receiver", "expired_at_acceptance", "bad_signature",
            "policy_expired_during_campaign") if case_counts[case]}
        assert outcomes == expected_outcomes
        assert failure_types == expected_failures
        assert sum(outcomes.values()) == event_count
        assert outcomes["READY"] > 0 and outcomes["DENY"] > 0
        actual_counts = rig.gate.counts()
        committed_groups = actual_counts["group_receipts"]
        assert committed_groups == outcomes["READY"] + outcomes["DENY"]
        assert actual_counts["success_receipts"] == outcomes["READY"]
        assert actual_counts["history"] == committed_groups

        all_reopens = [sample for batch in reopen_by_checkpoint.values() for sample in batch]
        all_replays = [sample for batch in replay_by_checkpoint.values() for sample in batch]
        checkpoint_summary = {}
        for key in sorted(reopen_by_checkpoint, key=int):
            checkpoint_event_count = int(key)
            checkpoint_summary[key] = {
                "attempted_events": checkpoint_event_count,
                "committed_group_receipts": committed_by_checkpoint[key],
                "reopen": _summary(reopen_by_checkpoint[key]),
                "full_history_replay": _summary(replay_by_checkpoint[key]),
                "earliest_replay": _summary(replay_positions[key]["earliest"]),
                "latest_replay": _summary(replay_positions[key]["latest"]),
            }
        first_checkpoint = min(checkpoint_summary, key=int)
        last_checkpoint = max(checkpoint_summary, key=int)
        early = checkpoint_summary[first_checkpoint]["full_history_replay"]["p50_ms"]
        late = checkpoint_summary[last_checkpoint]["full_history_replay"]["p50_ms"]
        growth_ratio = None if not early else round(late / early, 3)
        report = {
            "fixture": "synthetic-paper-only",
            "attempted_events": event_count,
            "campaign_mandate_expiry": stamp(campaign_expiry),
            "committed_group_receipts": committed_groups,
            "success_receipts": actual_counts["success_receipts"],
            "outcomes": outcomes,
            "case_counts": dict(sorted(case_counts.items())),
            "failure_types": failure_types,
            "sample_counts": {
                "acceptance": len(acceptance_samples),
                "reopen": len(all_reopens),
                "historical_replay": len(all_replays),
            },
            "latency_ms": {
                "acceptance_all": _summary(acceptance_samples),
                "acceptance_by_case": {key: _summary(value)
                                        for key, value in sorted(acceptance_by_case.items())},
                "reopen": _summary(all_reopens),
                "full_history_replay": _summary(all_replays),
                "by_history_checkpoint": checkpoint_summary,
                "replay_p50_late_over_early_ratio": growth_ratio,
                "terminal_earliest_replay": _summary(replay_positions[last_checkpoint]["earliest"]),
                "terminal_latest_replay": _summary(replay_positions[last_checkpoint]["latest"]),
            },
            "elapsed_s": round(elapsed_campaign, 3),
            "hardware_local": {
                "platform": platform.platform(),
                "machine": platform.machine(),
                "processor": platform.processor() or "unspecified by host",
                "python": sys.version.split()[0],
                "sqlite": sqlite3.sqlite_version,
            },
        }
        rig.gate.close()
        return report


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--events", type=int, default=48, help="synthetic attempts (12..192)")
    args = parser.parse_args()
    print(json.dumps(run_campaign(args.events), sort_keys=True))


if __name__ == "__main__":
    main()
