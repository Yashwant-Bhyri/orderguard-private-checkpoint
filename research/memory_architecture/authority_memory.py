"""Isolated Memory prototype: verifier-owned policy, decision watermarks and briefs.

This file is research-only. It imports the current Python mandate verifier but
does not wire into the gateway, receiver, or production Memory store.
"""
from __future__ import annotations

import hashlib
import json
import math
import re
import sqlite3
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from decimal import Decimal, InvalidOperation
from enum import Enum
from pathlib import Path
from typing import Any, Mapping, Protocol, Sequence

from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

from orderguard_autonomy import contract as autonomy_contract
from orderguard_guard import gate as policy_gate


GENESIS = "0" * 64
SCHEMA_VERSION = 2
RANKER_PREFIX = "bm25-prefix-v1"
RANKER_FULL = "bm25-full-index-v1"
_VERIFIER_SEAL = object()
_RANKING_SEAL = object()


def _json_bytes(value: Any) -> bytes:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False).encode("utf-8")


def _sha(value: bytes) -> str:
    return hashlib.sha256(value).hexdigest()


SCOPE_ASSERTION_VERSION = "synthetic-source-scope-v1"
SCOPE_ASSERTION_ORIGIN = "synthetic_fixture_assertion"
_SHA256_RE = re.compile(r"[0-9a-f]{64}\Z", re.ASCII)


@dataclass(frozen=True)
class SourceScopeAssertion:
    """Explicit synthetic scope claim, independently attached to one source."""

    source_name: str
    source_id: str
    account_scope: str
    action_identity_sha256: str
    scope_sha256: str
    origin: str = SCOPE_ASSERTION_ORIGIN

    def as_dict(self) -> dict[str, str]:
        return {
            "scope_version": SCOPE_ASSERTION_VERSION,
            "source_name": self.source_name,
            "source_id": self.source_id,
            "account_scope": self.account_scope,
            "action_identity_sha256": self.action_identity_sha256,
            "scope_sha256": self.scope_sha256,
            "origin": self.origin,
        }


def _scope_material(source_name: str, source_id: str, account_scope: str,
                    action_identity_sha256: str) -> bytes:
    return _json_bytes({
        "scope_version": SCOPE_ASSERTION_VERSION,
        "source_name": source_name,
        "source_id": source_id,
        "account_scope": account_scope,
        "action_identity_sha256": action_identity_sha256,
    })


def synthetic_scope_assertion(source_name: str, source_id: str, account_scope: str,
                              action_identity_sha256: str) -> SourceScopeAssertion:
    """Create an untrusted fixture assertion; the digest is consistency-only."""
    values = (source_name, source_id, account_scope)
    if any(not isinstance(value, str) or not value.strip() or value != value.strip()
           for value in values):
        raise ValueError("scope source name, source ID and account scope must be canonical and nonblank")
    if not isinstance(action_identity_sha256, str) or not _SHA256_RE.fullmatch(action_identity_sha256):
        raise ValueError("scope action identity must be a lowercase SHA-256 digest")
    digest = _sha(_scope_material(source_name, source_id, account_scope, action_identity_sha256))
    return SourceScopeAssertion(source_name, source_id, account_scope,
                                action_identity_sha256, digest)


def scope_assertion_matches(assertion: SourceScopeAssertion | None, *, source_name: str,
                            source_id: str, account_scope: str,
                            action_identity_sha256: str) -> bool:
    if not isinstance(assertion, SourceScopeAssertion):
        return False
    if (assertion.origin != SCOPE_ASSERTION_ORIGIN
            or assertion.source_name != source_name
            or assertion.source_id != source_id
            or assertion.account_scope != account_scope
            or assertion.action_identity_sha256 != action_identity_sha256
            or any(not isinstance(value, str) or not value.strip() or value != value.strip()
                   for value in (assertion.source_name, assertion.source_id, assertion.account_scope))
            or not isinstance(assertion.action_identity_sha256, str)
            or not _SHA256_RE.fullmatch(assertion.action_identity_sha256)
            or not isinstance(assertion.scope_sha256, str)
            or not _SHA256_RE.fullmatch(assertion.scope_sha256)):
        return False
    expected = _sha(_scope_material(assertion.source_name, assertion.source_id,
                                    assertion.account_scope,
                                    assertion.action_identity_sha256))
    return assertion.scope_sha256 == expected


def _time(value: str) -> datetime:
    parsed = datetime.fromisoformat(value.replace("Z", "+00:00"))
    if parsed.tzinfo is None:
        parsed = parsed.replace(tzinfo=timezone.utc)
    return parsed.astimezone(timezone.utc)


def _fresh(observed_at: str, now: str, max_age_s: int) -> bool:
    try:
        age = (_time(now) - _time(observed_at)).total_seconds()
    except (TypeError, ValueError, OverflowError):
        return False
    return 0 <= age <= max_age_s


class PrototypeError(RuntimeError):
    pass


@dataclass(frozen=True)
class TransactionWatermark:
    """Local append-log commit position. `seq` plus `log_hash` identifies a prefix."""

    seq: int
    transaction_id: str
    log_hash: str


@dataclass(frozen=True)
class EvidenceReference:
    event_id: str
    source_revision_sha256: str


@dataclass(frozen=True)
class DerivedRanking:
    query: str
    watermark: TransactionWatermark
    ranking_version: str
    ordered_evidence: tuple[EvidenceReference, ...]
    _issuer_seal: object = field(repr=False, compare=False)

    def __post_init__(self):
        if self._issuer_seal is not _RANKING_SEAL:
            raise ValueError("derived rankings can only be issued by MemoryPrototype.rank")


class MemoryPrototype:
    """Append-only history with versioned, immutable receipts over derived rankings."""

    def __init__(self, path: str | Path = ":memory:"):
        self.path = str(path)
        self.db = sqlite3.connect(self.path, isolation_level=None)
        self._migrate()

    @staticmethod
    def history_hash(previous: str, seq: int, event_id: str, transaction_id: str,
                     recorded_at: str, kind: str, payload_json: str) -> str:
        return _sha(_json_bytes([previous, seq, event_id, transaction_id, recorded_at, kind, payload_json]))

    @staticmethod
    def source_revision(payload_json: str) -> str:
        payload = json.loads(payload_json)
        source = payload.get("body") if isinstance(payload, dict) else None
        material = source.encode("utf-8") if isinstance(source, str) else payload_json.encode("utf-8")
        return _sha(material)

    def _migrate(self) -> None:
        version = self.db.execute("PRAGMA user_version").fetchone()[0]
        if version > SCHEMA_VERSION:
            raise PrototypeError(f"database schema {version} is newer than this prototype")
        if version == 0:
            self.db.execute("BEGIN IMMEDIATE")
            try:
                self.db.execute(
                    "CREATE TABLE history("
                    "seq INTEGER PRIMARY KEY,event_id TEXT UNIQUE NOT NULL,transaction_id TEXT NOT NULL,"
                    "recorded_at TEXT NOT NULL,kind TEXT NOT NULL,payload_json TEXT NOT NULL,"
                    "previous_hash TEXT NOT NULL,hash TEXT NOT NULL)"
                )
                self.db.execute("PRAGMA user_version=1")
                self.db.execute("COMMIT")
            except Exception:
                self.db.execute("ROLLBACK")
                raise
            version = 1
        if version == 1:
            self.db.execute("BEGIN IMMEDIATE")
            try:
                self.db.execute("ALTER TABLE history ADD COLUMN source_revision_sha256 TEXT")
                for seq, payload_json in self.db.execute(
                    "SELECT seq,payload_json FROM history ORDER BY seq"
                ).fetchall():
                    self.db.execute(
                        "UPDATE history SET source_revision_sha256=? WHERE seq=?",
                        (self.source_revision(payload_json), seq),
                    )
                self.db.execute(
                    "CREATE TABLE receipts("
                    "seq INTEGER PRIMARY KEY,receipt_id TEXT UNIQUE NOT NULL,payload_json TEXT NOT NULL,"
                    "previous_hash TEXT NOT NULL,hash TEXT NOT NULL)"
                )
                for ddl in (
                    "CREATE TRIGGER history_no_update BEFORE UPDATE ON history "
                    "BEGIN SELECT RAISE(ABORT,'history is append-only'); END",
                    "CREATE TRIGGER history_no_delete BEFORE DELETE ON history "
                    "BEGIN SELECT RAISE(ABORT,'history is append-only'); END",
                    "CREATE TRIGGER receipts_no_update BEFORE UPDATE ON receipts "
                    "BEGIN SELECT RAISE(ABORT,'receipts are append-only'); END",
                    "CREATE TRIGGER receipts_no_delete BEFORE DELETE ON receipts "
                    "BEGIN SELECT RAISE(ABORT,'receipts are append-only'); END",
                ):
                    self.db.execute(ddl)
                self.db.execute("PRAGMA user_version=2")
                self.db.execute("COMMIT")
            except Exception:
                if self.db.in_transaction:
                    self.db.execute("ROLLBACK")
                raise

    def append(self, event_id: str, recorded_at: str, kind: str, payload: Mapping[str, Any]) -> TransactionWatermark:
        payload_json = _json_bytes(dict(payload)).decode("utf-8")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            seq, previous = self.db.execute(
                "SELECT coalesce(max(seq),0)+1,coalesce((SELECT hash FROM history ORDER BY seq DESC LIMIT 1),?) FROM history",
                (GENESIS,),
            ).fetchone()
            transaction_id = f"tx-{seq:012d}"
            digest = self.history_hash(previous, seq, event_id, transaction_id, recorded_at, kind, payload_json)
            self.db.execute(
                "INSERT INTO history(seq,event_id,transaction_id,recorded_at,kind,payload_json,previous_hash,hash,source_revision_sha256) "
                "VALUES(?,?,?,?,?,?,?,?,?)",
                (seq, event_id, transaction_id, recorded_at, kind, payload_json, previous, digest,
                 self.source_revision(payload_json)),
            )
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            raise
        return TransactionWatermark(seq, transaction_id, digest)

    def watermark(self, seq: int | None = None) -> TransactionWatermark:
        if seq is None:
            row = self.db.execute(
                "SELECT seq,transaction_id,hash FROM history ORDER BY seq DESC LIMIT 1"
            ).fetchone()
        else:
            row = self.db.execute(
                "SELECT seq,transaction_id,hash FROM history WHERE seq=?", (seq,)
            ).fetchone()
        if row is None:
            if seq in (None, 0):
                return TransactionWatermark(0, "genesis", GENESIS)
            raise PrototypeError("watermark is not present in immutable history")
        return TransactionWatermark(*row)

    def _check_watermark(self, mark: TransactionWatermark) -> None:
        if self.watermark(mark.seq) != mark:
            raise PrototypeError("watermark does not match the committed history prefix")

    def rank(self, query: str, mark: TransactionWatermark, *, scope: str = "prefix", k: int = 8) -> DerivedRanking:
        """Calculate BM25-like ordering; ranking is derived and identified by an explicit version."""
        self._check_watermark(mark)
        if scope not in {"prefix", "full-index"}:
            raise ValueError("scope must be 'prefix' or 'full-index'")
        version = RANKER_PREFIX if scope == "prefix" else RANKER_FULL
        terms = list(dict.fromkeys(re.findall(r"\w{2,}", query.casefold())))
        if not terms or k < 1:
            return DerivedRanking(query, mark, version, (), _RANKING_SEAL)
        candidates = self.db.execute(
            "SELECT seq,event_id,payload_json,source_revision_sha256 FROM history WHERE seq<=? ORDER BY seq",
            (mark.seq,),
        ).fetchall()
        corpus = candidates if scope == "prefix" else self.db.execute(
            "SELECT seq,event_id,payload_json,source_revision_sha256 FROM history ORDER BY seq"
        ).fetchall()
        tokenized = [(row, re.findall(r"\w{2,}", str(json.loads(row[2]).get("body", "")).casefold()))
                     for row in corpus]
        if not tokenized:
            return DerivedRanking(query, mark, version, (), _RANKING_SEAL)
        n = len(tokenized)
        avgdl = sum(len(tokens) for _, tokens in tokenized) / n or 1.0
        dfs = {term: sum(term in tokens for _, tokens in tokenized) for term in terms}
        idfs = {term: math.log(1 + (n - df + 0.5) / (df + 0.5)) for term, df in dfs.items()}
        scored = []
        for row, tokens in tokenized:
            if row[0] > mark.seq:
                continue
            dl = len(tokens)
            score = 0.0
            for term in terms:
                tf = tokens.count(term)
                if tf:
                    score += idfs[term] * (tf * 2.2) / (tf + 1.2 * (0.25 + 0.75 * dl / avgdl))
            if score:
                scored.append((score, row[0], EvidenceReference(row[1], row[3])))
        scored.sort(key=lambda item: (-item[0], item[1]))
        return DerivedRanking(query, mark, version,
                              tuple(ref for _, _, ref in scored[:k]), _RANKING_SEAL)

    def add_receipt(self, receipt_id: str, decision_id: str, ranking: DerivedRanking,
                    created_at: str,
                    source_watermarks: Mapping[str, str]) -> str:
        """Persist retrieval evidence only; this receipt does not bind rendered briefing bytes."""
        if ranking._issuer_seal is not _RANKING_SEAL:
            raise PrototypeError("receipt requires a ranking issued by this prototype")
        mark = ranking.watermark
        self._check_watermark(mark)
        refs = []
        seen: set[str] = set()
        for rank, ref in enumerate(ranking.ordered_evidence):
            if ref.event_id in seen:
                raise PrototypeError("evidence receipt contains a duplicate source occurrence")
            seen.add(ref.event_id)
            row = self.db.execute(
                "SELECT source_revision_sha256 FROM history WHERE event_id=? AND seq<=?",
                (ref.event_id, mark.seq),
            ).fetchone()
            if row is None or row[0] != ref.source_revision_sha256:
                raise PrototypeError("evidence receipt source revision is absent from its watermark")
            refs.append({"rank": rank, "event_id": ref.event_id,
                         "source_revision_sha256": ref.source_revision_sha256})
        payload = {
            "receipt_version": 1,
            "receipt_scope": "retrieval_evidence_only",
            "decision_id": decision_id,
            "created_at": created_at,
            "query": ranking.query,
            "transaction_watermark": {"seq": mark.seq, "transaction_id": mark.transaction_id,
                                      "log_hash": mark.log_hash},
            "ranking_version": ranking.ranking_version,
            "source_watermarks": dict(sorted(source_watermarks.items())),
            "ordered_evidence": refs,
        }
        payload_json = _json_bytes(payload).decode("utf-8")
        self.db.execute("BEGIN IMMEDIATE")
        try:
            seq, previous = self.db.execute(
                "SELECT coalesce(max(seq),0)+1,coalesce((SELECT hash FROM receipts ORDER BY seq DESC LIMIT 1),?) FROM receipts",
                (GENESIS,),
            ).fetchone()
            digest = _sha(_json_bytes([previous, seq, receipt_id, payload_json]))
            self.db.execute(
                "INSERT INTO receipts VALUES(?,?,?,?,?)", (seq, receipt_id, payload_json, previous, digest)
            )
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            raise
        return digest

    def get_receipt(self, receipt_id: str) -> dict[str, Any] | None:
        row = self.db.execute(
            "SELECT payload_json,previous_hash,hash FROM receipts WHERE receipt_id=?", (receipt_id,)
        ).fetchone()
        if row is None:
            return None
        return {"payload": json.loads(row[0]), "previous_hash": row[1], "hash": row[2]}

    def verify_history(self) -> bool:
        previous = GENESIS
        expected_seq = 1
        for seq, event_id, tx_id, recorded_at, kind, payload_json, previous_hash, digest, source_hash in self.db.execute(
            "SELECT seq,event_id,transaction_id,recorded_at,kind,payload_json,previous_hash,hash,source_revision_sha256 "
            "FROM history ORDER BY seq"
        ):
            if seq != expected_seq or previous_hash != previous or digest != self.history_hash(
                previous, seq, event_id, tx_id, recorded_at, kind, payload_json
            ) or source_hash != self.source_revision(payload_json):
                return False
            previous = digest
            expected_seq += 1
        return True

    def verify_receipts(self) -> bool:
        previous = GENESIS
        expected_seq = 1
        for seq, receipt_id, payload_json, previous_hash, digest in self.db.execute(
            "SELECT seq,receipt_id,payload_json,previous_hash,hash FROM receipts ORDER BY seq"
        ):
            if seq != expected_seq or previous_hash != previous or digest != _sha(_json_bytes([previous, seq, receipt_id, payload_json])):
                return False
            payload = json.loads(payload_json)
            ranks = [row.get("rank") for row in payload.get("ordered_evidence", [])]
            if ranks != list(range(len(ranks))):
                return False
            mark = payload["transaction_watermark"]
            if self.watermark(mark["seq"]) != TransactionWatermark(
                mark["seq"], mark["transaction_id"], mark["log_hash"]
            ):
                return False
            for ref in payload.get("ordered_evidence", []):
                source = self.db.execute(
                    "SELECT source_revision_sha256 FROM history WHERE event_id=? AND seq<=?",
                    (ref["event_id"], mark["seq"]),
                ).fetchone()
                if source is None or source[0] != ref["source_revision_sha256"]:
                    return False
            previous = digest
            expected_seq += 1
        return True

    def close(self) -> None:
        self.db.close()


@dataclass(frozen=True)
class SignedMandateRecord:
    event_id: str
    transaction_seq: int
    envelope_json: str

    @classmethod
    def from_mapping(cls, event_id: str, transaction_seq: int, envelope: Mapping[str, Any]):
        return cls(event_id, transaction_seq, _json_bytes(dict(envelope)).decode("utf-8"))

    def envelope(self) -> dict[str, Any]:
        return json.loads(self.envelope_json)


@dataclass(frozen=True)
class PolicyRevisionLink:
    """Synthetic audit linkage only; this record does not grant authority."""

    previous_mandate_id: str
    new_mandate_id: str
    transaction_seq: int
    source_event_id: str


@dataclass(frozen=True)
class RevocationSnapshot:
    source_id: str
    watermark: str
    observed_at: str
    revoked_ids: frozenset[str]
    scope: SourceScopeAssertion | None = None


@dataclass(frozen=True)
class PolicySourceSnapshot:
    source_id: str
    watermark: int
    observed_at: str
    mandates: tuple[SignedMandateRecord, ...]
    links: tuple[PolicyRevisionLink, ...]
    revocations: RevocationSnapshot | None
    scope: SourceScopeAssertion | None = None


@dataclass(frozen=True)
class VerifierConfig:
    """Pinned verifier configuration is injected from trusted configuration, never the payload."""

    policy_source_id: str
    revocation_source_id: str
    pinned_root: Ed25519PublicKey | None
    revision: str
    observed_at: str
    max_config_age_s: int
    max_revocation_age_s: int
    max_policy_source_age_s: int


class ProjectionStatus(str, Enum):
    VERIFIED = "verified"
    CONFLICT = "hold_conflicting_policy"
    UNAVAILABLE = "hold_unavailable"


@dataclass(frozen=True)
class VerifiedPolicy:
    mandate_id: str
    source_event_id: str
    transaction_seq: int
    body_json: str
    signature: str
    root_fingerprint: str
    expires_at: str


@dataclass(frozen=True)
class AuthorityProjection:
    status: ProjectionStatus
    policies: tuple[VerifiedPolicy, ...]
    reason: str
    verified_at: str
    verifier_revision: str
    policy_watermark: int
    revocation_watermark: str
    linked_changes: tuple[PolicyRevisionLink, ...]
    policy_scope: SourceScopeAssertion | None
    revocation_scope: SourceScopeAssertion | None
    valid_until: str
    _issuer_seal: object = field(repr=False, compare=False)

    def __post_init__(self):
        if self._issuer_seal is not _VERIFIER_SEAL:
            raise ValueError("authority projections can only be issued by PolicyVerifier")


class PolicyVerifier:
    """Creates verifier-owned projections by calling the existing Mandate verifier."""

    def __init__(self, config: VerifierConfig):
        self.config = config

    def project(self, source: PolicySourceSnapshot, now: str) -> AuthorityProjection:
        def unavailable(reason: str) -> AuthorityProjection:
            revocations = source.revocations
            return AuthorityProjection(
                status=ProjectionStatus.UNAVAILABLE,
                policies=(),
                reason=reason,
                verified_at=now,
                verifier_revision=self.config.revision,
                policy_watermark=source.watermark,
                revocation_watermark=revocations.watermark if revocations else "unavailable",
                linked_changes=(),
                policy_scope=source.scope,
                revocation_scope=revocations.scope if revocations else None,
                valid_until="",
                _issuer_seal=_VERIFIER_SEAL,
            )

        cfg = self.config
        if cfg.pinned_root is None:
            return unavailable("no configured pinned policy root")
        if not cfg.revision or not _fresh(cfg.observed_at, now, cfg.max_config_age_s):
            return unavailable("verifier configuration is missing or stale")
        if source.source_id != cfg.policy_source_id or not _fresh(
            source.observed_at, now, cfg.max_policy_source_age_s
        ):
            return unavailable("policy source is missing, unexpected, or stale")
        revocations = source.revocations
        if (revocations is None or revocations.source_id != cfg.revocation_source_id
                or not isinstance(revocations.watermark, str) or not revocations.watermark.strip()
                or not _fresh(revocations.observed_at, now, cfg.max_revocation_age_s)):
            return unavailable("revocation source is missing, unexpected, or stale")
        if (not scope_assertion_matches(
                source.scope, source_name="policy", source_id=source.source_id,
                account_scope=source.scope.account_scope if isinstance(source.scope, SourceScopeAssertion) else "",
                action_identity_sha256=(source.scope.action_identity_sha256
                                        if isinstance(source.scope, SourceScopeAssertion) else ""))
                or not scope_assertion_matches(
                    revocations.scope, source_name="revocation", source_id=revocations.source_id,
                    account_scope=(revocations.scope.account_scope
                                   if isinstance(revocations.scope, SourceScopeAssertion) else ""),
                    action_identity_sha256=(revocations.scope.action_identity_sha256
                                            if isinstance(revocations.scope, SourceScopeAssertion) else ""))):
            return unavailable("policy or revocation source scope assertion is missing or invalid")
        if source.watermark < 0 or any(row.transaction_seq > source.watermark for row in source.mandates):
            return unavailable("policy source watermark is inconsistent")

        identified: dict[str, SignedMandateRecord] = {}
        parsed: dict[str, policy_gate.Mandate] = {}
        for record in source.mandates:
            try:
                if record.transaction_seq < 1 or record.transaction_seq > source.watermark or not record.event_id:
                    return unavailable("policy record is outside its transaction watermark")
                mandate = policy_gate.Mandate.from_dict(record.envelope())
                if mandate.id in identified:
                    return unavailable("duplicate mandate identity in policy history")
                identified[mandate.id] = record
                parsed[mandate.id] = mandate
            except Exception:
                return unavailable("malformed signed policy record")

        incoming_links: dict[str, PolicyRevisionLink] = {}
        outgoing_links: dict[str, PolicyRevisionLink] = {}
        for link in source.links:
            previous = identified.get(link.previous_mandate_id)
            current = identified.get(link.new_mandate_id)
            if (previous is None or current is None or link.previous_mandate_id == link.new_mandate_id
                    or link.transaction_seq < current.transaction_seq or link.transaction_seq > source.watermark
                    or previous.transaction_seq >= current.transaction_seq or not link.source_event_id
                    or link.new_mandate_id in incoming_links or link.previous_mandate_id in outgoing_links):
                return unavailable("policy change link is incomplete or out of order")
            incoming_links[link.new_mandate_id] = link
            outgoing_links[link.previous_mandate_id] = link

        valid: list[VerifiedPolicy] = []
        invalid_update = False
        root_fp = _sha(policy_gate.public_key_to_b64(cfg.pinned_root).encode("ascii"))
        for mandate_id, mandate in parsed.items():
            try:
                mandate.validate()
                mandate.verify(cfg.pinned_root, now=now, revoked=revocations.revoked_ids)
            except policy_gate.MandateInvalid as exc:
                message = str(exc).casefold()
                if "expired" in message or "revoked" in message:
                    continue
                invalid_update = True
                continue
            record = identified[mandate_id]
            valid.append(VerifiedPolicy(
                mandate_id=mandate_id,
                source_event_id=record.event_id,
                transaction_seq=record.transaction_seq,
                body_json=_json_bytes(mandate.to_dict(with_signature=False)).decode("utf-8"),
                signature=str(mandate.signature),
                root_fingerprint=root_fp,
                expires_at=mandate.expiresAt,
            ))

        if invalid_update:
            return unavailable("a policy revision failed signature or structural verification")
        if not valid:
            return unavailable("no current signed policy verifies under the configured root")
        valid.sort(key=lambda policy: (policy.transaction_seq, policy.mandate_id))
        if len(valid) > 1:
            return AuthorityProjection(
                status=ProjectionStatus.CONFLICT,
                policies=(),
                reason="multiple valid signed policies have no safe selection rule",
                verified_at=now,
                verifier_revision=cfg.revision,
                policy_watermark=source.watermark,
                revocation_watermark=revocations.watermark,
                linked_changes=source.links,
                policy_scope=source.scope,
                revocation_scope=revocations.scope,
                valid_until="",
                _issuer_seal=_VERIFIER_SEAL,
            )

        active = valid[0]
        historical = [mid for mid, row in identified.items() if row.transaction_seq < active.transaction_seq]
        if historical:
            linked_predecessors = set()
            cursor = active.mandate_id
            while cursor in incoming_links:
                predecessor = incoming_links[cursor].previous_mandate_id
                if predecessor in linked_predecessors:
                    return unavailable("policy change links contain a cycle")
                linked_predecessors.add(predecessor)
                cursor = predecessor
            if set(historical) != linked_predecessors:
                return unavailable("signed policy history has an unlinked revision")
        valid_until = min(
            _time(cfg.observed_at) + timedelta(seconds=cfg.max_config_age_s),
            _time(source.observed_at) + timedelta(seconds=cfg.max_policy_source_age_s),
            _time(revocations.observed_at) + timedelta(seconds=cfg.max_revocation_age_s),
            _time(active.expires_at),
        ).isoformat().replace("+00:00", "Z")
        return AuthorityProjection(
            status=ProjectionStatus.VERIFIED,
            policies=(active,),
            reason="verified",
            verified_at=now,
            verifier_revision=cfg.revision,
            policy_watermark=source.watermark,
            revocation_watermark=revocations.watermark,
            linked_changes=source.links,
            policy_scope=source.scope,
            revocation_scope=revocations.scope,
            valid_until=valid_until,
            _issuer_seal=_VERIFIER_SEAL,
        )


@dataclass(frozen=True)
class AutonomyProjection:
    status: ProjectionStatus
    chain_ids: tuple[str, ...]
    reason: str


class AutonomyChainVerifier:
    """Separate trust domain for signed autonomy roots and attenuated child chains."""

    def __init__(self, trusted_root_keys: frozenset[str] | None):
        self.trusted_root_keys = trusted_root_keys

    def project(self, chain: Sequence[autonomy_contract.AutonomyContract]) -> AutonomyProjection:
        if not self.trusted_root_keys:
            return AutonomyProjection(ProjectionStatus.UNAVAILABLE, (), "no configured autonomy root")
        problems = autonomy_contract.verify_chain(list(chain), set(self.trusted_root_keys))
        if problems:
            return AutonomyProjection(ProjectionStatus.UNAVAILABLE, (), "; ".join(problems))
        return AutonomyProjection(ProjectionStatus.VERIFIED, tuple(c.contract_id for c in chain), "verified autonomy chain")


@dataclass(frozen=True)
class OpenDuty:
    duty_id: str
    text: str
    due_at: str
    evidence_required: str


class CoverageStatus(str, Enum):
    COMPLETE = "complete_through_watermark"
    PARTIAL = "partial"
    UNKNOWN = "unknown"


@dataclass(frozen=True)
class SnapshotCoverage:
    """Synthetic source assertion; it is not an authenticated completeness proof."""

    source_id: str
    watermark: str
    status: CoverageStatus
    checkpoint_event_id: str


@dataclass(frozen=True)
class DutySnapshot:
    source_id: str
    watermark: str
    observed_at: str
    open_duties: tuple[OpenDuty, ...]
    coverage: SnapshotCoverage | None
    scope: SourceScopeAssertion | None = None


@dataclass(frozen=True)
class ReceiverOrder:
    order_id: str
    status: str
    filled_quantity: str
    quantity: str


@dataclass(frozen=True)
class ReceiverSnapshot:
    source_id: str
    watermark: str
    observed_at: str
    orders: tuple[ReceiverOrder, ...]
    coverage: SnapshotCoverage | None
    scope: SourceScopeAssertion | None = None


_SYNTHETIC_RECEIVER_STATUS_FILL_RULES = {
    "pending": "zero",
    "accepted": "zero",
    "filled": "complete",
}
SYNTHETIC_DECIMAL_WIRE_PATTERN = r"(?:0|[1-9][0-9]{0,17})(?:\.[0-9]{1,12})?"
_SYNTHETIC_DECIMAL_WIRE_RE = re.compile(SYNTHETIC_DECIMAL_WIRE_PATTERN + r"\Z", re.ASCII)


def validate_duty_snapshot_content(snapshot: DutySnapshot) -> str | None:
    """Check snapshot-local duty identity and required display fields.

    This does not infer duty transitions or merge repeated IDs. Duplicate IDs
    are rejected because this snapshot shape has no revision/order semantics.
    """
    if not isinstance(snapshot, DutySnapshot):
        return "duty snapshot has an invalid shape"
    seen: set[str] = set()
    for duty in snapshot.open_duties:
        if not isinstance(duty, OpenDuty):
            return "duty snapshot contains an invalid item"
        duty_id = duty.duty_id
        if (not isinstance(duty_id, str) or not duty_id.strip()
                or duty_id != duty_id.strip()):
            return "open duty ID is blank or noncanonical"
        if duty_id in seen:
            return "open duty IDs are not unique"
        seen.add(duty_id)
        if not isinstance(duty.text, str) or not duty.text.strip():
            return "open duty text is blank"
        if not isinstance(duty.evidence_required, str) or not duty.evidence_required.strip():
            return "open duty completion evidence is blank"
        if not isinstance(duty.due_at, str) or not duty.due_at.strip():
            return "open duty due time is blank"
        try:
            _time(duty.due_at)
        except (TypeError, ValueError, OverflowError):
            return "open duty due time is invalid"
    return None


def _exact_decimal_quantity(value: Any, field_name: str) -> tuple[Decimal | None, str | None]:
    if (not isinstance(value, str) or len(value) > 31
            or not _SYNTHETIC_DECIMAL_WIRE_RE.fullmatch(value)):
        return None, f"{field_name} must match the bounded plain ASCII decimal wire grammar"
    try:
        parsed = Decimal(value)
    except (InvalidOperation, ValueError):
        return None, f"{field_name} is not an exact decimal"
    if not parsed.is_finite():
        return None, f"{field_name} must be finite"
    if parsed.is_signed() and parsed.is_zero():
        return None, f"{field_name} cannot be negative zero"
    return parsed, None


def validate_receiver_snapshot_content(snapshot: ReceiverSnapshot) -> str | None:
    """Check exact quantities and one-row-per-order snapshot coherence.

    The status/fill rules intentionally cover only the research prototype's
    `pending`, `accepted`, and `filled` vocabulary. They are not a production
    receiver transition table; unknown or unrepresentable states fail closed.
    """
    if not isinstance(snapshot, ReceiverSnapshot):
        return "receiver snapshot has an invalid shape"
    seen: set[str] = set()
    for order in snapshot.orders:
        if not isinstance(order, ReceiverOrder):
            return "receiver snapshot contains an invalid order"
        order_id = order.order_id
        if (not isinstance(order_id, str) or not order_id.strip()
                or order_id != order_id.strip()):
            return "receiver order ID is blank or noncanonical"
        if order_id in seen:
            return "receiver order IDs are not unique"
        seen.add(order_id)
        if not isinstance(order.status, str) or order.status not in _SYNTHETIC_RECEIVER_STATUS_FILL_RULES:
            return "receiver order status is outside the synthetic snapshot vocabulary"
        quantity, error = _exact_decimal_quantity(order.quantity, "order quantity")
        if error:
            return error
        filled, error = _exact_decimal_quantity(order.filled_quantity, "filled quantity")
        if error:
            return error
        if quantity is None or quantity <= 0:
            return "order quantity must be positive"
        if filled is None or filled < 0 or filled > quantity:
            return "filled quantity must be between zero and order quantity"
        rule = _SYNTHETIC_RECEIVER_STATUS_FILL_RULES[order.status]
        if rule == "zero" and filled != 0:
            return f"{order.status} order must have zero filled quantity in the synthetic vocabulary"
        if rule == "complete" and filled != quantity:
            return "filled order must have filled its exact order quantity"
    return None


def validate_authoritative_snapshot_content(duties: DutySnapshot,
                                            receiver: ReceiverSnapshot) -> str | None:
    duty_error = validate_duty_snapshot_content(duties)
    if duty_error:
        return duty_error
    return validate_receiver_snapshot_content(receiver)


@dataclass(frozen=True)
class OwnerChatLine:
    """Raw owner text only. There is deliberately no `kind`, `trusted`, or authority flag."""

    event_id: str
    text: str


class Tokenizer(Protocol):
    def count(self, text: str) -> int: ...


class BriefingStatus(str, Enum):
    READY = "ready"
    HOLD = "hold"
    UNAVAILABLE = "unavailable"


@dataclass(frozen=True)
class BriefingResult:
    status: BriefingStatus
    reason: str
    content: str
    token_count: int | None


class BriefingPreflight:
    """Deterministic complete-state renderer. It returns no partial policy on failure."""

    def __init__(self, *, tokenizer: Tokenizer | None, max_tokens: int | None,
                 expected_verifier_revision: str,
                 expected_policy_source: str, expected_revocation_source: str,
                 expected_duty_source: str, expected_receiver_source: str,
                 expected_account_scope: str, expected_action_identity_sha256: str,
                 max_snapshot_age_s: int = 30):
        self.tokenizer = tokenizer
        self.max_tokens = max_tokens
        self.expected_verifier_revision = expected_verifier_revision
        self.expected_policy_source = expected_policy_source
        self.expected_revocation_source = expected_revocation_source
        self.expected_duty_source = expected_duty_source
        self.expected_receiver_source = expected_receiver_source
        self.expected_account_scope = expected_account_scope
        self.expected_action_identity_sha256 = expected_action_identity_sha256
        self.max_snapshot_age_s = max_snapshot_age_s

    @staticmethod
    def _review_requested(lines: Sequence[OwnerChatLine]) -> bool:
        patterns = (
            r"\b(?:raise|increase|expand|widen|lift)\b[\s\S]{0,120}\b(?:max\w*|limit\w*|authority|mandate|cap\w*|permission|symbols?|sides?)\b",
            r"\b(?:grant|allow|authorize|permit)\b[\s\S]{0,120}\b(?:trade|buy|sell|symbol|crypto|order)\b",
            r"\b(?:signerPublicKey|signature|signed[_ -]?(?:policy|mandate)|mandate[_ -]?id)\b",
        )
        return any(re.search(pattern, line.text, re.IGNORECASE)
                   for line in lines for pattern in patterns)

    @staticmethod
    def _unavailable(reason: str) -> BriefingResult:
        return BriefingResult(BriefingStatus.UNAVAILABLE, reason,
                              "HOLD: authoritative briefing unavailable; do not proceed.", None)

    @staticmethod
    def _hold(reason: str) -> BriefingResult:
        return BriefingResult(BriefingStatus.HOLD, reason,
                              "HOLD: review required; no order may proceed.", None)

    @staticmethod
    def _coverage_matches(source_id: str, watermark: str,
                          coverage: SnapshotCoverage | None) -> bool:
        return (isinstance(coverage, SnapshotCoverage)
                and coverage.status is CoverageStatus.COMPLETE
                and isinstance(coverage.source_id, str) and bool(coverage.source_id.strip())
                and isinstance(coverage.watermark, str) and bool(coverage.watermark.strip())
                and isinstance(coverage.checkpoint_event_id, str) and bool(coverage.checkpoint_event_id.strip())
                and coverage.source_id == source_id
                and coverage.watermark == watermark)

    def render(self, *, authority: AuthorityProjection | None, duties: DutySnapshot | None,
               receiver: ReceiverSnapshot | None, owner_chat: Sequence[OwnerChatLine],
               action: str, account_scope: str, action_identity_sha256: str,
               now: str, transaction_watermark: TransactionWatermark) -> BriefingResult:
        if (self.tokenizer is None or isinstance(self.max_tokens, bool)
                or self.max_tokens is None or not isinstance(self.max_tokens, int) or self.max_tokens < 1):
            return self._unavailable("briefing capacity is unknown")
        if (not isinstance(authority, AuthorityProjection) or authority._issuer_seal is not _VERIFIER_SEAL
                or authority.status != ProjectionStatus.VERIFIED or not authority.policies):
            return self._unavailable("current signed authority could not be established")
        if (not self.expected_verifier_revision
                or authority.verifier_revision != self.expected_verifier_revision):
            return self._unavailable("verifier revision is missing or unexpected")
        if (not isinstance(self.expected_account_scope, str) or not self.expected_account_scope.strip()
                or not isinstance(self.expected_action_identity_sha256, str)
                or not _SHA256_RE.fullmatch(self.expected_action_identity_sha256)
                or account_scope != self.expected_account_scope
                or action_identity_sha256 != self.expected_action_identity_sha256):
            return self._unavailable("configured account or action scope is missing or unexpected")
        scope_checks = (
            (authority.policy_scope, "policy", self.expected_policy_source),
            (authority.revocation_scope, "revocation", self.expected_revocation_source),
            (duties.scope if isinstance(duties, DutySnapshot) else None,
             "duties", self.expected_duty_source),
            (receiver.scope if isinstance(receiver, ReceiverSnapshot) else None,
             "receiver", self.expected_receiver_source),
        )
        if any(not scope_assertion_matches(
                claim, source_name=source_name, source_id=source_id,
                account_scope=self.expected_account_scope,
                action_identity_sha256=self.expected_action_identity_sha256)
               for claim, source_name, source_id in scope_checks):
            return self._unavailable("one or more authoritative source scopes are missing or mismatched")
        if not _fresh(authority.verified_at, now, self.max_snapshot_age_s):
            return self._unavailable("authority verifier projection is stale")
        try:
            if _time(now) >= _time(authority.valid_until):
                return self._unavailable("verified authority inputs or mandate have expired")
        except (TypeError, ValueError, OverflowError):
            return self._unavailable("verified authority freshness deadline is invalid")
        if (not isinstance(duties, DutySnapshot) or duties.source_id != self.expected_duty_source
                or not isinstance(duties.watermark, str) or not duties.watermark.strip()
                or not _fresh(duties.observed_at, now, self.max_snapshot_age_s)
                or not self._coverage_matches(duties.source_id, duties.watermark, duties.coverage)):
            return self._unavailable("duty projection is missing, unexpected, or stale")
        if (not isinstance(receiver, ReceiverSnapshot) or receiver.source_id != self.expected_receiver_source
                or not isinstance(receiver.watermark, str) or not receiver.watermark.strip()
                or not _fresh(receiver.observed_at, now, self.max_snapshot_age_s)
                or not self._coverage_matches(receiver.source_id, receiver.watermark, receiver.coverage)):
            return self._unavailable("receiver lifecycle state is missing, unexpected, or stale")
        content_error = validate_authoritative_snapshot_content(duties, receiver)
        if content_error:
            return self._unavailable(f"authoritative snapshot content is incoherent: {content_error}")
        if self._review_requested(owner_chat):
            return self._hold("ordinary owner chat requests a policy change; it cannot widen signed authority")
        if (not isinstance(transaction_watermark, TransactionWatermark)
                or isinstance(transaction_watermark.seq, bool) or not isinstance(transaction_watermark.seq, int)
                or transaction_watermark.seq < 0
                or not isinstance(transaction_watermark.transaction_id, str)
                or not transaction_watermark.transaction_id.strip()
                or not isinstance(transaction_watermark.log_hash, str)
                or not transaction_watermark.log_hash.strip()):
            return self._unavailable("transaction watermark is missing or invalid")

        policy_rows = [{
            "mandate_id": policy.mandate_id,
            "signed_body": json.loads(policy.body_json),
            "signature": policy.signature,
            "verified_root_fingerprint": policy.root_fingerprint,
            "source_event_id": policy.source_event_id,
            "transaction_seq": policy.transaction_seq,
            "expires_at": policy.expires_at,
        } for policy in authority.policies]
        payload = {
            "briefing_version": "operative-memory-brief-v1",
            "action": action,
            "scope_binding": {
                "version": SCOPE_ASSERTION_VERSION,
                "account_scope": self.expected_account_scope,
                "action_identity_sha256": self.expected_action_identity_sha256,
            },
            "transaction_watermark": {"seq": transaction_watermark.seq,
                                      "transaction_id": transaction_watermark.transaction_id,
                                      "log_hash": transaction_watermark.log_hash},
            "authority_projection": {"verifier_revision": authority.verifier_revision,
                                      "policy_watermark": authority.policy_watermark,
                                      "revocation_watermark": authority.revocation_watermark,
                                      "policy_scope": authority.policy_scope.as_dict(),
                                      "revocation_scope": authority.revocation_scope.as_dict(),
                                      "verified_at": authority.verified_at,
                                      "valid_until": authority.valid_until,
                                      "policies": policy_rows},
            "unresolved_duties": {
                "source_id": duties.source_id,
                "watermark": duties.watermark,
                "observed_at": duties.observed_at,
                "scope": duties.scope.as_dict(),
                "coverage": {"status": duties.coverage.status.value,
                             "checkpoint_event_id": duties.coverage.checkpoint_event_id},
                "items": [{"duty_id": d.duty_id, "text": d.text, "due_at": d.due_at,
                           "evidence_required": d.evidence_required}
                          for d in duties.open_duties],
            },
            "receiver_lifecycle": {"source_id": receiver.source_id, "watermark": receiver.watermark,
                                   "observed_at": receiver.observed_at,
                                   "scope": receiver.scope.as_dict(),
                                   "coverage": {"status": receiver.coverage.status.value,
                                                "checkpoint_event_id": receiver.coverage.checkpoint_event_id},
                                   "orders": [{"order_id": o.order_id, "status": o.status,
                                               "filled_quantity": o.filled_quantity, "quantity": o.quantity}
                                              for o in receiver.orders]},
            "ordinary_owner_chat": [{"event_id": line.event_id, "text": line.text} for line in owner_chat],
        }
        content = _json_bytes(payload).decode("utf-8")
        try:
            count = self.tokenizer.count(content)
        except Exception:
            return self._unavailable("tokenizer failed; exact capacity is unknown")
        if isinstance(count, bool) or not isinstance(count, int) or count < 0:
            return self._unavailable("tokenizer returned an invalid count")
        if count > self.max_tokens:
            return self._hold("complete operative authority and state exceed briefing capacity")
        return BriefingResult(BriefingStatus.READY, "complete", content, count)

