"""Offline synthetic all-required-sources group gate.

The gate joins four independently signed, ordered observations into one local
decision. It does not claim the sources were read atomically and is not a real
adapter, authority verifier, or production wire protocol.
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
import secrets
import sqlite3
from dataclasses import dataclass, field, replace
from pathlib import Path
from typing import Any, Callable, Mapping

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


ROLE_ORDER = ("policy", "revocation", "duties", "receiver")
GROUP_PROTOCOL = "og-memory-synthetic-source-group-v4"
MEMBER_PROTOCOL = "og-memory-synthetic-group-member-v1"
ANCHOR_PROTOCOL = "og-memory-synthetic-group-anchor-v1"
CHECKPOINT_PROTOCOL = "og-memory-synthetic-group-checkpoint-v1"
GROUP_RECEIPT_PROTOCOL = "og-memory-synthetic-group-observation-receipt-v4"
SUCCESS_RECEIPT_PROTOCOL = "og-memory-synthetic-group-success-receipt-v1"
BRIEFING_PROTOCOL = "og-memory-synthetic-group-briefing-v1"
SEMANTIC_BRIEFING_PROTOCOL = "og-memory-synthetic-paper-semantic-briefing-v2"
SCHEMA_VERSION = 4
GENESIS = "0" * 64
_MEMBER_DOMAIN = b"OrderGuard/SyntheticGroupMember/v1\0"
_ANCHOR_DOMAIN = b"OrderGuard/SyntheticGroupAnchor/v1\0"
_SHA256_RE = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)


class GroupHoldError(ValueError):
    """Fail-closed group rejection with a stable synthetic reason code."""

    def __init__(self, code: str, detail: str):
        super().__init__(detail)
        self.code = code
        self.detail = detail


def _fail(code: str, detail: str) -> None:
    raise GroupHoldError(code, detail)


def _sha(raw: bytes) -> str:
    return hashlib.sha256(raw).hexdigest()


def _validate_json(value: Any) -> None:
    if value is None or type(value) in (str, bool, int):
        return
    if isinstance(value, list):
        for item in value:
            _validate_json(item)
        return
    if isinstance(value, dict):
        if any(not isinstance(key, str) for key in value):
            raise ValueError("synthetic codec requires string keys")
        for item in value.values():
            _validate_json(item)
        return
    raise ValueError("synthetic codec rejects floats and non-JSON values")


def canonical_json(value: Any) -> bytes:
    _validate_json(value)
    return json.dumps(value, sort_keys=True, separators=(",", ":"),
                      ensure_ascii=False, allow_nan=False).encode("utf-8")


def _parse_object(raw: bytes, label: str) -> dict[str, Any]:
    def unique(pairs):
        result = {}
        for key, value in pairs:
            if key in result:
                raise ValueError("duplicate object key")
            result[key] = value
        return result

    try:
        obj = json.loads(raw.decode("utf-8", "strict"), object_pairs_hook=unique,
                         parse_constant=lambda _: (_ for _ in ()).throw(ValueError("invalid number")))
        if not isinstance(obj, dict) or canonical_json(obj) != raw:
            raise ValueError("noncanonical object")
        return obj
    except (UnicodeDecodeError, json.JSONDecodeError, ValueError, TypeError) as exc:
        _fail("invalid_payload", f"{label} is not canonical synthetic JSON: {exc}")


def _public_bytes(key: Ed25519PublicKey) -> bytes:
    return key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)


def principal_id(key: Ed25519PublicKey) -> str:
    return "ed25519:" + _sha(_public_bytes(key))


def checkpoint_head(role: str, account_id: str, source_id: str, principal: str,
                    epoch: str, seq: int, prev_head: str, artifact_sha256: str) -> str:
    return _sha(canonical_json({
        "protocol": CHECKPOINT_PROTOCOL,
        "role": role,
        "account_id": account_id,
        "source_id": source_id,
        "principal_id": principal,
        "epoch": epoch,
        "seq": seq,
        "prev_head": prev_head,
        "artifact_sha256": artifact_sha256,
    }))


@dataclass(frozen=True)
class GroupSourceBinding:
    role: str
    source_id: str
    public_key: Ed25519PublicKey
    epoch: str
    anchor_id: str
    anchor_public_key: Ed25519PublicKey
    max_observation_age_s: int = 30
    max_anchor_observation_age_s: int = 30

    def __post_init__(self):
        if self.role not in ROLE_ORDER:
            raise ValueError("source role is not in the fixed required role set")
        for name, value in (("source_id", self.source_id), ("epoch", self.epoch),
                            ("anchor_id", self.anchor_id)):
            if not isinstance(value, str) or not value.strip() or value != value.strip():
                raise ValueError(f"{name} must be canonical nonblank text")
        if not isinstance(self.public_key, Ed25519PublicKey):
            raise ValueError("source public key must be Ed25519")
        if not isinstance(self.anchor_public_key, Ed25519PublicKey):
            raise ValueError("anchor public key must be Ed25519")
        if self.principal == self.anchor_principal:
            raise ValueError("source and its anchor must be different principals")
        if type(self.max_observation_age_s) is not int or self.max_observation_age_s < 1:
            raise ValueError("max_observation_age_s must be positive")
        if type(self.max_anchor_observation_age_s) is not int or self.max_anchor_observation_age_s < 1:
            raise ValueError("max_anchor_observation_age_s must be positive")

    @property
    def principal(self) -> str:
        return principal_id(self.public_key)

    @property
    def anchor_principal(self) -> str:
        return principal_id(self.anchor_public_key)


@dataclass(frozen=True)
class GroupGateConfig:
    account_id: str
    sources: tuple[GroupSourceBinding, ...]
    max_attempt_lifetime_s: int = 60
    max_clock_skew_s: int = 2

    def __post_init__(self):
        if not isinstance(self.account_id, str) or not self.account_id.strip() or self.account_id != self.account_id.strip():
            raise ValueError("account_id must be canonical nonblank text")
        if tuple(source.role for source in self.sources) != ROLE_ORDER:
            raise ValueError("exactly policy, revocation, duties, receiver sources are required in order")
        if len({source.source_id for source in self.sources}) != len(ROLE_ORDER):
            raise ValueError("each required role must pin a distinct source id")
        principals = [principal for source in self.sources
                      for principal in (source.principal, source.anchor_principal)]
        if len(set(principals)) != 2 * len(ROLE_ORDER):
            raise ValueError("source and anchor keys must all be independent principals")
        if len({source.anchor_id for source in self.sources}) != len(ROLE_ORDER):
            raise ValueError("each required role must pin a distinct anchor id")
        if type(self.max_attempt_lifetime_s) is not int or self.max_attempt_lifetime_s < 1:
            raise ValueError("max_attempt_lifetime_s must be positive")
        if type(self.max_clock_skew_s) is not int or self.max_clock_skew_s < 0:
            raise ValueError("max_clock_skew_s must be nonnegative")


@dataclass(frozen=True)
class GroupAttempt:
    account_id: str
    request_id: str
    action_identity_sha256: str
    attempt_id: str
    nonce: str
    issued_at: int
    expires_at: int
    _issuer_seal: object = field(default=None, repr=False, compare=False)

    def as_dict(self) -> dict[str, Any]:
        return {
            "account_id": self.account_id,
            "request_id": self.request_id,
            "action_identity_sha256": self.action_identity_sha256,
            "attempt_id": self.attempt_id,
            "nonce": self.nonce,
            "issued_at": self.issued_at,
            "expires_at": self.expires_at,
        }


@dataclass(frozen=True)
class GroupSignedMessage:
    payload: bytes
    signature: bytes

    def as_dict(self) -> dict[str, str]:
        return {"payload_b64": base64.b64encode(self.payload).decode("ascii"),
                "signature_b64": base64.b64encode(self.signature).decode("ascii")}


@dataclass(frozen=True)
class GroupMember:
    artifact: bytes
    message: GroupSignedMessage
    anchor_message: GroupSignedMessage | None = None


@dataclass(frozen=True)
class GroupDecision:
    status: str
    observation_receipt_id: str
    success_receipt_id: str | None
    briefing: bytes | None = field(repr=False)
    checkpoint_vector: tuple[dict[str, Any], ...]
    vector_sha256: str
    observation_times: tuple[tuple[str, int, int, int, int], ...]
    idempotent_retry: bool = False


@dataclass(frozen=True)
class _ValidatedGroup:
    attempt: dict[str, Any]
    members: dict[str, GroupMember]
    payloads: dict[str, dict[str, Any]]
    anchor_payloads: dict[str, dict[str, Any]]
    observation_times: tuple[tuple[str, int, int, int, int], ...]
    vector: tuple[dict[str, Any], ...]
    vector_sha256: str
    evidence_sha256: str
    status: str
    briefing: bytes | None
    success_receipt_id: str | None
    briefing_kind: str
    accepted_at: int
    _issuer_seal: object = field(repr=False, compare=False)


class SyntheticSourceGroupGate:
    """Join and atomically record one exact four-source synthetic observation group."""

    def __init__(self, config: GroupGateConfig, path: str | Path = ":memory:",
                 clock: Callable[[], int] | None = None):
        self.config = config
        self.clock = clock or (lambda: __import__("time").time_ns() // 1_000_000_000)
        self._attempt_seal = object()
        self._candidate_seal = object()
        self._semantic_commit_seal = object()
        self.db = sqlite3.connect(str(path), isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        self.db.execute("PRAGMA synchronous=FULL")
        try:
            self._migrate()
            self._pin_profile()
        except Exception:
            self.db.close()
            raise

    def _migrate(self) -> None:
        version = self.db.execute("PRAGMA user_version").fetchone()[0]
        if version > SCHEMA_VERSION:
            raise RuntimeError("synthetic group store schema is newer than this gate")
        if version == 1:
            raise RuntimeError("synthetic group schema v1 lacks per-source anchor evidence; use a fresh isolated store")
        if version == 2:
            raise RuntimeError("synthetic group schema v2 lacks semantic receipt binding; use a fresh isolated store")
        if version == 3:
            raise RuntimeError("synthetic group schema v3 lacks immutable semantic replay profiles; use a fresh isolated store")
        if version == 0:
            self.db.executescript("""
                BEGIN IMMEDIATE;
                CREATE TABLE verifier_profile(
                  singleton_id INTEGER PRIMARY KEY CHECK(singleton_id=1), profile_json TEXT NOT NULL
                );
                CREATE TABLE source_heads(
                  role TEXT PRIMARY KEY, source_id TEXT NOT NULL, principal_id TEXT NOT NULL,
                  epoch TEXT NOT NULL, seq INTEGER NOT NULL, prev_head TEXT NOT NULL,
                  head_hash TEXT NOT NULL, artifact_sha256 TEXT NOT NULL
                );
                CREATE TABLE group_receipts(
                  receipt_id TEXT PRIMARY KEY, account_id TEXT NOT NULL, request_id TEXT NOT NULL,
                  attempt_id TEXT NOT NULL, nonce TEXT NOT NULL, status TEXT NOT NULL,
                  evidence_sha256 TEXT NOT NULL, payload_json TEXT NOT NULL, payload_sha256 TEXT NOT NULL,
                  history_seq INTEGER NOT NULL UNIQUE,
                  UNIQUE(account_id,attempt_id), UNIQUE(account_id,nonce)
                );
                CREATE TABLE success_receipts(
                  success_id TEXT PRIMARY KEY, group_receipt_id TEXT NOT NULL UNIQUE,
                  briefing_sha256 TEXT NOT NULL, briefing_b64 TEXT NOT NULL
                );
                CREATE TABLE semantic_verifier_profile(
                  singleton_id INTEGER PRIMARY KEY CHECK(singleton_id=1),
                  profile_json TEXT NOT NULL, profile_sha256 TEXT NOT NULL
                );
                CREATE TABLE history(
                  seq INTEGER PRIMARY KEY, event_id TEXT UNIQUE NOT NULL, kind TEXT NOT NULL,
                  payload_json TEXT NOT NULL, previous_hash TEXT NOT NULL, hash TEXT NOT NULL
                );
                CREATE TRIGGER verifier_profile_no_update BEFORE UPDATE ON verifier_profile
                BEGIN SELECT RAISE(ABORT,'profile is pinned'); END;
                CREATE TRIGGER verifier_profile_no_delete BEFORE DELETE ON verifier_profile
                BEGIN SELECT RAISE(ABORT,'profile is pinned'); END;
                CREATE TRIGGER group_receipts_no_update BEFORE UPDATE ON group_receipts
                BEGIN SELECT RAISE(ABORT,'group receipts are immutable'); END;
                CREATE TRIGGER group_receipts_no_delete BEFORE DELETE ON group_receipts
                BEGIN SELECT RAISE(ABORT,'group receipts are immutable'); END;
                CREATE TRIGGER success_receipts_no_update BEFORE UPDATE ON success_receipts
                BEGIN SELECT RAISE(ABORT,'success receipts are immutable'); END;
                CREATE TRIGGER success_receipts_no_delete BEFORE DELETE ON success_receipts
                BEGIN SELECT RAISE(ABORT,'success receipts are immutable'); END;
                CREATE TRIGGER semantic_verifier_profile_no_update BEFORE UPDATE ON semantic_verifier_profile
                BEGIN SELECT RAISE(ABORT,'semantic verifier profile is pinned'); END;
                CREATE TRIGGER semantic_verifier_profile_no_delete BEFORE DELETE ON semantic_verifier_profile
                BEGIN SELECT RAISE(ABORT,'semantic verifier profile is pinned'); END;
                CREATE TRIGGER history_no_update BEFORE UPDATE ON history
                BEGIN SELECT RAISE(ABORT,'history is append-only'); END;
                CREATE TRIGGER history_no_delete BEFORE DELETE ON history
                BEGIN SELECT RAISE(ABORT,'history is append-only'); END;
                PRAGMA user_version=4;
                COMMIT;
            """)

    def _profile(self) -> dict[str, Any]:
        return {
            "protocol": "og-memory-synthetic-source-group-profile-v4",
            "account_id": self.config.account_id,
            "roles": [{"role": s.role, "source_id": s.source_id, "principal_id": s.principal,
                       "epoch": s.epoch, "max_observation_age_s": s.max_observation_age_s,
                       "anchor_id": s.anchor_id, "anchor_principal_id": s.anchor_principal,
                       "max_anchor_observation_age_s": s.max_anchor_observation_age_s}
                      for s in self.config.sources],
            "max_attempt_lifetime_s": self.config.max_attempt_lifetime_s,
            "max_clock_skew_s": self.config.max_clock_skew_s,
        }

    def _pin_profile(self) -> None:
        encoded = canonical_json(self._profile()).decode("utf-8")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            row = self.db.execute("SELECT profile_json FROM verifier_profile WHERE singleton_id=1").fetchone()
            if row is None:
                self.db.execute("INSERT INTO verifier_profile(singleton_id,profile_json) VALUES(1,?)", (encoded,))
            elif row["profile_json"] != encoded:
                _fail("store_profile_mismatch", "group store is pinned to a different account/source profile")
            self.db.execute("COMMIT")
        except Exception:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise

    def pin_semantic_profile(self, profile_bytes: bytes) -> str:
        """Pin one immutable semantic verifier profile for this isolated store."""
        if not isinstance(profile_bytes, bytes):
            _fail("semantic_profile_invalid", "semantic verifier profile must be canonical JSON bytes")
        profile = _parse_object(profile_bytes, "semantic verifier profile")
        encoded = canonical_json(profile).decode("utf-8")
        if encoded.encode("utf-8") != profile_bytes:
            _fail("semantic_profile_invalid", "semantic verifier profile is not canonical")
        digest = _sha(profile_bytes)
        self.db.execute("BEGIN IMMEDIATE")
        try:
            row = self.db.execute(
                "SELECT profile_json,profile_sha256 FROM semantic_verifier_profile WHERE singleton_id=1"
            ).fetchone()
            if row is None:
                self.db.execute(
                    "INSERT INTO semantic_verifier_profile(singleton_id,profile_json,profile_sha256) VALUES(1,?,?)",
                    (encoded, digest),
                )
            elif row["profile_json"] != encoded or row["profile_sha256"] != digest:
                _fail("semantic_profile_mismatch", "store is pinned to a different semantic verifier profile")
            self.db.execute("COMMIT")
        except Exception:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise
        return digest

    def pinned_semantic_profile(self) -> tuple[dict[str, Any], str] | None:
        row = self.db.execute(
            "SELECT profile_json,profile_sha256 FROM semantic_verifier_profile WHERE singleton_id=1"
        ).fetchone()
        if row is None:
            return None
        raw = row["profile_json"].encode("utf-8")
        profile = _parse_object(raw, "pinned semantic verifier profile")
        if _sha(raw) != row["profile_sha256"]:
            _fail("semantic_profile_invalid", "pinned semantic verifier profile digest is invalid")
        return profile, row["profile_sha256"]

    def issue_attempt(self, request_id: str, action_identity_sha256: str, attempt_id: str, *,
                      ttl_s: int | None = None, nonce: str | None = None) -> GroupAttempt:
        now = self._now()
        ttl = self.config.max_attempt_lifetime_s if ttl_s is None else ttl_s
        if type(ttl) is not int or ttl < 1 or ttl > self.config.max_attempt_lifetime_s:
            raise ValueError("attempt lifetime exceeds pinned profile")
        for name, value in (("request_id", request_id), ("attempt_id", attempt_id)):
            if not isinstance(value, str) or not value.strip() or value != value.strip():
                raise ValueError(f"{name} must be canonical nonblank text")
        if not isinstance(action_identity_sha256, str) or not _SHA256_RE.fullmatch(action_identity_sha256):
            raise ValueError("action identity must be lowercase SHA-256")
        token = secrets.token_hex(32) if nonce is None else nonce
        if not isinstance(token, str) or not re.fullmatch(r"[0-9a-f]{64}", token, re.ASCII):
            raise ValueError("attempt nonce must be 256-bit lowercase hex")
        return GroupAttempt(self.config.account_id, request_id, action_identity_sha256,
                            attempt_id, token, now, now + ttl, self._attempt_seal)

    def accept(self, attempt: GroupAttempt, members: Mapping[str, GroupMember]) -> GroupDecision:
        validated = self.prepare_group(attempt, members)
        if validated.status == "DENY":
            return self._commit(validated, accepted_at=validated.accepted_at)
        group_only = replace(validated, status="GROUP_ONLY", briefing=None,
                             success_receipt_id=None,
                             briefing_kind="group-only-observation-v1")
        return self._commit(group_only, accepted_at=group_only.accepted_at)

    def prepare_group(self, attempt: GroupAttempt,
                      members: Mapping[str, GroupMember]) -> _ValidatedGroup:
        if not isinstance(attempt, GroupAttempt) or attempt._issuer_seal is not self._attempt_seal:
            _fail("invalid_attempt", "attempt was not issued by this gate instance")
        if not isinstance(members, Mapping):
            _fail("missing_roles", "members must map each required role to a signed artifact")
        now = self._now()
        return self._validate_group(attempt.as_dict(), members, accepted_at=now)

    def record_denial(self, candidate: _ValidatedGroup) -> GroupDecision:
        self._check_candidate(candidate)
        if candidate.status != "DENY":
            _fail("invalid_decision", "only a verified revocation denial can use this path")
        current = self._refresh_candidate(candidate)
        return self._commit(current, accepted_at=current.accepted_at)

    def commit_semantic(self, candidate: _ValidatedGroup, preflight_content: bytes,
                        semantic_revision: str, semantic_profile_sha256: str,
                        acceptance_time: int, *, capability: object) -> GroupDecision:
        self._check_candidate(candidate)
        if capability is not self._semantic_commit_seal:
            _fail("semantic_commit_unverified", "only the bound semantic verifier may mint semantic READY")
        if candidate.status != "READY":
            _fail("invalid_decision", "semantic READY requires an unrevoked verified source group")
        if not isinstance(preflight_content, bytes):
            _fail("invalid_briefing", "semantic preflight content must be exact UTF-8 JSON bytes")
        _parse_object(preflight_content, "semantic preflight content")
        if not isinstance(semantic_revision, str) or not semantic_revision.strip():
            _fail("invalid_briefing", "semantic verifier revision must be explicit")
        if not isinstance(semantic_profile_sha256, str) or not _SHA256_RE.fullmatch(semantic_profile_sha256):
            _fail("semantic_profile_invalid", "semantic verifier profile identity must be SHA-256")
        if type(acceptance_time) is not int or acceptance_time != candidate.accepted_at:
            _fail("semantic_acceptance_time_mismatch", "semantic evidence must use the exact prepared acceptance time")
        pinned = self.pinned_semantic_profile()
        if pinned is None or pinned[1] != semantic_profile_sha256:
            _fail("semantic_profile_mismatch", "semantic commit profile is not the immutable profile pinned in this store")
        current = self._refresh_candidate(candidate)
        if current.accepted_at != acceptance_time:
            _fail("semantic_acceptance_time_changed", "source evidence was refreshed at a different acceptance time")
        if current.status != "READY":
            _fail("revoked_during_semantic_check", "source group no longer admits a READY result")
        semantic_briefing = canonical_json({
            "protocol": SEMANTIC_BRIEFING_PROTOCOL,
            "semantic_revision": semantic_revision,
            "semantic_profile_sha256": semantic_profile_sha256,
            "acceptance_time": acceptance_time,
            "group_vector_sha256": current.vector_sha256,
            "preflight_content_sha256": _sha(preflight_content),
            "preflight_content_b64": base64.b64encode(preflight_content).decode("ascii"),
        })
        receipt_id = _group_receipt_id(self.config.account_id, current)
        success_id = _success_receipt_id(receipt_id, semantic_briefing)
        current = replace(current, briefing=semantic_briefing,
                          success_receipt_id=success_id, briefing_kind="semantic")
        return self._commit(current, accepted_at=current.accepted_at)

    def _check_candidate(self, candidate: _ValidatedGroup) -> None:
        if not isinstance(candidate, _ValidatedGroup) or candidate._issuer_seal is not self._candidate_seal:
            _fail("invalid_candidate", "group candidate was not verified by this gate instance")

    def _refresh_candidate(self, candidate: _ValidatedGroup) -> _ValidatedGroup:
        self._check_candidate(candidate)
        refreshed = self._validate_group(candidate.attempt, candidate.members, accepted_at=self._now())
        if (refreshed.evidence_sha256 != candidate.evidence_sha256
                or refreshed.vector_sha256 != candidate.vector_sha256):
            _fail("candidate_changed", "group evidence changed between prepare and commit")
        return refreshed

    def _now(self) -> int:
        value = self.clock()
        if type(value) is not int:
            raise ValueError("synthetic clock must return integer epoch seconds")
        return value

    def _validate_group(self, attempt: dict[str, Any], members: Mapping[str, GroupMember], *,
                        accepted_at: int) -> _ValidatedGroup:
        if set(members) != set(ROLE_ORDER):
            missing = sorted(set(ROLE_ORDER) - set(members))
            extra = sorted(set(members) - set(ROLE_ORDER))
            _fail("role_set_mismatch", f"required role set mismatch; missing={missing}, extra={extra}")
        akeys = {"account_id", "request_id", "action_identity_sha256", "attempt_id", "nonce", "issued_at", "expires_at"}
        if set(attempt) != akeys or attempt["account_id"] != self.config.account_id:
            _fail("scope_mismatch", "attempt account or shape differs from the pinned group")
        for name in ("request_id", "attempt_id"):
            if not isinstance(attempt[name], str) or not attempt[name].strip() or attempt[name] != attempt[name].strip():
                _fail("invalid_attempt", f"{name} is malformed")
        if (not isinstance(attempt["action_identity_sha256"], str)
                or not _SHA256_RE.fullmatch(attempt["action_identity_sha256"])
                or not isinstance(attempt["nonce"], str)
                or not re.fullmatch(r"[0-9a-f]{64}", attempt["nonce"], re.ASCII)):
            _fail("invalid_attempt", "attempt action identity or nonce is malformed")
        issued = _integer(attempt["issued_at"], "attempt issued_at")
        expires = _integer(attempt["expires_at"], "attempt expires_at")
        if expires <= issued or expires - issued > self.config.max_attempt_lifetime_s:
            _fail("attempt_lifetime", "attempt expiry exceeds the pinned profile")
        if not issued <= accepted_at < expires:
            _fail("attempt_stale", "group attempt is not fresh at acceptance")

        vector = []
        payloads: dict[str, dict[str, Any]] = {}
        anchor_payloads: dict[str, dict[str, Any]] = {}
        evidence_members = []
        observation_times = []
        previous_observed_at: int | None = None
        for ordinal, binding in enumerate(self.config.sources, start=1):
            member = members[binding.role]
            if not isinstance(member, GroupMember) or not isinstance(member.artifact, bytes):
                _fail("invalid_member", f"{binding.role} member envelope/artifact is invalid")
            msg = member.message
            if not isinstance(msg, GroupSignedMessage) or not isinstance(msg.payload, bytes) or not isinstance(msg.signature, bytes):
                _fail("invalid_member", f"{binding.role} signed member is malformed")
            if len(msg.signature) != 64:
                _fail("invalid_signature", f"{binding.role} signature length is invalid")
            try:
                binding.public_key.verify(msg.signature, _MEMBER_DOMAIN + msg.payload)
            except InvalidSignature:
                _fail("invalid_signature", f"{binding.role} signature does not match its pinned principal")
            payload = _parse_object(msg.payload, f"{binding.role} member")
            payload_keys = {"protocol", "role", "account_id", "source_id", "principal_id", "request_binding",
                            "checkpoint", "coverage", "artifact_sha256", "source_observation"}
            if set(payload) != payload_keys or payload.get("protocol") != MEMBER_PROTOCOL:
                _fail("unsupported_member", f"{binding.role} member shape or protocol is unsupported")
            if (payload["role"] != binding.role or payload["account_id"] != self.config.account_id
                    or payload["source_id"] != binding.source_id or payload["principal_id"] != binding.principal):
                _fail("scope_mismatch", f"{binding.role} member does not match pinned account/source/principal")
            if payload["request_binding"] != attempt:
                _fail("attempt_mismatch", f"{binding.role} member is bound to a different request/action/attempt")
            artifact_sha = _sha(member.artifact)
            if payload["artifact_sha256"] != artifact_sha:
                _fail("artifact_mismatch", f"{binding.role} signature does not bind exact artifact bytes")
            if payload["coverage"] != "complete":
                _fail("coverage_incomplete", f"{binding.role} source coverage is not complete")
            cp = payload["checkpoint"]
            if not isinstance(cp, dict) or set(cp) != {"epoch", "seq", "prev_head", "head_hash"}:
                _fail("checkpoint_invalid", f"{binding.role} checkpoint shape is invalid")
            if cp["epoch"] != binding.epoch:
                _fail("epoch_change", f"{binding.role} checkpoint epoch differs from pinned profile")
            seq = _integer(cp["seq"], f"{binding.role} checkpoint seq")
            if seq < 1:
                _fail("checkpoint_invalid", f"{binding.role} checkpoint sequence must be positive")
            for key in ("prev_head", "head_hash"):
                if not isinstance(cp[key], str) or not _SHA256_RE.fullmatch(cp[key]):
                    _fail("checkpoint_invalid", f"{binding.role} {key} is not lowercase SHA-256")
            expected_head = checkpoint_head(binding.role, self.config.account_id, binding.source_id,
                                            binding.principal, cp["epoch"], seq,
                                            cp["prev_head"], artifact_sha)
            if cp["head_hash"] != expected_head:
                _fail("checkpoint_hash_mismatch", f"{binding.role} head does not bind checkpoint and artifact")
            observation = payload["source_observation"]
            if (not isinstance(observation, dict)
                    or set(observation) != {"read_ordinal", "observed_at", "attested_at", "asserts_latest"}
                    or observation["asserts_latest"] is not True):
                _fail("observation_invalid", f"{binding.role} observation is incomplete or not latest")
            read_ordinal = _integer(observation["read_ordinal"], f"{binding.role} read_ordinal")
            if read_ordinal != ordinal:
                _fail("read_order_invalid", "source observations do not follow the configured role order")
            observed_at = _integer(observation["observed_at"], f"{binding.role} observed_at")
            attested_at = _integer(observation["attested_at"], f"{binding.role} attested_at")
            if not issued <= attested_at < expires or attested_at > accepted_at + self.config.max_clock_skew_s:
                _fail("member_late", f"{binding.role} attestation is outside the live attempt")
            if observed_at > attested_at + self.config.max_clock_skew_s:
                _fail("observation_invalid", f"{binding.role} source observation is after its attestation")
            if observed_at < accepted_at - binding.max_observation_age_s:
                _fail("source_stale", f"{binding.role} source observation exceeds configured freshness")
            if observed_at > accepted_at + self.config.max_clock_skew_s:
                _fail("source_future", f"{binding.role} source observation exceeds allowed clock skew")
            if previous_observed_at is not None and observed_at < previous_observed_at:
                _fail("read_order_invalid", "per-source observations are not in configured nondecreasing read order")
            previous_observed_at = observed_at

            anchor_msg = member.anchor_message
            if anchor_msg is None:
                _fail("anchor_missing", f"{binding.role} has no independent anchor observation")
            if (not isinstance(anchor_msg, GroupSignedMessage) or not isinstance(anchor_msg.payload, bytes)
                    or not isinstance(anchor_msg.signature, bytes) or len(anchor_msg.signature) != 64):
                _fail("anchor_invalid", f"{binding.role} anchor envelope is malformed")
            try:
                binding.anchor_public_key.verify(anchor_msg.signature, _ANCHOR_DOMAIN + anchor_msg.payload)
            except InvalidSignature:
                _fail("anchor_signature_invalid", f"{binding.role} anchor signature does not match its pinned principal")
            anchor_payload = _parse_object(anchor_msg.payload, f"{binding.role} anchor")
            anchor_keys = {"protocol", "role", "account_id", "source_id", "source_principal_id",
                           "anchor_id", "anchor_principal_id", "request_binding", "checkpoint",
                           "artifact_sha256", "anchor_observation"}
            if set(anchor_payload) != anchor_keys or anchor_payload.get("protocol") != ANCHOR_PROTOCOL:
                _fail("anchor_protocol_invalid", f"{binding.role} anchor shape or protocol is unsupported")
            if (anchor_payload["role"] != binding.role
                    or anchor_payload["account_id"] != self.config.account_id
                    or anchor_payload["source_id"] != binding.source_id
                    or anchor_payload["source_principal_id"] != binding.principal
                    or anchor_payload["anchor_id"] != binding.anchor_id
                    or anchor_payload["anchor_principal_id"] != binding.anchor_principal):
                _fail("anchor_scope_mismatch", f"{binding.role} anchor differs from independently pinned scope")
            if anchor_payload["request_binding"] != attempt:
                _fail("anchor_attempt_mismatch", f"{binding.role} anchor is bound to a different attempt")
            if anchor_payload["checkpoint"] != cp or anchor_payload["artifact_sha256"] != artifact_sha:
                _fail("anchor_head_mismatch", f"{binding.role} independent anchor does not match the exact source head")
            anchor_observation = anchor_payload["anchor_observation"]
            if (not isinstance(anchor_observation, dict)
                    or set(anchor_observation) != {"observed_at", "attested_at", "asserts_latest"}
                    or anchor_observation["asserts_latest"] is not True):
                _fail("anchor_observation_invalid", f"{binding.role} anchor lacks an independent latest-head observation")
            anchor_observed_at = _integer(anchor_observation["observed_at"],
                                          f"{binding.role} anchor observed_at")
            anchor_attested_at = _integer(anchor_observation["attested_at"],
                                          f"{binding.role} anchor attested_at")
            if (not issued <= anchor_attested_at < expires
                    or anchor_attested_at > accepted_at + self.config.max_clock_skew_s):
                _fail("anchor_late", f"{binding.role} anchor wrapper is outside the live attempt")
            if anchor_observed_at > anchor_attested_at + self.config.max_clock_skew_s:
                _fail("anchor_observation_invalid", f"{binding.role} anchor read is after its attestation")
            if anchor_observed_at < accepted_at - binding.max_anchor_observation_age_s:
                _fail("anchor_stale", f"{binding.role} anchor observation exceeds configured freshness")
            if anchor_observed_at > accepted_at + self.config.max_clock_skew_s:
                _fail("anchor_future", f"{binding.role} anchor observation exceeds allowed clock skew")
            if anchor_observed_at + self.config.max_clock_skew_s < observed_at:
                _fail("anchor_observation_order", f"{binding.role} anchor predates its source read beyond clock skew")

            observation_times.append((binding.role, observed_at, attested_at,
                                      anchor_observed_at, anchor_attested_at))
            payloads[binding.role] = payload
            anchor_payloads[binding.role] = anchor_payload
            vector.append({
                "role": binding.role,
                "source_id": binding.source_id,
                "principal_id": binding.principal,
                "epoch": cp["epoch"],
                "seq": seq,
                "prev_head": cp["prev_head"],
                "head_hash": cp["head_hash"],
                "artifact_sha256": artifact_sha,
            })
            evidence_members.append({
                "role": binding.role,
                "artifact_sha256": artifact_sha,
                "payload_sha256": _sha(msg.payload),
                "signature_sha256": _sha(msg.signature),
                "anchor_payload_sha256": _sha(anchor_msg.payload),
                "anchor_signature_sha256": _sha(anchor_msg.signature),
            })

        vector_tuple = tuple(vector)
        vector_sha = _sha(canonical_json(list(vector_tuple)))
        evidence_sha = _sha(canonical_json({"attempt": attempt, "vector_sha256": vector_sha,
                                            "members": evidence_members}))
        revocation = _parse_object(members["revocation"].artifact, "revocation artifact")
        allowed_revocation_shapes = (
            {"status"},
            {"status", "source_id", "watermark", "observed_at", "revoked_ids", "scope"},
        )
        if set(revocation) not in allowed_revocation_shapes or revocation["status"] not in {"active", "revoked"}:
            _fail("revocation_unknown", "required revocation source must state active or revoked")
        status = "DENY" if revocation["status"] == "revoked" else "READY"
        briefing = None
        success_id = None
        if status == "READY":
            briefing = canonical_json({
                "protocol": BRIEFING_PROTOCOL,
                "status": "READY",
                "account_id": self.config.account_id,
                "request_id": attempt["request_id"],
                "action_identity_sha256": attempt["action_identity_sha256"],
                "attempt_id": attempt["attempt_id"],
                "vector_sha256": vector_sha,
                "checkpoint_vector": list(vector_tuple),
                "artifacts_b64": {role: base64.b64encode(members[role].artifact).decode("ascii")
                                  for role in ROLE_ORDER},
            })
        receipt_id = _group_receipt_id(self.config.account_id, {
            "attempt": attempt, "evidence_sha256": evidence_sha,
        })
        if briefing is not None:
            success_id = _success_receipt_id(receipt_id, briefing)
        return _ValidatedGroup(attempt, dict(members), payloads, anchor_payloads,
                               tuple(observation_times), vector_tuple, vector_sha,
                               evidence_sha, status, briefing, success_id,
                               "source-group-artifact-v1" if status == "READY" else "deny",
                               accepted_at, self._candidate_seal)

    def _commit(self, group: _ValidatedGroup, *, accepted_at: int) -> GroupDecision:
        self._check_candidate(group)
        if accepted_at != group.accepted_at:
            _fail("candidate_time_mismatch", "commit time differs from freshly verified group candidate")
        a = group.attempt
        receipt_id = _group_receipt_id(self.config.account_id, group)
        payload = {
            "protocol": GROUP_RECEIPT_PROTOCOL,
            "receipt_id": receipt_id,
            "status": group.status,
            "success_receipt_id": group.success_receipt_id,
            "briefing_kind": group.briefing_kind,
            "briefing_b64": (base64.b64encode(group.briefing).decode("ascii")
                             if group.briefing is not None else None),
            "evidence_sha256": group.evidence_sha256,
            "vector_sha256": group.vector_sha256,
            "checkpoint_vector": list(group.vector),
            "accepted_at": accepted_at,
            "attempt": a,
            "members": {role: {
                "artifact_b64": base64.b64encode(group.members[role].artifact).decode("ascii"),
                "message": group.members[role].message.as_dict(),
                "anchor_message": group.members[role].anchor_message.as_dict(),
            } for role in ROLE_ORDER},
        }
        payload_json = canonical_json(payload).decode("utf-8")
        payload_sha = _sha(payload_json.encode("utf-8"))
        briefing_b64 = (base64.b64encode(group.briefing).decode("ascii")
                        if group.briefing is not None else None)
        self.db.execute("BEGIN IMMEDIATE")
        try:
            self._verify_store()
            existing = self.db.execute(
                "SELECT * FROM group_receipts WHERE account_id=? AND nonce=?",
                (self.config.account_id, a["nonce"]),
            ).fetchone()
            if existing is not None:
                if (existing["evidence_sha256"] != group.evidence_sha256
                        or existing["attempt_id"] != a["attempt_id"]
                        or existing["request_id"] != a["request_id"]):
                    _fail("attempt_reuse", "attempt nonce already has different signed group evidence")
                stored = _parse_object(existing["payload_json"].encode("utf-8"), "group receipt")
                if (stored.get("briefing_kind") != group.briefing_kind
                        or stored.get("briefing_b64") != payload["briefing_b64"]):
                    _fail("attempt_reuse", "attempt already has a different group/semantic briefing")
                self.db.execute("COMMIT")
                return self._decision_from_payload(stored, idempotent=True)

            existing_attempt = self.db.execute(
                "SELECT receipt_id,evidence_sha256 FROM group_receipts WHERE account_id=? AND attempt_id=?",
                (self.config.account_id, a["attempt_id"]),
            ).fetchone()
            if existing_attempt is not None:
                if existing_attempt["evidence_sha256"] != group.evidence_sha256:
                    _fail("attempt_reuse", "attempt id already names different signed group evidence")
                _fail("attempt_reuse", "a new nonce cannot reuse a completed attempt id")

            expected_heads = self._validated_heads_from_store()
            for item in group.vector:
                old = expected_heads.get(item["role"])
                if old is None:
                    if item["seq"] != 1 or item["prev_head"] != GENESIS:
                        _fail("checkpoint_genesis", f"{item['role']} must begin at synthetic genesis")
                elif item["epoch"] != old["epoch"]:
                    _fail("epoch_change", f"{item['role']} epoch changed without a reset protocol")
                elif item["seq"] < old["seq"]:
                    _fail("checkpoint_rollback", f"{item['role']} checkpoint rolled back")
                elif item["seq"] == old["seq"]:
                    if (item["head_hash"] != old["head_hash"]
                            or item["artifact_sha256"] != old["artifact_sha256"]
                            or item["prev_head"] != old["prev_head"]):
                        _fail("checkpoint_equivocation", f"{item['role']} changed content at an accepted sequence")
                elif item["seq"] != old["seq"] + 1:
                    _fail("checkpoint_gap", f"{item['role']} checkpoint sequence has a gap")
                elif item["prev_head"] != old["head_hash"]:
                    _fail("checkpoint_parent", f"{item['role']} does not extend its accepted head")

            next_seq = self.db.execute("SELECT COALESCE(MAX(seq),0)+1 FROM history").fetchone()[0]
            prev = self.db.execute("SELECT hash FROM history ORDER BY seq DESC LIMIT 1").fetchone()
            previous_hash = prev[0] if prev else GENESIS
            event_payload = canonical_json({"receipt_id": receipt_id, "payload_sha256": payload_sha,
                                            "status": group.status,
                                            "success_receipt_id": group.success_receipt_id}).decode("utf-8")
            event_hash = _history_hash(previous_hash, next_seq, receipt_id,
                                       "source_group_decided", event_payload)
            self.db.execute(
                "INSERT INTO group_receipts(receipt_id,account_id,request_id,attempt_id,nonce,status,"
                "evidence_sha256,payload_json,payload_sha256,history_seq) VALUES(?,?,?,?,?,?,?,?,?,?)",
                (receipt_id, self.config.account_id, a["request_id"], a["attempt_id"], a["nonce"],
                 group.status, group.evidence_sha256, payload_json, payload_sha, next_seq),
            )
            if group.status == "READY":
                assert group.briefing is not None and group.success_receipt_id is not None and briefing_b64 is not None
                self.db.execute(
                    "INSERT INTO success_receipts(success_id,group_receipt_id,briefing_sha256,briefing_b64) "
                    "VALUES(?,?,?,?)",
                    (group.success_receipt_id, receipt_id, _sha(group.briefing), briefing_b64),
                )
            for item in group.vector:
                self.db.execute(
                    "INSERT INTO source_heads(role,source_id,principal_id,epoch,seq,prev_head,head_hash,artifact_sha256) "
                    "VALUES(?,?,?,?,?,?,?,?) ON CONFLICT(role) DO UPDATE SET source_id=excluded.source_id,"
                    "principal_id=excluded.principal_id,epoch=excluded.epoch,seq=excluded.seq,"
                    "prev_head=excluded.prev_head,head_hash=excluded.head_hash,artifact_sha256=excluded.artifact_sha256",
                    (item["role"], item["source_id"], item["principal_id"], item["epoch"], item["seq"],
                     item["prev_head"], item["head_hash"], item["artifact_sha256"]),
                )
            self.db.execute(
                "INSERT INTO history(seq,event_id,kind,payload_json,previous_hash,hash) VALUES(?,?,?,?,?,?)",
                (next_seq, receipt_id, "source_group_decided", event_payload, previous_hash, event_hash),
            )
            self.db.execute("COMMIT")
            return GroupDecision(group.status, receipt_id, group.success_receipt_id,
                                 group.briefing, group.vector, group.vector_sha256,
                                 group.observation_times)
        except Exception:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise

    def _validated_heads_from_store(self) -> dict[str, dict[str, Any]]:
        return {row["role"]: {
            "role": row["role"],
            "source_id": row["source_id"], "principal_id": row["principal_id"],
            "epoch": row["epoch"], "seq": row["seq"], "prev_head": row["prev_head"],
            "head_hash": row["head_hash"], "artifact_sha256": row["artifact_sha256"],
        } for row in self.db.execute("SELECT * FROM source_heads")}

    def _verify_store(self) -> bool:
        pinned_semantic_profile = self.pinned_semantic_profile()
        rows = self.db.execute("SELECT * FROM history ORDER BY seq").fetchall()
        expected_heads: dict[str, dict[str, Any]] = {}
        previous_hash = GENESIS
        for number, event in enumerate(rows, start=1):
            if event["seq"] != number or event["previous_hash"] != previous_hash:
                _fail("local_history_invalid", "group history sequence or parent is invalid")
            if event["hash"] != _history_hash(event["previous_hash"], event["seq"], event["event_id"],
                                              event["kind"], event["payload_json"]):
                _fail("local_history_invalid", "group history hash is invalid")
            event_body = _parse_object(event["payload_json"].encode("utf-8"), "group history event")
            if event["kind"] != "source_group_decided" or set(event_body) != {
                    "receipt_id", "payload_sha256", "status", "success_receipt_id"}:
                _fail("local_history_invalid", "unknown group history event")
            receipt = self.db.execute("SELECT * FROM group_receipts WHERE receipt_id=?",
                                      (event_body["receipt_id"],)).fetchone()
            if (receipt is None or event["event_id"] != event_body["receipt_id"]
                    or receipt["history_seq"] != event["seq"]
                    or receipt["payload_sha256"] != event_body["payload_sha256"]
                    or receipt["payload_sha256"] != _sha(receipt["payload_json"].encode("utf-8"))):
                _fail("local_history_invalid", "group receipt bytes do not match history")
            body = _parse_object(receipt["payload_json"].encode("utf-8"), "group receipt")
            if set(body) != {"protocol", "receipt_id", "status", "success_receipt_id",
                             "briefing_kind", "briefing_b64", "evidence_sha256", "vector_sha256",
                             "checkpoint_vector", "accepted_at", "attempt", "members"} or body.get("protocol") != GROUP_RECEIPT_PROTOCOL:
                _fail("local_history_invalid", "stored group receipt has unsupported fields or protocol")
            members = _decode_members(body.get("members"))
            validated = self._validate_group(body.get("attempt"), members,
                                             accepted_at=_integer(body.get("accepted_at"), "accepted_at"))
            receipt_id = _group_receipt_id(self.config.account_id, validated)
            if (receipt_id != receipt["receipt_id"] or body.get("receipt_id") != receipt_id
                    or receipt["evidence_sha256"] != validated.evidence_sha256
                    or body.get("evidence_sha256") != validated.evidence_sha256
                    or body.get("checkpoint_vector") != list(validated.vector)
                    or body.get("vector_sha256") != validated.vector_sha256
                    or body.get("status") != receipt["status"]
                    or event_body["status"] != receipt["status"]):
                _fail("local_history_invalid", "stored group receipt does not reproduce signed group decision")
            self._validate_progression(validated.vector, expected_heads)
            stored_status = body.get("status")
            if validated.status == "DENY":
                if stored_status != "DENY":
                    _fail("local_history_invalid", "revoked source observation is not stored as DENY")
                if (body.get("briefing_kind") != "deny" or body.get("briefing_b64") is not None
                        or body.get("success_receipt_id") is not None
                        or event_body["success_receipt_id"] is not None
                        or self.db.execute("SELECT 1 FROM success_receipts WHERE group_receipt_id=?",
                                           (receipt_id,)).fetchone() is not None):
                    _fail("local_history_invalid", "denied group has briefing or success receipt data")
            elif stored_status == "GROUP_ONLY":
                if (body.get("briefing_kind") != "group-only-observation-v1"
                        or body.get("briefing_b64") is not None
                        or body.get("success_receipt_id") is not None
                        or event_body["success_receipt_id"] is not None
                        or self.db.execute("SELECT 1 FROM success_receipts WHERE group_receipt_id=?",
                                           (receipt_id,)).fetchone() is not None):
                    _fail("local_history_invalid", "group-only observation cannot contain a briefing or success receipt")
            elif stored_status == "READY":
                briefing = _decode_b64(body.get("briefing_b64"), "group briefing")
                briefing_kind = body.get("briefing_kind")
                if briefing_kind == "semantic":
                    semantic = _parse_object(briefing, "semantic group briefing")
                    if set(semantic) != {"protocol", "semantic_revision", "semantic_profile_sha256",
                                         "acceptance_time", "group_vector_sha256",
                                         "preflight_content_sha256", "preflight_content_b64"}:
                        _fail("local_history_invalid", "semantic briefing shape is incomplete")
                    content = _decode_b64(semantic["preflight_content_b64"], "semantic preflight content")
                    _parse_object(content, "semantic preflight content")
                    if pinned_semantic_profile is None:
                        _fail("local_history_invalid", "semantic READY has no immutable verifier profile")
                    profile, profile_sha256 = pinned_semantic_profile
                    if (semantic["protocol"] != SEMANTIC_BRIEFING_PROTOCOL
                            or not isinstance(semantic["semantic_revision"], str)
                            or not semantic["semantic_revision"].strip()
                            or semantic["semantic_profile_sha256"] != profile_sha256
                            or semantic["semantic_revision"] != profile.get("semantic_revision")
                            or semantic["acceptance_time"] != body.get("accepted_at")
                            or semantic["group_vector_sha256"] != validated.vector_sha256
                            or semantic["preflight_content_sha256"] != _sha(content)):
                        _fail("local_history_invalid", "semantic briefing does not bind validated vector/content")
                else:
                    _fail("local_history_invalid", "READY requires a semantically verified briefing")
                expected_success_id = _success_receipt_id(receipt_id, briefing)
                if (body.get("success_receipt_id") != expected_success_id
                        or event_body["success_receipt_id"] != expected_success_id):
                    _fail("local_history_invalid", "success receipt identity does not bind exact briefing bytes")
                success = self.db.execute("SELECT * FROM success_receipts WHERE group_receipt_id=?",
                                          (receipt_id,)).fetchone()
                if (success is None or success["success_id"] != expected_success_id
                        or success["briefing_sha256"] != _sha(briefing)
                        or _decode_b64(success["briefing_b64"], "success briefing") != briefing):
                    _fail("local_history_invalid", "semantic success receipt does not match exact briefing")
            else:
                _fail("local_history_invalid", "stored group outcome is unsupported")
            if (receipt["account_id"] != self.config.account_id
                    or receipt["request_id"] != validated.attempt["request_id"]
                    or receipt["attempt_id"] != validated.attempt["attempt_id"]
                    or receipt["nonce"] != validated.attempt["nonce"]
                    or receipt["status"] != stored_status):
                _fail("local_history_invalid", "group receipt index columns differ from signed request")
            previous_hash = event["hash"]

        if len(rows) != self.db.execute("SELECT COUNT(*) FROM group_receipts").fetchone()[0]:
            _fail("local_history_invalid", "group receipt is missing a history record")
        if self.db.execute("SELECT COUNT(*) FROM success_receipts").fetchone()[0] != sum(
                1 for row in self.db.execute("SELECT status FROM group_receipts") if row["status"] == "READY"):
            _fail("local_history_invalid", "success receipt count differs from semantic READY decisions")
        stored_heads = self._validated_heads_from_store()
        if stored_heads != expected_heads:
            _fail("local_heads_invalid", "derived current source heads differ from accepted group history")
        return True

    def _validate_progression(self, vector: tuple[dict[str, Any], ...],
                              heads: dict[str, dict[str, Any]]) -> None:
        for item in vector:
            old = heads.get(item["role"])
            if old is None:
                if item["seq"] != 1 or item["prev_head"] != GENESIS:
                    _fail("checkpoint_genesis", f"{item['role']} must begin at synthetic genesis")
            elif item["epoch"] != old["epoch"]:
                _fail("epoch_change", f"{item['role']} epoch changed without a reset protocol")
            elif item["seq"] < old["seq"]:
                _fail("checkpoint_rollback", f"{item['role']} checkpoint rolled back")
            elif item["seq"] == old["seq"]:
                if (item["head_hash"] != old["head_hash"] or item["artifact_sha256"] != old["artifact_sha256"]
                        or item["prev_head"] != old["prev_head"]):
                    _fail("checkpoint_equivocation", f"{item['role']} changed content at an accepted sequence")
            elif item["seq"] != old["seq"] + 1:
                _fail("checkpoint_gap", f"{item['role']} checkpoint sequence has a gap")
            elif item["prev_head"] != old["head_hash"]:
                _fail("checkpoint_parent", f"{item['role']} does not extend its accepted head")
            heads[item["role"]] = item.copy()

    def verify_store(self) -> bool:
        return self._verify_store()

    def counts(self) -> dict[str, int]:
        return {
            "group_receipts": self.db.execute("SELECT COUNT(*) FROM group_receipts").fetchone()[0],
            "success_receipts": self.db.execute("SELECT COUNT(*) FROM success_receipts").fetchone()[0],
            "history": self.db.execute("SELECT COUNT(*) FROM history").fetchone()[0],
            "source_heads": self.db.execute("SELECT COUNT(*) FROM source_heads").fetchone()[0],
        }

    def close(self) -> None:
        self.db.close()

    def _decision_from_payload(self, body: dict[str, Any], *, idempotent: bool) -> GroupDecision:
        briefing = None
        if body["status"] == "READY":
            row = self.db.execute("SELECT briefing_b64 FROM success_receipts WHERE group_receipt_id=?",
                                  (body["receipt_id"],)).fetchone()
            if row is None:
                _fail("local_history_invalid", "ready retry has no durable success receipt")
            briefing = _decode_b64(row["briefing_b64"], "success briefing")
        observations = []
        payloads = _decode_members(body["members"])
        validated = self._validate_group(body["attempt"], payloads,
                                         accepted_at=_integer(body["accepted_at"], "accepted_at"))
        return GroupDecision(body["status"], body["receipt_id"], body["success_receipt_id"],
                             briefing, tuple(body["checkpoint_vector"]), body["vector_sha256"],
                             validated.observation_times, idempotent)


def _integer(value: Any, label: str) -> int:
    if type(value) is not int:
        _fail("invalid_time_or_sequence", f"{label} must be integer")
    return value


def _decode_b64(value: Any, label: str) -> bytes:
    if not isinstance(value, str):
        _fail("receipt_invalid", f"{label} must be base64 text")
    try:
        raw = base64.b64decode(value, validate=True)
    except (ValueError, base64.binascii.Error):
        _fail("receipt_invalid", f"{label} is invalid base64")
    if base64.b64encode(raw).decode("ascii") != value:
        _fail("receipt_invalid", f"{label} is not canonical base64")
    return raw


def _decode_members(value: Any) -> dict[str, GroupMember]:
    if not isinstance(value, dict) or set(value) != set(ROLE_ORDER):
        _fail("receipt_invalid", "stored member role set is incomplete")
    result = {}
    for role in ROLE_ORDER:
        item = value[role]
        if not isinstance(item, dict) or set(item) != {"artifact_b64", "message", "anchor_message"}:
            _fail("receipt_invalid", f"stored {role} member is malformed")

        def decode_message(message, kind):
            if not isinstance(message, dict) or set(message) != {"payload_b64", "signature_b64"}:
                _fail("receipt_invalid", f"stored {role} {kind} envelope is malformed")
            return GroupSignedMessage(_decode_b64(message["payload_b64"], f"{role} {kind} payload"),
                                     _decode_b64(message["signature_b64"], f"{role} {kind} signature"))

        result[role] = GroupMember(
            _decode_b64(item["artifact_b64"], f"{role} artifact"),
            decode_message(item["message"], "source"),
            decode_message(item["anchor_message"], "anchor"),
        )
    return result


def _history_hash(previous: str, seq: int, event_id: str, kind: str, payload_json: str) -> str:
    return _sha(canonical_json([previous, seq, event_id, kind, payload_json]))


def _group_receipt_id(account_id: str, group: Any) -> str:
    if isinstance(group, Mapping):
        attempt = group["attempt"]
        evidence_sha = group["evidence_sha256"]
    else:
        attempt = group.attempt
        evidence_sha = group.evidence_sha256
    return _sha(canonical_json({"protocol": GROUP_RECEIPT_PROTOCOL,
                                "account_id": account_id,
                                "request_id": attempt["request_id"],
                                "attempt_id": attempt["attempt_id"],
                                "nonce": attempt["nonce"],
                                "evidence_sha256": evidence_sha}))


def _success_receipt_id(group_receipt_id: str, briefing: bytes) -> str:
    return _sha(canonical_json({"protocol": SUCCESS_RECEIPT_PROTOCOL,
                                "group_receipt_id": group_receipt_id,
                                "briefing_sha256": _sha(briefing)}))
