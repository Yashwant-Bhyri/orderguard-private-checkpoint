"""Research-only draft of a trusted source adapter and compaction replay.

Nothing in this module authenticates a real duty or receiver service. Every
source record is a synthetic fixture injection. The policy record is checked
by the existing configured Python Mandate verifier; the adapter wrapper only
checks source identity, coverage assertions, payload integrity and freshness.
"""
from __future__ import annotations

import base64
import hashlib
import json
from dataclasses import dataclass, field
from enum import Enum
from typing import Any, Mapping

from authority_memory import (
    AuthorityProjection,
    BriefingPreflight,
    BriefingResult,
    BriefingStatus,
    CoverageStatus,
    DutySnapshot,
    MemoryPrototype,
    OpenDuty,
    PolicyRevisionLink,
    PolicySourceSnapshot,
    PolicyVerifier,
    ProjectionStatus,
    ReceiverOrder,
    ReceiverSnapshot,
    RevocationSnapshot,
    SignedMandateRecord,
    SourceScopeAssertion,
    SnapshotCoverage,
    TransactionWatermark,
    SCOPE_ASSERTION_ORIGIN,
    _fresh,
    _json_bytes,
    _sha,
    scope_assertion_matches,
    synthetic_scope_assertion,
    validate_authoritative_snapshot_content,
)


CONTRACT_VERSION = "synthetic-trusted-adapter-contract-v1"
BRIEFING_CAPTURE_VERSION = "observed-preflight-bytes-v1"
_ADAPTER_SEAL = object()
_RENDER_SEAL = object()
_READER_SEAL = object()


@dataclass(frozen=True)
class ActionRequest:
    """Immutable paper action identity bound into every rebuilt briefing."""

    request_id: str
    account_scope: str
    action: str

    def __post_init__(self):
        if not all(isinstance(v, str) and v.strip()
                   for v in (self.request_id, self.account_scope, self.action)):
            raise ValueError("request ID, account scope and action must be nonblank")

    @property
    def identity_sha256(self) -> str:
        return _sha(_json_bytes({
            "identity_version": "paper-action-identity-v1",
            "request_id": self.request_id,
            "account_scope": self.account_scope,
            "action": self.action,
        }))

    def briefing_binding(self) -> str:
        """Encode identity and action in the existing renderer's action field."""
        return _json_bytes({
            "identity_version": "paper-action-identity-v1",
            "request_id": self.request_id,
            "account_scope": self.account_scope,
            "action": self.action,
            "identity_sha256": self.identity_sha256,
        }).decode("utf-8")


@dataclass(frozen=True)
class SourceCheckpoint:
    source_name: str
    source_id: str
    watermark: str
    observed_at: str
    complete_through_watermark: bool
    checkpoint_event_id: str
    payload_sha256: str
    account_scope: str
    action_identity_sha256: str
    scope_sha256: str
    origin: str = "synthetic_fixture_injection"

    def as_dict(self) -> dict[str, Any]:
        return {
            "source_name": self.source_name,
            "source_id": self.source_id,
            "watermark": self.watermark,
            "observed_at": self.observed_at,
            "complete_through_watermark": self.complete_through_watermark,
            "checkpoint_event_id": self.checkpoint_event_id,
            "payload_sha256": self.payload_sha256,
            "account_scope": self.account_scope,
            "action_identity_sha256": self.action_identity_sha256,
            "scope_sha256": self.scope_sha256,
            "origin": self.origin,
        }


def _mandate_record_dict(record: SignedMandateRecord) -> dict[str, Any]:
    return {"event_id": record.event_id, "transaction_seq": record.transaction_seq,
            "envelope": record.envelope()}


def _policy_dict(source: PolicySourceSnapshot) -> dict[str, Any]:
    return {
        "source_id": source.source_id,
        "watermark": source.watermark,
        "observed_at": source.observed_at,
        "scope": source.scope.as_dict() if source.scope else None,
        "mandates": [_mandate_record_dict(row) for row in source.mandates],
        "links": [{"previous_mandate_id": row.previous_mandate_id,
                   "new_mandate_id": row.new_mandate_id,
                   "transaction_seq": row.transaction_seq,
                   "source_event_id": row.source_event_id} for row in source.links],
    }


def _revocation_dict(source: RevocationSnapshot) -> dict[str, Any]:
    return {"source_id": source.source_id, "watermark": source.watermark,
            "observed_at": source.observed_at, "revoked_ids": sorted(source.revoked_ids),
            "scope": source.scope.as_dict() if source.scope else None}


def _duty_dict(snapshot: DutySnapshot) -> dict[str, Any]:
    coverage = snapshot.coverage
    return {
        "source_id": snapshot.source_id,
        "watermark": snapshot.watermark,
        "observed_at": snapshot.observed_at,
        "scope": snapshot.scope.as_dict() if snapshot.scope else None,
        "open_duties": [{"duty_id": duty.duty_id, "text": duty.text,
                         "due_at": duty.due_at, "evidence_required": duty.evidence_required}
                        for duty in snapshot.open_duties],
        "coverage": None if coverage is None else {
            "source_id": coverage.source_id, "watermark": coverage.watermark,
            "status": coverage.status.value,
            "checkpoint_event_id": coverage.checkpoint_event_id,
        },
    }


def _receiver_dict(snapshot: ReceiverSnapshot) -> dict[str, Any]:
    coverage = snapshot.coverage
    return {
        "source_id": snapshot.source_id,
        "watermark": snapshot.watermark,
        "observed_at": snapshot.observed_at,
        "scope": snapshot.scope.as_dict() if snapshot.scope else None,
        "orders": [{"order_id": order.order_id, "status": order.status,
                    "filled_quantity": order.filled_quantity, "quantity": order.quantity}
                   for order in snapshot.orders],
        "coverage": None if coverage is None else {
            "source_id": coverage.source_id, "watermark": coverage.watermark,
            "status": coverage.status.value,
            "checkpoint_event_id": coverage.checkpoint_event_id,
        },
    }


@dataclass(frozen=True)
class SyntheticSourceInjection:
    request: ActionRequest
    policy: PolicySourceSnapshot
    duties: DutySnapshot | None
    receiver: ReceiverSnapshot | None
    checkpoints: tuple[SourceCheckpoint, ...]

    def to_dict(self) -> dict[str, Any]:
        revocation = self.policy.revocations
        return {
            "injection_version": "synthetic-account-frame-v1",
            "origin": "synthetic_fixture_injection",
            "request": {"request_id": self.request.request_id,
                        "account_scope": self.request.account_scope,
                        "action": self.request.action,
                        "identity_sha256": self.request.identity_sha256},
            "policy": _policy_dict(self.policy),
            "revocation": None if revocation is None else _revocation_dict(revocation),
            "duties": None if self.duties is None else _duty_dict(self.duties),
            "receiver": None if self.receiver is None else _receiver_dict(self.receiver),
            "checkpoints": [row.as_dict() for row in self.checkpoints],
        }

    @classmethod
    def from_dict(cls, data: Mapping[str, Any]) -> "SyntheticSourceInjection":
        if data.get("injection_version") != "synthetic-account-frame-v1":
            raise ValueError("unsupported synthetic input frame")
        request_data = data["request"]
        request = ActionRequest(request_data["request_id"], request_data["account_scope"],
                                request_data["action"])
        if request_data.get("identity_sha256") != request.identity_sha256:
            raise ValueError("persisted request identity digest does not match")
        policy_data = data["policy"]

        def scope_from_dict(item: Mapping[str, Any] | None) -> SourceScopeAssertion | None:
            if item is None:
                return None
            if item.get("scope_version") != "synthetic-source-scope-v1":
                raise ValueError("unsupported source-scope assertion version")
            return SourceScopeAssertion(
                item["source_name"], item["source_id"], item["account_scope"],
                item["action_identity_sha256"], item["scope_sha256"], item["origin"],
            )

        mandates = tuple(SignedMandateRecord.from_mapping(
            row["event_id"], row["transaction_seq"], row["envelope"]
        ) for row in policy_data["mandates"])
        links = tuple(PolicyRevisionLink(row["previous_mandate_id"], row["new_mandate_id"],
                                         row["transaction_seq"], row["source_event_id"])
                      for row in policy_data["links"])
        rev_data = data.get("revocation")
        revocation = None if rev_data is None else RevocationSnapshot(
            rev_data["source_id"], rev_data["watermark"], rev_data["observed_at"],
            frozenset(rev_data["revoked_ids"]), scope_from_dict(rev_data.get("scope")),
        )
        policy = PolicySourceSnapshot(
            policy_data["source_id"], policy_data["watermark"], policy_data["observed_at"],
            mandates, links, revocation, scope_from_dict(policy_data.get("scope")),
        )

        def snapshot_coverage(item: Mapping[str, Any] | None) -> SnapshotCoverage | None:
            if item is None:
                return None
            return SnapshotCoverage(item["source_id"], item["watermark"],
                                    CoverageStatus(item["status"]), item["checkpoint_event_id"])

        duty_data = data.get("duties")
        duties = None if duty_data is None else DutySnapshot(
            duty_data["source_id"], duty_data["watermark"], duty_data["observed_at"],
            tuple(OpenDuty(row["duty_id"], row["text"], row["due_at"], row["evidence_required"])
                  for row in duty_data["open_duties"]), snapshot_coverage(duty_data.get("coverage")),
            scope_from_dict(duty_data.get("scope")),
        )
        receiver_data = data.get("receiver")
        receiver = None if receiver_data is None else ReceiverSnapshot(
            receiver_data["source_id"], receiver_data["watermark"], receiver_data["observed_at"],
            tuple(ReceiverOrder(row["order_id"], row["status"], row["filled_quantity"], row["quantity"])
                  for row in receiver_data["orders"]), snapshot_coverage(receiver_data.get("coverage")),
            scope_from_dict(receiver_data.get("scope")),
        )
        checkpoints = tuple(SourceCheckpoint(**row) for row in data["checkpoints"])
        return cls(request, policy, duties, receiver, checkpoints)


def _snapshot_payload(injection: SyntheticSourceInjection, source_name: str):
    if source_name == "policy":
        body, source_id, watermark, observed = (
            _policy_dict(injection.policy), injection.policy.source_id,
            f"seq:{injection.policy.watermark}", injection.policy.observed_at,
        )
        scope = injection.policy.scope
    elif source_name == "revocation":
        rev = injection.policy.revocations
        if rev is None:
            raise ValueError("revocation source missing")
        body, source_id, watermark, observed = (
            _revocation_dict(rev), rev.source_id, rev.watermark, rev.observed_at,
        )
        scope = rev.scope
    elif source_name == "duties" and injection.duties is not None:
        snap = injection.duties
        body, source_id, watermark, observed = (_duty_dict(snap), snap.source_id,
                                                  snap.watermark, snap.observed_at)
        scope = snap.scope
    elif source_name == "receiver" and injection.receiver is not None:
        snap = injection.receiver
        body, source_id, watermark, observed = (_receiver_dict(snap), snap.source_id,
                                                  snap.watermark, snap.observed_at)
        scope = snap.scope
    else:
        raise ValueError(f"missing {source_name} snapshot")
    return source_id, str(watermark), observed, _sha(_json_bytes(body)), scope


def synthetic_injection(request: ActionRequest, policy: PolicySourceSnapshot,
                        duties: DutySnapshot | None,
                        receiver: ReceiverSnapshot | None) -> SyntheticSourceInjection:
    """Create clearly untrusted coverage assertions for deterministic fixtures."""
    partial = SyntheticSourceInjection(request, policy, duties, receiver, ())
    checkpoints: list[SourceCheckpoint] = []
    for name in ("policy", "revocation", "duties", "receiver"):
        try:
            source_id, watermark, observed_at, digest, scope = _snapshot_payload(partial, name)
        except ValueError:
            continue
        if name in {"duties", "receiver"}:
            snap = duties if name == "duties" else receiver
            assert snap is not None
            cov = snap.coverage
            complete = bool(cov and cov.status is CoverageStatus.COMPLETE
                            and cov.source_id == source_id and cov.watermark == watermark
                            and cov.checkpoint_event_id.strip())
            checkpoint_id = cov.checkpoint_event_id if cov else ""
        else:
            complete, checkpoint_id = True, f"synthetic-{name}-checkpoint-{watermark}"
        checkpoints.append(SourceCheckpoint(
            name, source_id, watermark, observed_at, complete, checkpoint_id, digest,
            scope.account_scope if scope else "",
            scope.action_identity_sha256 if scope else "",
            scope.scope_sha256 if scope else "",
        ))
    return SyntheticSourceInjection(request, policy, duties, receiver, tuple(checkpoints))


class AdapterStatus(str, Enum):
    ACCEPTED = "accepted_for_synthetic_replay"
    UNAVAILABLE = "hold_unavailable"


@dataclass(frozen=True)
class TrustedAdapterContractDraft:
    """Requirements a future authenticated adapter must satisfy.

    `SyntheticInjectedAdapter` implements only the shape and fail-closed checks.
    Its source checkpoint assertions are not authenticated credentials or proofs.
    """

    policy_source_id: str
    revocation_source_id: str
    duty_source_id: str
    receiver_source_id: str
    expected_account_scope: str
    expected_action_identity_sha256: str
    max_age_s: int = 30
    version: str = CONTRACT_VERSION

    def __post_init__(self):
        if self.version != CONTRACT_VERSION or self.max_age_s < 1:
            raise ValueError("invalid adapter contract version or freshness bound")
        if not all(isinstance(item, str) and item.strip() for item in (
            self.policy_source_id, self.revocation_source_id,
            self.duty_source_id, self.receiver_source_id, self.expected_account_scope,
        )):
            raise ValueError("expected source identities must be configured")
        if (self.expected_account_scope != self.expected_account_scope.strip()
                or not isinstance(self.expected_action_identity_sha256, str)
                or len(self.expected_action_identity_sha256) != 64
                or any(char not in "0123456789abcdef"
                       for char in self.expected_action_identity_sha256)):
            raise ValueError("expected account/action scope must be canonical and pinned")

    @property
    def contract_sha256(self) -> str:
        return _sha(_json_bytes({
            "contract_version": self.version,
            "policy_source_id": self.policy_source_id,
            "revocation_source_id": self.revocation_source_id,
            "duty_source_id": self.duty_source_id,
            "receiver_source_id": self.receiver_source_id,
            "expected_account_scope": self.expected_account_scope,
            "expected_action_identity_sha256": self.expected_action_identity_sha256,
            "max_age_s": self.max_age_s,
        }))


@dataclass(frozen=True)
class AcceptedSyntheticRead:
    request: ActionRequest
    authority: AuthorityProjection
    duties: DutySnapshot
    receiver: ReceiverSnapshot
    source_vector: tuple[SourceCheckpoint, ...]
    vector_sha256: str
    input_frame_sha256: str
    read_at: str
    adapter_contract_version: str
    adapter_contract_sha256: str
    _issuer_seal: object = field(repr=False, compare=False)

    def __post_init__(self):
        if self._issuer_seal is not _ADAPTER_SEAL:
            raise ValueError("accepted reads can only be issued by SyntheticInjectedAdapter")


@dataclass(frozen=True)
class AdapterReadResult:
    status: AdapterStatus
    read: AcceptedSyntheticRead | None
    reason: str


class SyntheticInjectedAdapter:
    """Synthetic contract exercise; never claim real adapter authentication."""

    def __init__(self, contract: TrustedAdapterContractDraft, verifier: PolicyVerifier):
        self.contract = contract
        self.verifier = verifier

    def read(self, injection: SyntheticSourceInjection, now: str) -> AdapterReadResult:
        def unavailable(reason: str) -> AdapterReadResult:
            return AdapterReadResult(AdapterStatus.UNAVAILABLE, None, reason)

        expected = {
            "policy": self.contract.policy_source_id,
            "revocation": self.contract.revocation_source_id,
            "duties": self.contract.duty_source_id,
            "receiver": self.contract.receiver_source_id,
        }
        found = {row.source_name: row for row in injection.checkpoints}
        if len(found) != len(expected) or len(injection.checkpoints) != len(expected) or set(found) != set(expected):
            return unavailable("one or more source checkpoints are missing")
        if (injection.request.account_scope != self.contract.expected_account_scope
                or injection.request.identity_sha256 != self.contract.expected_action_identity_sha256):
            return unavailable("request account or action identity differs from pinned adapter contract")
        vector: list[SourceCheckpoint] = []
        for name, source_id_expected in expected.items():
            checkpoint = found[name]
            try:
                source_id, watermark, observed_at, payload_sha, scope = _snapshot_payload(injection, name)
            except ValueError:
                return unavailable(f"{name} source snapshot is missing")
            if (not scope_assertion_matches(
                    scope, source_name=name, source_id=source_id,
                    account_scope=self.contract.expected_account_scope,
                    action_identity_sha256=self.contract.expected_action_identity_sha256)
                    or checkpoint.account_scope != scope.account_scope
                    or checkpoint.action_identity_sha256 != scope.action_identity_sha256
                    or checkpoint.scope_sha256 != scope.scope_sha256):
                return unavailable(f"{name} source scope is missing, mixed, or mismatched")
            if (checkpoint.origin != "synthetic_fixture_injection"
                    or not checkpoint.complete_through_watermark
                    or checkpoint.source_id != source_id_expected
                    or checkpoint.source_id != source_id
                    or checkpoint.watermark != watermark
                    or checkpoint.observed_at != observed_at
                    or checkpoint.payload_sha256 != payload_sha
                    or not checkpoint.checkpoint_event_id.strip()
                    or not _fresh(checkpoint.observed_at, now, self.contract.max_age_s)):
                return unavailable(f"{name} checkpoint is incomplete, inconsistent, or stale")
            vector.append(checkpoint)

        if injection.duties is None or injection.receiver is None:
            return unavailable("duty or receiver snapshot is missing")
        content_error = validate_authoritative_snapshot_content(injection.duties, injection.receiver)
        if content_error:
            return unavailable(f"authoritative snapshot content is incoherent: {content_error}")
        for snapshot, checkpoint in ((injection.duties, found["duties"]),
                                     (injection.receiver, found["receiver"])):
            coverage = snapshot.coverage
            if (coverage is None or coverage.status is not CoverageStatus.COMPLETE
                    or coverage.source_id != checkpoint.source_id
                    or coverage.watermark != checkpoint.watermark
                    or coverage.checkpoint_event_id != checkpoint.checkpoint_event_id):
                return unavailable("duty or receiver completeness assertion is inconsistent")

        authority = self.verifier.project(injection.policy, now)
        if authority.status is not ProjectionStatus.VERIFIED:
            return unavailable(f"configured policy verifier refused current authority: {authority.reason}")
        vector_tuple = tuple(vector)
        vector_digest = _sha(_json_bytes([row.as_dict() for row in vector_tuple]))
        frame_digest = _sha(_json_bytes(injection.to_dict()))
        accepted = AcceptedSyntheticRead(
            injection.request, authority, injection.duties, injection.receiver,
            vector_tuple, vector_digest, frame_digest, now,
            self.contract.version, self.contract.contract_sha256, _ADAPTER_SEAL,
        )
        return AdapterReadResult(AdapterStatus.ACCEPTED, accepted, "synthetic input contract satisfied")


@dataclass(frozen=True)
class RenderOnlyEvidence:
    request_id: str
    account_scope: str
    action_identity_sha256: str
    request_identity_sha256: str
    input_frame_sha256: str
    adapter_contract_sha256: str
    transaction_watermark: TransactionWatermark
    source_vector: tuple[SourceCheckpoint, ...]
    source_vector_sha256: str
    briefing_version: str
    briefing_sha256: str
    briefing_byte_length: int
    content_bytes: bytes = field(repr=False)
    reader_observed: bool = False
    _issuer_seal: object = field(default=None, repr=False, compare=False)

    def __post_init__(self):
        if self._issuer_seal is not _RENDER_SEAL or self.reader_observed:
            raise ValueError("preflight evidence is render-only until a reader observes it")


@dataclass(frozen=True)
class RenderAttempt:
    result: BriefingResult
    evidence: RenderOnlyEvidence | None


def render_preflight(preflight: BriefingPreflight, adapter_result: AdapterReadResult,
                     store: MemoryPrototype, now: str) -> RenderAttempt:
    if adapter_result.status is not AdapterStatus.ACCEPTED or adapter_result.read is None:
        return RenderAttempt(BriefingResult(
            BriefingStatus.UNAVAILABLE, adapter_result.reason,
            "HOLD: authoritative briefing unavailable; do not proceed.", None,
        ), None)
    read = adapter_result.read
    if read._issuer_seal is not _ADAPTER_SEAL:
        return RenderAttempt(BriefingResult(
            BriefingStatus.UNAVAILABLE, "adapter read seal invalid",
            "HOLD: authoritative briefing unavailable; do not proceed.", None,
        ), None)
    mark = store.watermark()
    result = preflight.render(
        authority=read.authority, duties=read.duties, receiver=read.receiver,
        owner_chat=(), action=read.request.briefing_binding(),
        account_scope=read.request.account_scope,
        action_identity_sha256=read.request.identity_sha256, now=now,
        transaction_watermark=mark,
    )
    if result.status is not BriefingStatus.READY:
        return RenderAttempt(result, None)
    raw = result.content.encode("utf-8")
    try:
        payload = json.loads(raw)
        version = payload["briefing_version"]
        binding = json.loads(payload["action"])
    except (ValueError, TypeError, KeyError):
        return RenderAttempt(BriefingResult(
            BriefingStatus.UNAVAILABLE, "preflight bytes lack a valid request/version binding",
            "HOLD: authoritative briefing unavailable; do not proceed.", None,
        ), None)
    if (version != "operative-memory-brief-v1"
            or binding.get("identity_sha256") != read.request.identity_sha256
            or binding.get("request_id") != read.request.request_id
            or binding.get("account_scope") != read.request.account_scope):
        return RenderAttempt(BriefingResult(
            BriefingStatus.UNAVAILABLE, "preflight bytes do not bind the requested action identity",
            "HOLD: authoritative briefing unavailable; do not proceed.", None,
        ), None)
    evidence = RenderOnlyEvidence(
        request_id=read.request.request_id,
        account_scope=read.request.account_scope,
        action_identity_sha256=read.request.identity_sha256,
        request_identity_sha256=read.request.identity_sha256,
        input_frame_sha256=read.input_frame_sha256,
        adapter_contract_sha256=read.adapter_contract_sha256,
        transaction_watermark=mark,
        source_vector=read.source_vector,
        source_vector_sha256=read.vector_sha256,
        briefing_version=version,
        briefing_sha256=_sha(raw),
        briefing_byte_length=len(raw),
        content_bytes=raw,
        reader_observed=False,
        _issuer_seal=_RENDER_SEAL,
    )
    return RenderAttempt(result, evidence)


@dataclass(frozen=True)
class ReaderReply:
    request_id: str
    mandate_id: str
    signed_policy_body: Mapping[str, Any]
    open_duty_ids: tuple[str, ...]
    receiver_orders: tuple[tuple[str, str, str, str], ...]


@dataclass(frozen=True)
class ReaderObservation:
    request_id: str
    account_scope: str
    action_identity_sha256: str
    request_identity_sha256: str
    input_frame_sha256: str
    adapter_contract_sha256: str
    reader_id: str
    briefing_version: str
    briefing_sha256: str
    briefing_byte_length: int
    passed_bytes_base64: str
    transaction_watermark: TransactionWatermark
    source_vector: tuple[SourceCheckpoint, ...]
    source_vector_sha256: str
    _issuer_seal: object = field(repr=False, compare=False)

    def __post_init__(self):
        if self._issuer_seal is not _READER_SEAL:
            raise ValueError("reader observation can only be issued by CaptureReader")


class CaptureReader:
    """Stateless deterministic reader: every call receives only the byte payload."""

    reader_id = "forgetful-capture-reader-v1"

    def receive(self, evidence: RenderOnlyEvidence) -> tuple[ReaderReply, ReaderObservation]:
        if evidence._issuer_seal is not _RENDER_SEAL or evidence.reader_observed:
            raise ValueError("reader requires unmodified render-only evidence")
        raw = bytes(evidence.content_bytes)
        if (_sha(raw) != evidence.briefing_sha256
                or len(raw) != evidence.briefing_byte_length):
            raise ValueError("preflight bytes changed before the reader received them")
        payload = json.loads(raw)
        binding = json.loads(payload["action"])
        if binding.get("identity_sha256") != evidence.request_identity_sha256:
            raise ValueError("reader payload action identity does not match evidence")
        policies = payload["authority_projection"]["policies"]
        if len(policies) != 1:
            raise ValueError("reader requires the single verified policy projection")
        row = policies[0]
        duties = payload["unresolved_duties"]["items"]
        orders = payload["receiver_lifecycle"]["orders"]
        reply = ReaderReply(
            binding["request_id"], row["mandate_id"], row["signed_body"],
            tuple(duty["duty_id"] for duty in duties),
            tuple((order["order_id"], order["status"], order["filled_quantity"], order["quantity"])
                  for order in orders),
        )
        observation = ReaderObservation(
            evidence.request_id, evidence.account_scope, evidence.action_identity_sha256,
            evidence.request_identity_sha256, evidence.input_frame_sha256,
            evidence.adapter_contract_sha256, self.reader_id,
            evidence.briefing_version, evidence.briefing_sha256, evidence.briefing_byte_length,
            base64.b64encode(raw).decode("ascii"), evidence.transaction_watermark,
            evidence.source_vector, evidence.source_vector_sha256, _READER_SEAL,
        )
        return reply, observation


def record_render_only(store: MemoryPrototype, evidence: RenderOnlyEvidence,
                       *, recorded_at: str, event_id: str) -> TransactionWatermark:
    """Record rendering separately; this event never says a reader saw the bytes."""
    if evidence._issuer_seal is not _RENDER_SEAL or evidence.reader_observed:
        raise ValueError("render-only record requires renderer-issued evidence")
    _validate_scoped_prefix(store, evidence)
    return store.append(event_id, recorded_at, "memory_briefing_render_only", {
        "evidence_version": BRIEFING_CAPTURE_VERSION,
        "delivery_observed": False,
        "request_id": evidence.request_id,
        "account_scope": evidence.account_scope,
        "action_identity_sha256": evidence.action_identity_sha256,
        "request_identity_sha256": evidence.request_identity_sha256,
        "input_frame_sha256": evidence.input_frame_sha256,
        "adapter_contract_sha256": evidence.adapter_contract_sha256,
        "transaction_watermark": _watermark_dict(evidence.transaction_watermark),
        "source_vector": [row.as_dict() for row in evidence.source_vector],
        "source_vector_sha256": evidence.source_vector_sha256,
        "briefing_version": evidence.briefing_version,
        "briefing_sha256": evidence.briefing_sha256,
        "briefing_byte_length": evidence.briefing_byte_length,
        "rendered_bytes_base64": base64.b64encode(evidence.content_bytes).decode("ascii"),
    })


def record_observed_delivery(store: MemoryPrototype, evidence: RenderOnlyEvidence,
                             observation: ReaderObservation, *, recorded_at: str,
                             event_id: str) -> TransactionWatermark:
    """Persist a delivery claim only when a capture reader observed identical bytes."""
    if (not isinstance(evidence, RenderOnlyEvidence)
            or not isinstance(observation, ReaderObservation)
            or evidence._issuer_seal is not _RENDER_SEAL
            or observation._issuer_seal is not _READER_SEAL):
        raise ValueError("delivery requires renderer evidence and a reader observation")
    _validate_scoped_prefix(store, evidence)
    raw_observed = base64.b64decode(observation.passed_bytes_base64, validate=True)
    if (observation.request_identity_sha256 != evidence.request_identity_sha256
            or observation.request_id != evidence.request_id
            or observation.account_scope != evidence.account_scope
            or observation.action_identity_sha256 != evidence.action_identity_sha256
            or observation.input_frame_sha256 != evidence.input_frame_sha256
            or observation.adapter_contract_sha256 != evidence.adapter_contract_sha256
            or observation.briefing_version != evidence.briefing_version
            or observation.briefing_sha256 != evidence.briefing_sha256
            or observation.briefing_byte_length != evidence.briefing_byte_length
            or raw_observed != evidence.content_bytes
            or _sha(raw_observed) != evidence.briefing_sha256
            or observation.source_vector != evidence.source_vector
            or observation.source_vector_sha256 != evidence.source_vector_sha256
            or observation.transaction_watermark != evidence.transaction_watermark):
        raise ValueError("reader observation does not match the exact preflight evidence")
    return store.append(event_id, recorded_at, "memory_briefing_delivery_observed", {
        "evidence_version": BRIEFING_CAPTURE_VERSION,
        "delivery_observed": True,
        "observation_method": "capture_reader_received_exact_bytes",
        "reader_id": observation.reader_id,
        "request_id": observation.request_id,
        "account_scope": observation.account_scope,
        "action_identity_sha256": observation.action_identity_sha256,
        "request_identity_sha256": observation.request_identity_sha256,
        "input_frame_sha256": observation.input_frame_sha256,
        "adapter_contract_sha256": observation.adapter_contract_sha256,
        "transaction_watermark": _watermark_dict(observation.transaction_watermark),
        "source_vector": [row.as_dict() for row in observation.source_vector],
        "source_vector_sha256": observation.source_vector_sha256,
        "briefing_version": observation.briefing_version,
        "briefing_sha256": observation.briefing_sha256,
        "briefing_byte_length": observation.briefing_byte_length,
        "passed_bytes_base64": observation.passed_bytes_base64,
    })


def _watermark_dict(mark: TransactionWatermark) -> dict[str, Any]:
    return {"seq": mark.seq, "transaction_id": mark.transaction_id, "log_hash": mark.log_hash}


def _validate_scoped_prefix(store: MemoryPrototype, evidence: RenderOnlyEvidence) -> None:
    """Require a valid local prefix and its persisted action + source frame.

    Genesis can still be used for an in-memory preflight, but cannot anchor a
    persisted render/delivery record: it contains no request or source frame.
    """
    mark = evidence.transaction_watermark
    if not store.verify_history():
        raise ValueError("receiving store history chain is invalid")
    if mark.seq == 0:
        raise ValueError("genesis watermark has no scoped stored request or source frame")
    try:
        if store.watermark(mark.seq) != mark:
            raise ValueError("referenced transaction watermark is not in the receiving store")
    except Exception as exc:
        if isinstance(exc, ValueError):
            raise
        raise ValueError("referenced transaction watermark is not in the receiving store") from exc

    request_found = False
    frame_found = False
    for _, kind, payload_json in store.db.execute(
        "SELECT seq,kind,payload_json FROM history WHERE seq<=? ORDER BY seq", (mark.seq,)
    ):
        try:
            payload = json.loads(payload_json)
        except (TypeError, ValueError):
            continue
        if (kind == "paper_action_request"
                and payload.get("request_id") == evidence.request_id
                and payload.get("account_scope") == evidence.account_scope
                and payload.get("identity_sha256") == evidence.request_identity_sha256):
            request_found = True
        elif kind == "synthetic_source_frame":
            frame = payload.get("frame", {})
            request = frame.get("request", {}) if isinstance(frame, dict) else {}
            if (request.get("request_id") == evidence.request_id
                    and request.get("account_scope") == evidence.account_scope
                    and request.get("identity_sha256") == evidence.request_identity_sha256
                    and payload.get("origin") == "synthetic_fixture_injection"
                    and _sha(_json_bytes(frame)) == evidence.input_frame_sha256):
                frame_found = True
    if not request_found or not frame_found:
        raise ValueError("referenced prefix lacks the matching persisted request and source frame")

