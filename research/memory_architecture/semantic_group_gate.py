"""One offline paper scenario joining anchored group evidence to real Python semantics.

This research-only adapter consumes artifacts only from a prepared, independently
anchored source group. It calls the existing Mandate verifier and snapshot/briefing
validators; it adds no production authentication or receiver proof.
"""
from __future__ import annotations

import hashlib
import base64
import json
from dataclasses import dataclass
from datetime import datetime, timezone
from enum import Enum
from typing import Any

from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from authority_memory import (
    BriefingPreflight,
    BriefingStatus,
    CoverageStatus,
    DutySnapshot,
    OpenDuty,
    PolicyRevisionLink,
    PolicySourceSnapshot,
    PolicyVerifier,
    ProjectionStatus,
    ReceiverOrder,
    ReceiverSnapshot,
    RevocationSnapshot,
    SignedMandateRecord,
    SnapshotCoverage,
    SourceScopeAssertion,
    TransactionWatermark,
    scope_assertion_matches,
    validate_authoritative_snapshot_content,
)
from orderguard_guard import gate as policy_gate
from trusted_adapter_sim import ActionRequest
from source_group_gate import (
    GENESIS,
    GroupAttempt,
    GroupDecision,
    GroupHoldError,
    GroupMember,
    SEMANTIC_BRIEFING_PROTOCOL,
    SyntheticSourceGroupGate,
    _ValidatedGroup,
    _decode_members,
    canonical_json,
)


SEMANTIC_REVISION = "synthetic-paper-semantics-v1"
_SCOPE_FIELDS = {"scope_version", "source_name", "source_id", "account_scope",
                 "action_identity_sha256", "scope_sha256", "origin"}


class SemanticStatus(str, Enum):
    READY = "READY"
    HOLD = "HOLD"
    UNAVAILABLE = "UNAVAILABLE"
    DENY = "DENY"


class HistoricalReplayStatus(str, Enum):
    HISTORICAL_ONLY = "HISTORICAL_ONLY"
    UNAVAILABLE = "UNAVAILABLE"


@dataclass(frozen=True)
class SemanticDecision:
    status: SemanticStatus
    reason: str
    briefing_content: bytes | None
    group_decision: GroupDecision | None
    mandate_id: str | None = None

    @property
    def success_receipt_id(self) -> str | None:
        return self.group_decision.success_receipt_id if self.group_decision else None


@dataclass(frozen=True)
class HistoricalSemanticReplay:
    status: HistoricalReplayStatus
    verified: bool
    reason: str
    receipt_id: str
    acceptance_time: int | None
    verifier_profile_sha256: str | None
    briefing_content: bytes | None
    authority_eligible: bool = False


class SyntheticPaperSemanticGate:
    """Verify anchored source bytes before a group success receipt can be written."""

    def __init__(self, group_gate: SyntheticSourceGroupGate, *,
                 owner_public_key: Ed25519PublicKey, policy_verifier: PolicyVerifier,
                 expected_account_scope: str, expected_mandate_id: str,
                 action_description: str, tokenizer, tokenizer_id: str,
                 tokenizer_version: str, max_tokens: int,
                 max_snapshot_age_s: int = 30,
                 revision: str = SEMANTIC_REVISION):
        if not isinstance(group_gate, SyntheticSourceGroupGate):
            raise ValueError("an anchored synthetic group gate must be pinned")
        if not isinstance(owner_public_key, Ed25519PublicKey):
            raise ValueError("owner public key must be explicitly pinned Ed25519")
        verifier_root = policy_verifier.config.pinned_root if isinstance(policy_verifier, PolicyVerifier) else None
        if verifier_root is None or _raw_public_key(verifier_root) != _raw_public_key(owner_public_key):
            raise ValueError("Python PolicyVerifier root must match the separately pinned owner principal")
        owner_principal = _principal(owner_public_key)
        source_principals = {key for binding in group_gate.config.sources
                             for key in (binding.principal, binding.anchor_principal)}
        if owner_principal in source_principals:
            raise ValueError("owner principal must be separate from all source and witness principals")
        if expected_account_scope != group_gate.config.account_id:
            raise ValueError("expected account scope must equal the independently pinned group account")
        by_role = {source.role: source for source in group_gate.config.sources}
        if (policy_verifier.config.policy_source_id != by_role["policy"].source_id
                or policy_verifier.config.revocation_source_id != by_role["revocation"].source_id):
            raise ValueError("Python policy and revocation sources must match the anchored group roles")
        if (not isinstance(expected_mandate_id, str) or len(expected_mandate_id) != 16
                or any(ch not in "0123456789abcdef" for ch in expected_mandate_id)):
            raise ValueError("expected active mandate identity must be a pinned 16-digit lowercase ID")
        if not isinstance(action_description, str) or not action_description.strip():
            raise ValueError("one synthetic action description must be pinned")
        if not isinstance(revision, str) or not revision.strip():
            raise ValueError("semantic verifier revision must be explicit")
        if (not isinstance(tokenizer_id, str) or not tokenizer_id.strip()
                or not isinstance(tokenizer_version, str) or not tokenizer_version.strip()):
            raise ValueError("deterministic tokenizer identity and version must be explicit")
        if type(max_snapshot_age_s) is not int or max_snapshot_age_s < 1:
            raise ValueError("max_snapshot_age_s must be positive")
        self.group_gate = group_gate
        self.owner_public_key = owner_public_key
        self.policy_verifier = policy_verifier
        self.expected_account_scope = expected_account_scope
        self.expected_mandate_id = expected_mandate_id
        self.action_description = action_description
        self.tokenizer = tokenizer
        self.tokenizer_id = tokenizer_id
        self.tokenizer_version = tokenizer_version
        self.max_tokens = max_tokens
        self.max_snapshot_age_s = max_snapshot_age_s
        self.revision = revision
        self._semantic_commit_capability = group_gate._semantic_commit_seal
        self.profile_bytes = canonical_json(self._profile())
        self.profile_sha256 = group_gate.pin_semantic_profile(self.profile_bytes)

    def _profile(self) -> dict[str, Any]:
        config = self.policy_verifier.config
        tokenizer_type = ("none" if self.tokenizer is None else
                          f"{type(self.tokenizer).__module__}.{type(self.tokenizer).__qualname__}")
        group_profile_sha = hashlib.sha256(canonical_json(self.group_gate._profile())).hexdigest()
        return {
            "protocol": "og-memory-synthetic-paper-semantic-profile-v2",
            "group_profile_sha256": group_profile_sha,
            "owner_principal": _principal(self.owner_public_key),
            "account_scope": self.expected_account_scope,
            "expected_mandate_id": self.expected_mandate_id,
            "action_description": self.action_description,
            "semantic_revision": self.revision,
            "policy_verifier": {
                "policy_source_id": config.policy_source_id,
                "revocation_source_id": config.revocation_source_id,
                "root_principal": _principal(config.pinned_root),
                "revision": config.revision,
                "observed_at": config.observed_at,
                "max_config_age_s": config.max_config_age_s,
                "max_revocation_age_s": config.max_revocation_age_s,
                "max_policy_source_age_s": config.max_policy_source_age_s,
            },
            "briefing_preflight": {
                "protocol": "operative-memory-brief-v1",
                "tokenizer_id": self.tokenizer_id,
                "tokenizer_version": self.tokenizer_version,
                "tokenizer_implementation": tokenizer_type,
                "max_tokens": self.max_tokens,
                "max_snapshot_age_s": self.max_snapshot_age_s,
            },
        }

    def accept(self, attempt: GroupAttempt, members: dict[str, GroupMember]) -> SemanticDecision:
        try:
            candidate = self.group_gate.prepare_group(attempt, members)
        except GroupHoldError as exc:
            return SemanticDecision(SemanticStatus.UNAVAILABLE, f"group evidence held: {exc.code}", None, None)
        if candidate.status == "DENY":
            try:
                decision = self.group_gate.record_denial(candidate)
            except GroupHoldError as exc:
                return SemanticDecision(SemanticStatus.UNAVAILABLE,
                                        f"durable group denial failed closed: {exc.code}", None, None)
            return SemanticDecision(SemanticStatus.DENY, "independent revocation source denies the group",
                                   None, decision)
        rendered = self._evaluate_candidate(candidate, candidate.accepted_at)
        if rendered.status is not SemanticStatus.READY or rendered.briefing_content is None:
            return rendered
        try:
            committed = self.group_gate.commit_semantic(
                candidate, rendered.briefing_content, self.revision,
                self.profile_sha256, candidate.accepted_at,
                capability=self._semantic_commit_capability)
            return SemanticDecision(SemanticStatus.READY, rendered.reason,
                                   rendered.briefing_content, committed, rendered.mandate_id)
        except GroupHoldError as exc:
            return SemanticDecision(SemanticStatus.UNAVAILABLE,
                                    f"group commit failed closed: {exc.code}", None, None)

    def _evaluate_candidate(self, candidate: _ValidatedGroup,
                            acceptance_time: int) -> SemanticDecision:
        try:
            if candidate.status != "READY":
                raise _SemanticProblem("group_not_ready", "historical source group is not unrevoked READY")
            now = datetime.fromtimestamp(acceptance_time, timezone.utc).isoformat().replace("+00:00", "Z")
            artifacts = {role: candidate.members[role].artifact
                         for role in ("policy", "revocation", "duties", "receiver")}
            request = ActionRequest(candidate.attempt["request_id"],
                                    self.expected_account_scope, self.action_description)
            if request.identity_sha256 != candidate.attempt["action_identity_sha256"]:
                raise _SemanticProblem("action_identity_mismatch", "attempt action differs from pinned paper scenario")
            policy_source, revocation, duties, receiver = self._parse_artifacts(artifacts)
            if not self._scopes_match(candidate, policy_source, revocation, duties, receiver):
                raise _SemanticProblem("scope_mismatch", "mandatory artifact scope differs from account/action")
            self._check_revocation_overlay(artifacts["revocation"], revocation)
            policy_source = PolicySourceSnapshot(
                policy_source.source_id, policy_source.watermark, policy_source.observed_at,
                policy_source.mandates, policy_source.links, revocation, policy_source.scope)
            authority = self.policy_verifier.project(policy_source, now)
            if authority.status is not ProjectionStatus.VERIFIED or len(authority.policies) != 1:
                raise _SemanticProblem("policy_unavailable", authority.reason)
            active = authority.policies[0]
            if active.mandate_id != self.expected_mandate_id:
                raise _SemanticProblem("active_policy_mismatch", "verified active policy identity differs from fixture pin")
            content_error = validate_authoritative_snapshot_content(duties, receiver)
            if content_error:
                raise _SemanticProblem("snapshot_incoherent", content_error)
            preflight = self._preflight(candidate, authority, duties, receiver, request, now)
            if preflight.status is not BriefingStatus.READY:
                status = (SemanticStatus.HOLD if preflight.status is BriefingStatus.HOLD
                          else SemanticStatus.UNAVAILABLE)
                return SemanticDecision(status, f"briefing preflight: {preflight.reason}", None, None)
            return SemanticDecision(SemanticStatus.READY, "all anchored artifacts passed synthetic semantics",
                                   preflight.content.encode("utf-8"), None, active.mandate_id)
        except _SemanticProblem as exc:
            return SemanticDecision(SemanticStatus.UNAVAILABLE, f"semantic check {exc.code}: {exc.detail}",
                                   None, None)
        except (ValueError, KeyError, TypeError, OverflowError) as exc:
            return SemanticDecision(SemanticStatus.UNAVAILABLE,
                                    f"mandatory artifact is unparseable: {type(exc).__name__}", None, None)

    def replay_historical(self, receipt_id: str) -> HistoricalSemanticReplay:
        """Re-evaluate a stored semantic receipt at its original time, with no authority result."""
        if not isinstance(receipt_id, str) or not receipt_id.strip():
            return self._historical_unavailable(receipt_id if isinstance(receipt_id, str) else "",
                                                "receipt ID is missing")
        try:
            self.group_gate.verify_store()
            row = self.group_gate.db.execute(
                "SELECT payload_json,status FROM group_receipts WHERE receipt_id=?", (receipt_id,)
            ).fetchone()
            if row is None:
                return self._historical_unavailable(receipt_id, "stored group receipt was not found")
            body = _parse_object(row["payload_json"].encode("utf-8"), "stored semantic group receipt")
            if row["status"] != "READY" or body.get("briefing_kind") != "semantic":
                return self._historical_unavailable(receipt_id,
                                                    "receipt is not an authenticated semantic READY record")
            acceptance_time = body.get("accepted_at")
            if type(acceptance_time) is not int:
                return self._historical_unavailable(receipt_id, "stored acceptance time is invalid")
            semantic_bytes = _decode_base64(body.get("briefing_b64"), "stored semantic briefing")
            semantic = _parse_object(semantic_bytes, "stored semantic briefing")
            expected_fields = {"protocol", "semantic_revision", "semantic_profile_sha256",
                               "acceptance_time", "group_vector_sha256",
                               "preflight_content_sha256", "preflight_content_b64"}
            if set(semantic) != expected_fields:
                return self._historical_unavailable(receipt_id, "stored semantic briefing shape is incomplete")
            profile = self.group_gate.pinned_semantic_profile()
            if profile is None or profile[1] != self.profile_sha256:
                return self._historical_unavailable(receipt_id, "pinned semantic verifier profile is unavailable")
            if (semantic["protocol"] != SEMANTIC_BRIEFING_PROTOCOL
                    or semantic["semantic_profile_sha256"] != self.profile_sha256
                    or semantic["semantic_revision"] != self.revision
                    or semantic["acceptance_time"] != acceptance_time):
                return self._historical_unavailable(receipt_id, "stored briefing verifier profile or acceptance time differs")
            stored_content = _decode_base64(semantic["preflight_content_b64"], "stored preflight content")
            if semantic["preflight_content_sha256"] != hashlib.sha256(stored_content).hexdigest():
                return self._historical_unavailable(receipt_id, "stored preflight digest is invalid")
            members = _decode_members(body.get("members"))
            candidate = self.group_gate._validate_group(
                body.get("attempt"), members, accepted_at=acceptance_time)
            if (candidate.status != "READY"
                    or semantic["group_vector_sha256"] != candidate.vector_sha256
                    or body.get("vector_sha256") != candidate.vector_sha256):
                return self._historical_unavailable(receipt_id, "stored group evidence does not reproduce its vector")
            rendered = self._evaluate_candidate(candidate, acceptance_time)
            if rendered.status is not SemanticStatus.READY or rendered.briefing_content is None:
                return self._historical_unavailable(receipt_id,
                                                    f"historical semantics did not verify: {rendered.reason}")
            if rendered.briefing_content != stored_content:
                return self._historical_unavailable(receipt_id, "reconstructed briefing bytes differ from stored bytes")
            return HistoricalSemanticReplay(
                HistoricalReplayStatus.HISTORICAL_ONLY, True,
                "semantic receipt reverified at its original acceptance time; no authority conveyed",
                receipt_id, acceptance_time, self.profile_sha256, stored_content, False)
        except (GroupHoldError, ValueError, KeyError, TypeError, OverflowError) as exc:
            return self._historical_unavailable(receipt_id,
                                                f"stored semantic receipt failed verification: {type(exc).__name__}")

    @staticmethod
    def _historical_unavailable(receipt_id: str, reason: str) -> HistoricalSemanticReplay:
        return HistoricalSemanticReplay(HistoricalReplayStatus.UNAVAILABLE, False, reason,
                                        receipt_id, None, None, None, False)

    def _preflight(self, candidate, authority, duties, receiver, request, now):
        sources = {binding.role: binding.source_id for binding in self.group_gate.config.sources}
        preflight = BriefingPreflight(
            tokenizer=self.tokenizer,
            max_tokens=self.max_tokens,
            expected_verifier_revision=self.policy_verifier.config.revision,
            expected_policy_source=sources["policy"],
            expected_revocation_source=sources["revocation"],
            expected_duty_source=sources["duties"],
            expected_receiver_source=sources["receiver"],
            expected_account_scope=self.expected_account_scope,
            expected_action_identity_sha256=candidate.attempt["action_identity_sha256"],
            max_snapshot_age_s=self.max_snapshot_age_s,
        )
        return preflight.render(
            authority=authority,
            duties=duties,
            receiver=receiver,
            owner_chat=(),
            action=request.briefing_binding(),
            account_scope=self.expected_account_scope,
            action_identity_sha256=candidate.attempt["action_identity_sha256"],
            now=now,
            transaction_watermark=TransactionWatermark(0, "semantic-genesis", GENESIS),
        )

    def _parse_artifacts(self, artifacts):
        policy = _parse_object(artifacts["policy"], "policy artifact")
        expected_policy = {"source_id", "watermark", "observed_at", "scope", "mandates", "links"}
        if set(policy) != expected_policy:
            raise ValueError("policy artifact fields differ from synthetic policy schema")
        if type(policy["watermark"]) is not int or policy["watermark"] < 0:
            raise ValueError("policy watermark is invalid")
        if not isinstance(policy["mandates"], list) or not isinstance(policy["links"], list):
            raise ValueError("policy mandate history or links are not lists")
        records = []
        for row in policy["mandates"]:
            if not isinstance(row, dict) or set(row) != {"event_id", "transaction_seq", "envelope"}:
                raise ValueError("policy history record is malformed")
            if not isinstance(row["event_id"], str) or type(row["transaction_seq"]) is not int:
                raise ValueError("policy history identity or sequence is malformed")
            if not isinstance(row["envelope"], dict):
                raise ValueError("signed mandate envelope is malformed")
            records.append(SignedMandateRecord.from_mapping(
                row["event_id"], row["transaction_seq"], row["envelope"]))
        links = []
        for row in policy["links"]:
            if not isinstance(row, dict) or set(row) != {
                    "previous_mandate_id", "new_mandate_id", "transaction_seq", "source_event_id"}:
                raise ValueError("policy revision link is malformed")
            links.append(PolicyRevisionLink(**row))
        policy_snapshot = PolicySourceSnapshot(
            policy["source_id"], policy["watermark"], _required_string(policy["observed_at"], "policy observed_at"),
            tuple(records), tuple(links), None, _scope_from_dict(policy["scope"]))

        rev = _parse_object(artifacts["revocation"], "revocation artifact")
        if set(rev) != {"status", "source_id", "watermark", "observed_at", "revoked_ids", "scope"}:
            raise ValueError("revocation artifact fields differ from synthetic revocation schema")
        if (not isinstance(rev["revoked_ids"], list)
                or not all(isinstance(item, str) and item.strip() for item in rev["revoked_ids"])
                or len(set(rev["revoked_ids"])) != len(rev["revoked_ids"])):
            raise ValueError("revocation ID set is malformed or duplicated")
        revocation = RevocationSnapshot(
            _required_string(rev["source_id"], "revocation source_id"),
            _required_string(rev["watermark"], "revocation watermark"),
            _required_string(rev["observed_at"], "revocation observed_at"),
            frozenset(rev["revoked_ids"]), _scope_from_dict(rev["scope"]))

        duties_data = _parse_object(artifacts["duties"], "duty artifact")
        if set(duties_data) != {"source_id", "watermark", "observed_at", "scope", "open_duties", "coverage"}:
            raise ValueError("duty artifact fields differ from synthetic snapshot schema")
        if not isinstance(duties_data["open_duties"], list):
            raise ValueError("open duties are not a list")
        duties = DutySnapshot(
            _required_string(duties_data["source_id"], "duty source_id"),
            _required_string(duties_data["watermark"], "duty watermark"),
            _required_string(duties_data["observed_at"], "duty observed_at"),
            tuple(OpenDuty(**row) for row in _strict_rows(
                duties_data["open_duties"], {"duty_id", "text", "due_at", "evidence_required"}, "duty")),
            _coverage_from_dict(duties_data["coverage"]), _scope_from_dict(duties_data["scope"]))

        receiver_data = _parse_object(artifacts["receiver"], "receiver artifact")
        if set(receiver_data) != {"source_id", "watermark", "observed_at", "scope", "orders", "coverage"}:
            raise ValueError("receiver artifact fields differ from synthetic snapshot schema")
        if not isinstance(receiver_data["orders"], list):
            raise ValueError("receiver orders are not a list")
        receiver = ReceiverSnapshot(
            _required_string(receiver_data["source_id"], "receiver source_id"),
            _required_string(receiver_data["watermark"], "receiver watermark"),
            _required_string(receiver_data["observed_at"], "receiver observed_at"),
            tuple(ReceiverOrder(**row) for row in _strict_rows(
                receiver_data["orders"], {"order_id", "status", "filled_quantity", "quantity"}, "receiver order")),
            _coverage_from_dict(receiver_data["coverage"]), _scope_from_dict(receiver_data["scope"]))
        return policy_snapshot, revocation, duties, receiver

    def _scopes_match(self, candidate, policy, revocation, duties, receiver) -> bool:
        sources = {binding.role: binding.source_id for binding in self.group_gate.config.sources}
        action = candidate.attempt["action_identity_sha256"]
        for assertion, source_name, source_id in (
            (policy.scope, "policy", sources["policy"]),
            (revocation.scope, "revocation", sources["revocation"]),
            (duties.scope, "duties", sources["duties"]),
            (receiver.scope, "receiver", sources["receiver"]),
        ):
            if not scope_assertion_matches(assertion, source_name=source_name, source_id=source_id,
                                           account_scope=self.expected_account_scope,
                                           action_identity_sha256=action):
                return False
        return all((policy.source_id == sources["policy"], revocation.source_id == sources["revocation"],
                    duties.source_id == sources["duties"], receiver.source_id == sources["receiver"]))

    def _check_revocation_overlay(self, raw_revocation: bytes, revocation: RevocationSnapshot) -> None:
        parsed = _parse_object(raw_revocation, "revocation artifact")
        expected = "revoked" if self.expected_mandate_id in revocation.revoked_ids else "active"
        if parsed["status"] != expected:
            raise _SemanticProblem("revocation_contradiction", "status disagrees with revoked mandate IDs")


class _SemanticProblem(ValueError):
    def __init__(self, code: str, detail: str):
        super().__init__(detail)
        self.code = code
        self.detail = detail


def _raw_public_key(key: Ed25519PublicKey) -> bytes:
    return key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)


def _principal(key: Ed25519PublicKey) -> str:
    return "ed25519:" + hashlib.sha256(_raw_public_key(key)).hexdigest()


def _parse_object(raw: bytes, label: str) -> dict[str, Any]:
    def unique(pairs):
        out = {}
        for key, value in pairs:
            if key in out:
                raise ValueError(f"{label} contains duplicate JSON keys")
            out[key] = value
        return out

    try:
        value = json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique,
                           parse_constant=lambda _: (_ for _ in ()).throw(ValueError("invalid constant")))
    except (UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as exc:
        raise ValueError(f"{label} is not parseable JSON") from exc
    if not isinstance(value, dict):
        raise ValueError(f"{label} must be a JSON object")
    encoded = json.dumps(value, sort_keys=True, separators=(",", ":"),
                         ensure_ascii=False, allow_nan=False).encode("utf-8")
    if encoded != raw:
        raise ValueError(f"{label} is not canonical JSON")
    return value


def _decode_base64(value: Any, label: str) -> bytes:
    if not isinstance(value, str):
        raise ValueError(f"{label} must be base64 text")
    try:
        decoded = base64.b64decode(value, validate=True)
    except (ValueError, base64.binascii.Error) as exc:
        raise ValueError(f"{label} is invalid base64") from exc
    if base64.b64encode(decoded).decode("ascii") != value:
        raise ValueError(f"{label} is not canonical base64")
    return decoded


def _required_string(value: Any, label: str) -> str:
    if not isinstance(value, str) or not value.strip() or value != value.strip():
        raise ValueError(f"{label} must be canonical nonblank text")
    return value


def _scope_from_dict(value: Any) -> SourceScopeAssertion:
    if not isinstance(value, dict) or set(value) != _SCOPE_FIELDS:
        raise ValueError("source scope assertion is missing or malformed")
    if value["scope_version"] != "synthetic-source-scope-v1":
        raise ValueError("source scope version is unsupported")
    return SourceScopeAssertion(value["source_name"], value["source_id"], value["account_scope"],
                                value["action_identity_sha256"], value["scope_sha256"], value["origin"])


def _coverage_from_dict(value: Any) -> SnapshotCoverage:
    if not isinstance(value, dict) or set(value) != {"source_id", "watermark", "status", "checkpoint_event_id"}:
        raise ValueError("snapshot completeness assertion is missing or malformed")
    return SnapshotCoverage(value["source_id"], value["watermark"],
                            CoverageStatus(value["status"]), value["checkpoint_event_id"])


def _strict_rows(rows: list[Any], keys: set[str], label: str) -> tuple[dict[str, Any], ...]:
    result = []
    for row in rows:
        if not isinstance(row, dict) or set(row) != keys:
            raise ValueError(f"{label} row is incomplete or has unknown fields")
        result.append(row)
    return tuple(result)
