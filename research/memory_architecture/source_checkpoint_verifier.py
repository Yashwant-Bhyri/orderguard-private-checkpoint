"""Offline synthetic verifier for signed source observations and latest-head anchors.

Research harness only. It does not adapt a real policy or receiver source, grant
authority, or contact a service. The intentionally small v1 codec is not a
production wire format.
"""
from __future__ import annotations

import base64
import hashlib
import json
import re
import secrets
import sqlite3
from dataclasses import dataclass, field
from pathlib import Path
from typing import Any, Callable

from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey


SOURCE_PROTOCOL = "og-memory-synthetic-source-observation-v1"
ANCHOR_PROTOCOL = "og-memory-synthetic-anchor-observation-v1"
RECEIPT_PROTOCOL = "og-memory-synthetic-read-receipt-v1"
CHECKPOINT_PROTOCOL = "og-memory-synthetic-checkpoint-v1"
SCHEMA_VERSION = 1
GENESIS = "0" * 64
_SOURCE_DOMAIN = b"OrderGuard/SyntheticSourceObservation/v1\0"
_ANCHOR_DOMAIN = b"OrderGuard/SyntheticAnchorObservation/v1\0"
_SHA256_RE = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)


class HoldError(ValueError):
    """A fail-closed synthetic decision with a stable reason code."""

    def __init__(self, code: str, detail: str):
        super().__init__(detail)
        self.code = code
        self.detail = detail


def _fail(code: str, detail: str) -> None:
    raise HoldError(code, detail)


def _sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def _validate_json_value(value: Any) -> None:
    if value is None or type(value) in (str, bool, int):
        return
    if isinstance(value, list):
        for item in value:
            _validate_json_value(item)
        return
    if isinstance(value, dict):
        if any(not isinstance(key, str) for key in value):
            raise ValueError("synthetic codec requires string object keys")
        for item in value.values():
            _validate_json_value(item)
        return
    raise ValueError("synthetic codec rejects floats and non-JSON values")


def canonical_json(value: Any) -> bytes:
    """Pinned synthetic codec: sorted keys, compact UTF-8 JSON, and no floats."""
    _validate_json_value(value)
    try:
        return json.dumps(value, sort_keys=True, separators=(",", ":"),
                          ensure_ascii=False, allow_nan=False).encode("utf-8")
    except (TypeError, ValueError, UnicodeEncodeError) as exc:
        raise ValueError("value cannot be encoded by the synthetic codec") from exc


def _unique_object(pairs: list[tuple[str, Any]]) -> dict[str, Any]:
    result: dict[str, Any] = {}
    for key, value in pairs:
        if key in result:
            raise ValueError("duplicate JSON object key")
        result[key] = value
    return result


def _reject_constant(_: str) -> None:
    raise ValueError("non-finite JSON number")


def _parse_canonical_object(raw: bytes, label: str) -> dict[str, Any]:
    try:
        value = json.loads(raw.decode("utf-8", errors="strict"),
                           object_pairs_hook=_unique_object,
                           parse_constant=_reject_constant)
        if not isinstance(value, dict) or canonical_json(value) != raw:
            raise ValueError("JSON is not the pinned canonical representation")
        return value
    except (UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as exc:
        _fail("invalid_canonical_payload", f"{label} payload is not canonical synthetic JSON: {exc}")


def _raw_public_key(key: Ed25519PublicKey) -> bytes:
    return key.public_bytes(serialization.Encoding.Raw, serialization.PublicFormat.Raw)


def principal_id(key: Ed25519PublicKey) -> str:
    return "ed25519:" + _sha(_raw_public_key(key))


def synthetic_checkpoint_head(prev_hash: str, seq: int, artifact_sha256: str) -> str:
    """Hash one synthetic immutable state into its source sequence chain."""
    return _sha(canonical_json({
        "protocol": CHECKPOINT_PROTOCOL,
        "prev_hash": prev_hash,
        "seq": seq,
        "artifact_sha256": artifact_sha256,
    }))


@dataclass(frozen=True)
class SignedMessage:
    payload: bytes
    signature: bytes

    def as_dict(self) -> dict[str, str]:
        return {
            "payload_b64": base64.b64encode(self.payload).decode("ascii"),
            "signature_b64": base64.b64encode(self.signature).decode("ascii"),
        }


@dataclass(frozen=True)
class RequestChallenge:
    account_id: str
    source_kind: str
    source_id: str
    source_principal_id: str
    anchor_id: str
    anchor_principal_id: str
    request_id: str
    action_identity_sha256: str
    nonce: str
    issued_at: int
    expires_at: int
    _issuer_seal: object = field(default=None, repr=False, compare=False)

    def as_dict(self) -> dict[str, Any]:
        return {
            "account_id": self.account_id,
            "source_kind": self.source_kind,
            "source_id": self.source_id,
            "source_principal_id": self.source_principal_id,
            "anchor_id": self.anchor_id,
            "anchor_principal_id": self.anchor_principal_id,
            "request_id": self.request_id,
            "action_identity_sha256": self.action_identity_sha256,
            "nonce": self.nonce,
            "issued_at": self.issued_at,
            "expires_at": self.expires_at,
        }


@dataclass(frozen=True)
class SourceVerifierConfig:
    account_id: str
    source_kind: str
    source_id: str
    source_public_key: Ed25519PublicKey
    anchor_id: str
    anchor_public_key: Ed25519PublicKey
    epoch: str
    max_request_lifetime_s: int = 30
    max_source_state_age_s: int = 30
    max_anchor_observation_age_s: int = 30
    max_clock_skew_s: int = 2

    def __post_init__(self):
        for name, value in (("account_id", self.account_id), ("source_kind", self.source_kind),
                            ("source_id", self.source_id), ("anchor_id", self.anchor_id),
                            ("epoch", self.epoch)):
            if not isinstance(value, str) or not value.strip() or value != value.strip():
                raise ValueError(f"{name} must be canonical nonblank text")
        if not isinstance(self.source_public_key, Ed25519PublicKey) or not isinstance(
                self.anchor_public_key, Ed25519PublicKey):
            raise ValueError("source and anchor public keys must be pinned Ed25519 keys")
        if _raw_public_key(self.source_public_key) == _raw_public_key(self.anchor_public_key):
            raise ValueError("source and anchor principals must be distinct")
        for name in ("max_request_lifetime_s", "max_source_state_age_s",
                     "max_anchor_observation_age_s"):
            value = getattr(self, name)
            if type(value) is not int or value < 1:
                raise ValueError(f"{name} must be a positive integer")
        if type(self.max_clock_skew_s) is not int or self.max_clock_skew_s < 0:
            raise ValueError("max_clock_skew_s must be a nonnegative integer")

    @property
    def source_principal_id(self) -> str:
        return principal_id(self.source_public_key)

    @property
    def anchor_principal_id(self) -> str:
        return principal_id(self.anchor_public_key)


@dataclass(frozen=True)
class AcceptedReceipt:
    receipt_id: str
    checkpoint_id: str
    accepted_at: int
    artifact: bytes = field(repr=False)
    idempotent_retry: bool = False


@dataclass(frozen=True)
class HistoricalReceipt:
    receipt_id: str
    checkpoint_id: str
    accepted_at: int
    artifact: bytes = field(repr=False)
    historical_only: bool = True


@dataclass(frozen=True)
class _ValidatedEvidence:
    challenge: dict[str, Any]
    source: dict[str, Any]
    anchor: dict[str, Any]
    artifact_sha256: str
    checkpoint_id: str
    checkpoint_key: dict[str, Any]
    checkpoint_content_sha256: str
    evidence_sha256: str


class SyntheticSourceCheckpointVerifier:
    """Verify one synthetic source plus one independently signed latest-head anchor.

    Accepted local checkpoint and request receipt rows are committed in one SQLite
    transaction. The source and anchor are never modified or contacted by this
    class; the caller supplies their signed observations and exact artifact bytes.
    """

    def __init__(self, config: SourceVerifierConfig, path: str | Path = ":memory:",
                 clock: Callable[[], int] | None = None):
        self.config = config
        self.clock = clock or (lambda: __import__("time").time_ns() // 1_000_000_000)
        self._challenge_seal = object()
        self.db = sqlite3.connect(str(path), isolation_level=None)
        self.db.row_factory = sqlite3.Row
        self.db.execute("PRAGMA foreign_keys=ON")
        try:
            self._migrate()
            self._pin_profile()
        except Exception:
            self.db.close()
            raise

    def _migrate(self) -> None:
        version = self.db.execute("PRAGMA user_version").fetchone()[0]
        if version > SCHEMA_VERSION:
            raise RuntimeError("synthetic store schema is newer than this verifier")
        if version == 0:
            try:
                self.db.executescript("""
                    BEGIN IMMEDIATE;
                    CREATE TABLE verifier_profile(
                      singleton_id INTEGER PRIMARY KEY CHECK(singleton_id=1),
                      profile_json TEXT NOT NULL
                    );
                    CREATE TABLE checkpoints(
                      checkpoint_id TEXT PRIMARY KEY,
                      account_id TEXT NOT NULL,
                      source_kind TEXT NOT NULL,
                      source_id TEXT NOT NULL,
                      source_principal_id TEXT NOT NULL,
                      epoch TEXT NOT NULL,
                      seq INTEGER NOT NULL,
                      prev_hash TEXT NOT NULL,
                      head_hash TEXT NOT NULL,
                      artifact_sha256 TEXT NOT NULL,
                      coverage TEXT NOT NULL,
                      content_sha256 TEXT NOT NULL,
                      UNIQUE(account_id,source_kind,source_id,source_principal_id,epoch,seq)
                    );
                    CREATE TABLE receipts(
                      receipt_id TEXT PRIMARY KEY,
                      account_id TEXT NOT NULL,
                      request_id TEXT NOT NULL,
                      nonce TEXT NOT NULL,
                      evidence_sha256 TEXT NOT NULL,
                      payload_json TEXT NOT NULL,
                      payload_sha256 TEXT NOT NULL,
                      history_seq INTEGER NOT NULL UNIQUE,
                      UNIQUE(account_id,nonce)
                    );
                    CREATE TABLE history(
                      seq INTEGER PRIMARY KEY,
                      event_id TEXT UNIQUE NOT NULL,
                      kind TEXT NOT NULL,
                      payload_json TEXT NOT NULL,
                      previous_hash TEXT NOT NULL,
                      hash TEXT NOT NULL
                    );
                    CREATE TRIGGER checkpoints_no_update BEFORE UPDATE ON checkpoints
                    BEGIN SELECT RAISE(ABORT,'checkpoints are immutable'); END;
                    CREATE TRIGGER checkpoints_no_delete BEFORE DELETE ON checkpoints
                    BEGIN SELECT RAISE(ABORT,'checkpoints are immutable'); END;
                    CREATE TRIGGER receipts_no_update BEFORE UPDATE ON receipts
                    BEGIN SELECT RAISE(ABORT,'receipts are immutable'); END;
                    CREATE TRIGGER receipts_no_delete BEFORE DELETE ON receipts
                    BEGIN SELECT RAISE(ABORT,'receipts are immutable'); END;
                    CREATE TRIGGER history_no_update BEFORE UPDATE ON history
                    BEGIN SELECT RAISE(ABORT,'history is append-only'); END;
                    CREATE TRIGGER history_no_delete BEFORE DELETE ON history
                    BEGIN SELECT RAISE(ABORT,'history is append-only'); END;
                    CREATE TRIGGER verifier_profile_no_update BEFORE UPDATE ON verifier_profile
                    BEGIN SELECT RAISE(ABORT,'verifier profile is pinned'); END;
                    CREATE TRIGGER verifier_profile_no_delete BEFORE DELETE ON verifier_profile
                    BEGIN SELECT RAISE(ABORT,'verifier profile is pinned'); END;
                    PRAGMA user_version=1;
                    COMMIT;
                """)
            except Exception:
                if self.db.in_transaction:
                    self.db.execute("ROLLBACK")
                raise

    def _pin_profile(self) -> None:
        c = self.config
        profile = {
            "protocol": "og-memory-synthetic-verifier-profile-v1",
            "account_id": c.account_id,
            "source_kind": c.source_kind,
            "source_id": c.source_id,
            "source_principal_id": c.source_principal_id,
            "anchor_id": c.anchor_id,
            "anchor_principal_id": c.anchor_principal_id,
            "epoch": c.epoch,
            "max_request_lifetime_s": c.max_request_lifetime_s,
            "max_source_state_age_s": c.max_source_state_age_s,
            "max_anchor_observation_age_s": c.max_anchor_observation_age_s,
            "max_clock_skew_s": c.max_clock_skew_s,
        }
        profile_json = canonical_json(profile).decode("utf-8")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            existing = self.db.execute(
                "SELECT profile_json FROM verifier_profile WHERE singleton_id=1"
            ).fetchone()
            if existing is None:
                self.db.execute("INSERT INTO verifier_profile(singleton_id,profile_json) VALUES(1,?)",
                                (profile_json,))
            elif existing["profile_json"] != profile_json:
                _fail("store_profile_mismatch", "durable store is pinned to a different verifier identity or profile")
            self.db.execute("COMMIT")
        except Exception:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise

    def issue_challenge(self, request_id: str, action_identity_sha256: str, *,
                        ttl_s: int | None = None, nonce: str | None = None) -> RequestChallenge:
        now = self._now()
        ttl = self.config.max_request_lifetime_s if ttl_s is None else ttl_s
        if type(ttl) is not int or ttl < 1 or ttl > self.config.max_request_lifetime_s:
            raise ValueError("challenge lifetime exceeds the pinned profile")
        if not isinstance(request_id, str) or not request_id.strip() or request_id != request_id.strip():
            raise ValueError("request_id must be canonical nonblank text")
        if not isinstance(action_identity_sha256, str) or not _SHA256_RE.fullmatch(action_identity_sha256):
            raise ValueError("action identity must be a lowercase SHA-256 digest")
        token = secrets.token_hex(32) if nonce is None else nonce
        if not isinstance(token, str) or not re.fullmatch(r"[0-9a-f]{64}", token, re.ASCII):
            raise ValueError("challenge nonce must be 256-bit lowercase hex")
        return RequestChallenge(
            self.config.account_id, self.config.source_kind, self.config.source_id,
            self.config.source_principal_id, self.config.anchor_id,
            self.config.anchor_principal_id, request_id, action_identity_sha256,
            token, now, now + ttl, self._challenge_seal,
        )

    def accept(self, challenge: RequestChallenge, artifact: bytes,
               source_message: SignedMessage, anchor_message: SignedMessage) -> AcceptedReceipt:
        if not isinstance(challenge, RequestChallenge) or challenge._issuer_seal is not self._challenge_seal:
            _fail("invalid_challenge", "challenge was not issued by this verifier")
        if not isinstance(artifact, bytes):
            _fail("invalid_artifact", "source artifact must be exact bytes")
        now = self._now()
        evidence = self._verify_evidence(challenge.as_dict(), artifact, source_message,
                                         anchor_message, now=now, live=True)
        return self._commit(evidence, artifact, source_message, anchor_message, accepted_at=now)

    def _now(self) -> int:
        value = self.clock()
        if type(value) is not int:
            raise ValueError("synthetic clock must return integer epoch seconds")
        return value

    def _verify_signed(self, message: SignedMessage, key: Ed25519PublicKey,
                       domain: bytes, label: str) -> dict[str, Any]:
        if not isinstance(message, SignedMessage) or not isinstance(message.payload, bytes) or not isinstance(
                message.signature, bytes) or len(message.signature) != 64:
            _fail("invalid_signature_envelope", f"{label} signature envelope is malformed")
        try:
            key.verify(message.signature, domain + message.payload)
        except InvalidSignature:
            _fail("invalid_signature", f"{label} signature does not verify under its pinned principal")
        return _parse_canonical_object(message.payload, label)

    def _verify_evidence(self, challenge: dict[str, Any], artifact: bytes,
                         source_message: SignedMessage, anchor_message: SignedMessage,
                         *, now: int, live: bool) -> _ValidatedEvidence:
        c = self.config
        challenge_keys = {
            "account_id", "source_kind", "source_id", "source_principal_id", "anchor_id",
            "anchor_principal_id", "request_id", "action_identity_sha256", "nonce", "issued_at", "expires_at",
        }
        if set(challenge) != challenge_keys:
            _fail("invalid_challenge", "request challenge has an unsupported shape")
        if (challenge["account_id"] != c.account_id or challenge["source_kind"] != c.source_kind
                or challenge["source_id"] != c.source_id
                or challenge["source_principal_id"] != c.source_principal_id
                or challenge["anchor_id"] != c.anchor_id
                or challenge["anchor_principal_id"] != c.anchor_principal_id):
            _fail("scope_mismatch", "request challenge does not match pinned source/account/principals")
        if (not isinstance(challenge["request_id"], str) or not challenge["request_id"].strip()
                or not isinstance(challenge["action_identity_sha256"], str)
                or not _SHA256_RE.fullmatch(challenge["action_identity_sha256"])
                or not isinstance(challenge["nonce"], str)
                or not re.fullmatch(r"[0-9a-f]{64}", challenge["nonce"], re.ASCII)):
            _fail("invalid_challenge", "request challenge identity is malformed")
        issued = _integer(challenge["issued_at"], "challenge issued_at")
        expires = _integer(challenge["expires_at"], "challenge expires_at")
        if expires <= issued or expires - issued > c.max_request_lifetime_s:
            _fail("challenge_lifetime", "challenge expiry is outside the pinned lifetime")
        if live and not issued <= now < expires:
            _fail("request_stale", "request challenge is not currently fresh")

        source = self._verify_signed(source_message, c.source_public_key, _SOURCE_DOMAIN, "source")
        source_keys = {"protocol", "account_id", "source_kind", "source_id", "source_principal_id",
                       "request_binding", "checkpoint", "coverage", "artifact_sha256", "source_observation"}
        if set(source) != source_keys or source.get("protocol") != SOURCE_PROTOCOL:
            _fail("unsupported_source_protocol", "source observation has unknown fields or protocol")
        if (source["account_id"] != c.account_id or source["source_kind"] != c.source_kind
                or source["source_id"] != c.source_id
                or source["source_principal_id"] != c.source_principal_id):
            _fail("scope_mismatch", "source observation differs from pinned account/source/principal")
        if source["request_binding"] != challenge:
            _fail("request_binding_mismatch", "source observation is bound to a different request/action/nonce")
        artifact_sha = _sha(artifact)
        if source["artifact_sha256"] != artifact_sha:
            _fail("artifact_mismatch", "source signature does not bind the exact supplied artifact bytes")
        if source["coverage"] != "complete":
            _fail("coverage_incomplete", "partial or unknown source coverage cannot be accepted")
        checkpoint = _validate_checkpoint(source["checkpoint"], c.epoch, artifact_sha)
        source_observation = source["source_observation"]
        if (not isinstance(source_observation, dict)
                or set(source_observation) != {"observed_at", "attested_at", "asserts_latest"}
                or source_observation["asserts_latest"] is not True):
            _fail("source_observation_invalid", "source observation must assert its latest read state")
        source_observed_at = _integer(source_observation["observed_at"], "source observed_at")
        source_attested_at = _integer(source_observation["attested_at"], "source attested_at")
        if not issued <= source_attested_at < expires or source_attested_at > now + c.max_clock_skew_s:
            _fail("request_stale", "source wrapper was not attested inside the live challenge")
        if source_observed_at > source_attested_at + c.max_clock_skew_s:
            _fail("source_observation_invalid", "source observation time is later than its attestation")
        if live:
            _check_fresh(source_observed_at, now, c.max_source_state_age_s,
                         c.max_clock_skew_s, "source_state_stale", "source_state_future")

        anchor = self._verify_signed(anchor_message, c.anchor_public_key, _ANCHOR_DOMAIN, "anchor")
        anchor_keys = {"protocol", "account_id", "source_kind", "source_id", "anchor_id",
                       "anchor_principal_id", "request_binding", "checkpoint", "artifact_sha256",
                       "anchor_observation"}
        if set(anchor) != anchor_keys or anchor.get("protocol") != ANCHOR_PROTOCOL:
            _fail("unsupported_anchor_protocol", "anchor observation has unknown fields or protocol")
        if (anchor["account_id"] != c.account_id or anchor["source_kind"] != c.source_kind
                or anchor["source_id"] != c.source_id or anchor["anchor_id"] != c.anchor_id
                or anchor["anchor_principal_id"] != c.anchor_principal_id):
            _fail("scope_mismatch", "anchor observation differs from pinned account/source/anchor principal")
        if anchor["request_binding"] != challenge:
            _fail("request_binding_mismatch", "anchor observation is bound to a different request/action/nonce")
        if anchor["checkpoint"] != checkpoint or anchor["artifact_sha256"] != artifact_sha:
            _fail("head_mismatch", "independently observed latest anchor does not match source checkpoint/artifact")
        anchor_observation = anchor["anchor_observation"]
        if (not isinstance(anchor_observation, dict)
                or set(anchor_observation) != {"observed_at", "attested_at", "asserts_latest"}
                or anchor_observation["asserts_latest"] is not True):
            _fail("anchor_observation_invalid", "anchor must sign an independent latest-head observation")
        anchor_observed_at = _integer(anchor_observation["observed_at"], "anchor observed_at")
        anchor_attested_at = _integer(anchor_observation["attested_at"], "anchor attested_at")
        if not issued <= anchor_attested_at < expires or anchor_attested_at > now + c.max_clock_skew_s:
            _fail("request_stale", "anchor wrapper was not attested inside the live challenge")
        if anchor_observed_at > anchor_attested_at + c.max_clock_skew_s:
            _fail("anchor_observation_invalid", "anchor observation time is later than its attestation")
        if live:
            _check_fresh(anchor_observed_at, now, c.max_anchor_observation_age_s,
                         c.max_clock_skew_s, "anchor_stale", "anchor_future")

        checkpoint_key = {
            "account_id": c.account_id,
            "source_kind": c.source_kind,
            "source_id": c.source_id,
            "source_principal_id": c.source_principal_id,
            "epoch": checkpoint["epoch"],
            "seq": checkpoint["seq"],
            "head_hash": checkpoint["head_hash"],
        }
        checkpoint_id = _sha(canonical_json(checkpoint_key))
        content = {**checkpoint_key, "prev_hash": checkpoint["prev_hash"],
                   "artifact_sha256": artifact_sha, "coverage": source["coverage"]}
        content_sha = _sha(canonical_json(content))
        evidence_sha = _sha(canonical_json({
            "request_binding": challenge,
            "artifact_sha256": artifact_sha,
            "source_message_sha256": _sha(source_message.payload + source_message.signature),
            "anchor_message_sha256": _sha(anchor_message.payload + anchor_message.signature),
        }))
        return _ValidatedEvidence(challenge, source, anchor, artifact_sha, checkpoint_id,
                                  checkpoint_key, content_sha, evidence_sha)

    def _commit(self, evidence: _ValidatedEvidence, artifact: bytes,
                source_message: SignedMessage, anchor_message: SignedMessage,
                *, accepted_at: int) -> AcceptedReceipt:
        c, challenge = self.config, evidence.challenge
        checkpoint = evidence.source["checkpoint"]
        receipt_id = _sha(canonical_json({
            "protocol": RECEIPT_PROTOCOL,
            "account_id": c.account_id,
            "request_id": challenge["request_id"],
            "nonce": challenge["nonce"],
            "evidence_sha256": evidence.evidence_sha256,
        }))
        receipt_payload = {
            "protocol": RECEIPT_PROTOCOL,
            "receipt_id": receipt_id,
            "checkpoint_id": evidence.checkpoint_id,
            "evidence_sha256": evidence.evidence_sha256,
            "accepted_at": accepted_at,
            "challenge": challenge,
            "artifact_b64": base64.b64encode(artifact).decode("ascii"),
            "source_message": source_message.as_dict(),
            "anchor_message": anchor_message.as_dict(),
        }
        receipt_json = canonical_json(receipt_payload).decode("utf-8")
        receipt_sha = _sha(receipt_json.encode("utf-8"))

        self.db.execute("BEGIN IMMEDIATE")
        try:
            self._verify_local_history()
            existing = self.db.execute(
                "SELECT receipt_id,evidence_sha256,payload_json FROM receipts WHERE account_id=? AND nonce=?",
                (c.account_id, challenge["nonce"]),
            ).fetchone()
            if existing is not None:
                if (existing["evidence_sha256"] != evidence.evidence_sha256
                        or json.loads(existing["payload_json"])["challenge"]["request_id"]
                        != challenge["request_id"]):
                    _fail("nonce_reuse", "a nonce already has a different request/evidence receipt")
                self.db.execute("COMMIT")
                return AcceptedReceipt(existing["receipt_id"], evidence.checkpoint_id,
                                        json.loads(existing["payload_json"])["accepted_at"], artifact, True)

            latest = self.db.execute(
                "SELECT epoch,seq,head_hash FROM checkpoints WHERE account_id=? AND source_kind=? "
                "AND source_id=? AND source_principal_id=? ORDER BY seq DESC LIMIT 1",
                (c.account_id, c.source_kind, c.source_id, c.source_principal_id),
            ).fetchone()
            if latest is None:
                if checkpoint["seq"] != 1 or checkpoint["prev_hash"] != GENESIS:
                    _fail("checkpoint_genesis", "first accepted checkpoint must start at synthetic genesis")
                insert_checkpoint = True
            else:
                if latest["epoch"] != checkpoint["epoch"]:
                    _fail("epoch_change", "synthetic source epoch changed without a reviewed reset protocol")
                if checkpoint["seq"] < latest["seq"]:
                    _fail("checkpoint_rollback", "source checkpoint is older than the latest locally accepted checkpoint")
                if checkpoint["seq"] == latest["seq"]:
                    if checkpoint["head_hash"] != latest["head_hash"]:
                        _fail("checkpoint_equivocation", "same source sequence has a different head")
                    current = self.db.execute(
                        "SELECT content_sha256 FROM checkpoints WHERE account_id=? AND source_kind=? "
                        "AND source_id=? AND source_principal_id=? AND epoch=? AND seq=?",
                        (c.account_id, c.source_kind, c.source_id, c.source_principal_id,
                         checkpoint["epoch"], checkpoint["seq"]),
                    ).fetchone()
                    if current is None or current["content_sha256"] != evidence.checkpoint_content_sha256:
                        _fail("checkpoint_equivocation", "same immutable checkpoint identity has different content")
                    insert_checkpoint = False
                else:
                    if checkpoint["seq"] != latest["seq"] + 1:
                        _fail("checkpoint_gap", "source checkpoint sequence has a gap")
                    if checkpoint["prev_hash"] != latest["head_hash"]:
                        _fail("checkpoint_parent", "source checkpoint does not extend the latest accepted head")
                    insert_checkpoint = True

            event_id = receipt_id
            next_seq = self.db.execute("SELECT COALESCE(MAX(seq),0)+1 FROM history").fetchone()[0]
            prev_hash = self.db.execute("SELECT hash FROM history ORDER BY seq DESC LIMIT 1").fetchone()
            previous = prev_hash[0] if prev_hash else GENESIS
            event_payload = canonical_json({
                "receipt_id": receipt_id,
                "checkpoint_id": evidence.checkpoint_id,
                "receipt_sha256": receipt_sha,
                "evidence_sha256": evidence.evidence_sha256,
            }).decode("utf-8")
            event_hash = _history_hash(previous, next_seq, event_id, "source_receipt_accepted", event_payload)
            if insert_checkpoint:
                self.db.execute(
                    "INSERT INTO checkpoints(checkpoint_id,account_id,source_kind,source_id,source_principal_id,"
                    "epoch,seq,prev_hash,head_hash,artifact_sha256,coverage,content_sha256) "
                    "VALUES(?,?,?,?,?,?,?,?,?,?,?,?)",
                    (evidence.checkpoint_id, c.account_id, c.source_kind, c.source_id,
                     c.source_principal_id, checkpoint["epoch"], checkpoint["seq"],
                     checkpoint["prev_hash"], checkpoint["head_hash"], evidence.artifact_sha256,
                     evidence.source["coverage"], evidence.checkpoint_content_sha256),
                )
            self.db.execute(
                "INSERT INTO receipts(receipt_id,account_id,request_id,nonce,evidence_sha256,payload_json,"
                "payload_sha256,history_seq) VALUES(?,?,?,?,?,?,?,?)",
                (receipt_id, c.account_id, challenge["request_id"], challenge["nonce"],
                 evidence.evidence_sha256, receipt_json, receipt_sha, next_seq),
            )
            self.db.execute(
                "INSERT INTO history(seq,event_id,kind,payload_json,previous_hash,hash) VALUES(?,?,?,?,?,?)",
                (next_seq, event_id, "source_receipt_accepted", event_payload, previous, event_hash),
            )
            self.db.execute("COMMIT")
            return AcceptedReceipt(receipt_id, evidence.checkpoint_id, accepted_at, artifact)
        except Exception:
            if self.db.in_transaction:
                self.db.execute("ROLLBACK")
            raise

    def _verify_local_history(self) -> None:
        checkpoint_rows = self.db.execute(
            "SELECT * FROM checkpoints ORDER BY account_id,source_kind,source_id,source_principal_id,epoch,seq"
        ).fetchall()
        streams: dict[tuple[str, str, str, str, str], tuple[int, str]] = {}
        for row in checkpoint_rows:
            key = {
                "account_id": row["account_id"],
                "source_kind": row["source_kind"],
                "source_id": row["source_id"],
                "source_principal_id": row["source_principal_id"],
                "epoch": row["epoch"],
                "seq": row["seq"],
                "head_hash": row["head_hash"],
            }
            content = {**key, "prev_hash": row["prev_hash"],
                       "artifact_sha256": row["artifact_sha256"], "coverage": row["coverage"]}
            stream_key = (row["account_id"], row["source_kind"], row["source_id"],
                          row["source_principal_id"], row["epoch"])
            previous = streams.get(stream_key)
            if previous is None:
                if row["seq"] != 1 or row["prev_hash"] != GENESIS:
                    _fail("local_checkpoint_invalid", "stored checkpoint stream does not begin at genesis")
            elif row["seq"] != previous[0] + 1 or row["prev_hash"] != previous[1]:
                _fail("local_checkpoint_invalid", "stored checkpoint stream has a sequence gap or broken parent")
            if (row["checkpoint_id"] != _sha(canonical_json(key))
                    or row["head_hash"] != synthetic_checkpoint_head(
                        row["prev_hash"], row["seq"], row["artifact_sha256"])
                    or row["content_sha256"] != _sha(canonical_json(content))):
                _fail("local_checkpoint_invalid", "stored checkpoint identity or content digest is invalid")
            streams[stream_key] = (row["seq"], row["head_hash"])

        rows = self.db.execute("SELECT * FROM history ORDER BY seq").fetchall()
        previous = GENESIS
        receipt_event_count = 0
        for index, row in enumerate(rows, start=1):
            if row["seq"] != index or row["previous_hash"] != previous:
                _fail("local_history_invalid", "synthetic local history sequence or link is invalid")
            expected = _history_hash(row["previous_hash"], row["seq"], row["event_id"],
                                     row["kind"], row["payload_json"])
            if row["hash"] != expected:
                _fail("local_history_invalid", "synthetic local history hash is invalid")
            body = _parse_canonical_object(row["payload_json"].encode("utf-8"), "local history")
            if row["kind"] != "source_receipt_accepted" or set(body) != {
                    "receipt_id", "checkpoint_id", "receipt_sha256", "evidence_sha256"}:
                _fail("local_history_invalid", "unknown synthetic history event")
            receipt = self.db.execute("SELECT * FROM receipts WHERE receipt_id=?", (body["receipt_id"],)).fetchone()
            if receipt is None or receipt["history_seq"] != row["seq"]:
                _fail("local_history_invalid", "history event does not reference its receipt")
            if (receipt["payload_sha256"] != body["receipt_sha256"]
                    or receipt["payload_sha256"] != _sha(receipt["payload_json"].encode("utf-8"))
                    or receipt["evidence_sha256"] != body["evidence_sha256"]):
                _fail("local_history_invalid", "receipt bytes do not match the append-only history")
            checkpoint = self.db.execute("SELECT * FROM checkpoints WHERE checkpoint_id=?",
                                         (body["checkpoint_id"],)).fetchone()
            if checkpoint is None:
                _fail("local_history_invalid", "receipt references a missing source checkpoint")
            receipt_body = _parse_canonical_object(receipt["payload_json"].encode("utf-8"), "receipt")
            if (receipt_body.get("receipt_id") != body["receipt_id"]
                    or receipt_body.get("checkpoint_id") != body["checkpoint_id"]):
                _fail("local_history_invalid", "receipt and history checkpoint identities differ")
            artifact = _decode_b64(receipt_body.get("artifact_b64"), "receipt artifact")
            source_message = _message_from_dict(receipt_body.get("source_message"), "source message")
            anchor_message = _message_from_dict(receipt_body.get("anchor_message"), "anchor message")
            evidence = self._verify_evidence(
                receipt_body.get("challenge"), artifact, source_message, anchor_message,
                now=_integer(receipt_body.get("accepted_at"), "accepted_at"), live=True)
            if (evidence.evidence_sha256 != receipt_body.get("evidence_sha256")
                    or evidence.checkpoint_id != receipt_body.get("checkpoint_id")
                    or evidence.checkpoint_id != checkpoint["checkpoint_id"]):
                _fail("local_history_invalid", "stored signed evidence does not reproduce its receipt/checkpoint")
            receipt_event_count += 1
            previous = row["hash"]
        if receipt_event_count != self.db.execute("SELECT COUNT(*) FROM receipts").fetchone()[0]:
            _fail("local_history_invalid", "one or more receipts are missing a local history event")

    def verify_store(self) -> bool:
        self._verify_local_history()
        return True

    def historical_replay(self, receipt_id: str) -> HistoricalReceipt:
        """Re-verify a stored receipt at its original acceptance time, never as current."""
        self._verify_local_history()
        row = self.db.execute("SELECT * FROM receipts WHERE receipt_id=?", (receipt_id,)).fetchone()
        if row is None:
            _fail("receipt_missing", "historical receipt does not exist")
        body = _parse_canonical_object(row["payload_json"].encode("utf-8"), "receipt")
        artifact = _decode_b64(body.get("artifact_b64"), "receipt artifact")
        source_message = _message_from_dict(body.get("source_message"), "source message")
        anchor_message = _message_from_dict(body.get("anchor_message"), "anchor message")
        evidence = self._verify_evidence(body["challenge"], artifact, source_message,
                                         anchor_message, now=_integer(body["accepted_at"], "accepted_at"),
                                         live=True)
        if (evidence.evidence_sha256 != body["evidence_sha256"]
                or evidence.checkpoint_id != body["checkpoint_id"]
                or body["receipt_id"] != receipt_id):
            _fail("receipt_invalid", "stored receipt does not reproduce its signed evidence identity")
        return HistoricalReceipt(receipt_id, body["checkpoint_id"], body["accepted_at"], artifact)

    def counts(self) -> dict[str, int]:
        return {
            "checkpoints": self.db.execute("SELECT COUNT(*) FROM checkpoints").fetchone()[0],
            "receipts": self.db.execute("SELECT COUNT(*) FROM receipts").fetchone()[0],
            "history": self.db.execute("SELECT COUNT(*) FROM history").fetchone()[0],
        }

    def close(self) -> None:
        self.db.close()


def _message_from_dict(value: Any, label: str) -> SignedMessage:
    if not isinstance(value, dict) or set(value) != {"payload_b64", "signature_b64"}:
        _fail("receipt_invalid", f"stored {label} envelope is malformed")
    return SignedMessage(_decode_b64(value["payload_b64"], f"{label} payload"),
                         _decode_b64(value["signature_b64"], f"{label} signature"))


def _decode_b64(value: Any, label: str) -> bytes:
    if not isinstance(value, str):
        _fail("receipt_invalid", f"{label} is not base64 text")
    try:
        raw = base64.b64decode(value, validate=True)
    except (ValueError, base64.binascii.Error):
        _fail("receipt_invalid", f"{label} is invalid base64")
    if base64.b64encode(raw).decode("ascii") != value:
        _fail("receipt_invalid", f"{label} is not canonical base64")
    return raw


def _integer(value: Any, label: str) -> int:
    if type(value) is not int:
        _fail("invalid_time_or_sequence", f"{label} must be an integer")
    return value


def _check_fresh(observed_at: int, now: int, max_age: int, skew: int,
                 stale_code: str, future_code: str) -> None:
    if observed_at < now - max_age:
        _fail(stale_code, f"observed state is older than its configured freshness bound")
    if observed_at > now + skew:
        _fail(future_code, "observed state exceeds the configured clock skew")


def _validate_checkpoint(value: Any, expected_epoch: str, artifact_sha256: str) -> dict[str, Any]:
    if not isinstance(value, dict) or set(value) != {"epoch", "seq", "prev_hash", "head_hash"}:
        _fail("invalid_checkpoint", "checkpoint fields are incomplete or unknown")
    if value["epoch"] != expected_epoch:
        _fail("epoch_change", "checkpoint epoch differs from the pinned synthetic epoch")
    seq = _integer(value["seq"], "checkpoint seq")
    if seq < 1:
        _fail("invalid_checkpoint", "checkpoint sequence must be positive")
    for name in ("prev_hash", "head_hash"):
        if not isinstance(value[name], str) or not _SHA256_RE.fullmatch(value[name]):
            _fail("invalid_checkpoint", f"checkpoint {name} must be lowercase SHA-256")
    expected_head = synthetic_checkpoint_head(value["prev_hash"], seq, artifact_sha256)
    if value["head_hash"] != expected_head:
        _fail("checkpoint_hash_mismatch", "head hash does not bind previous head, sequence, and artifact")
    return value


def _history_hash(previous: str, seq: int, event_id: str, kind: str, payload_json: str) -> str:
    return _sha(canonical_json([previous, seq, event_id, kind, payload_json]))
