"""Candidate-only structural audit for synthetic OrderGuard ledger exports.

This deliberately does not authenticate an owner signature or a ledger hash chain.
The receiver's native TypeScript tests could not run without unavailable dependencies.
Every classification is therefore unavailable for authority; this module is not a
receiver adapter and must not be wired into a product path.
"""

from __future__ import annotations

import json
from dataclasses import dataclass
from enum import Enum
from typing import Any


class Kind(str, Enum):
    PARENT_PROOF_NOT_EXPORTED = "parent_proof_not_exported"
    ACTIVATION_PROOF_NOT_EXPORTED = "activation_proof_not_exported"
    INCOMPLETE_OR_UNKNOWN = "incomplete_or_unknown"
    REPORTED_LEDGER_FAILURE = "reported_ledger_failure"
    INCONSISTENT_EXPORT = "inconsistent_export"


@dataclass(frozen=True)
class Audit:
    kind: Kind
    detail: str

    @property
    def authority_available(self) -> bool:
        """Structural evidence never becomes authority in this candidate."""
        return False


def _json_object(value: Any) -> dict[str, Any] | None:
    if not isinstance(value, str):
        return None
    try:
        parsed = json.loads(value)
    except (TypeError, ValueError):
        return None
    return parsed if isinstance(parsed, dict) else None


def classify_export(export: Any) -> Audit:
    """Classify the evidence visible in an export-shaped synthetic fixture.

    This checks only a small, source-derived subset of the export shape. It trusts
    neither ``verification.ok`` nor event hashes; those are reported separately as
    unavailable checks in the returned explanation.
    """
    if not isinstance(export, dict) or export.get("format") != "orderguard-ledger-export/1":
        return Audit(Kind.INCOMPLETE_OR_UNKNOWN, "missing or unsupported export envelope")
    meta = export.get("meta")
    events = export.get("events")
    verification = export.get("verification")
    if not isinstance(meta, dict) or not isinstance(events, list) or not isinstance(verification, dict):
        return Audit(Kind.INCOMPLETE_OR_UNKNOWN, "export is missing meta, events, or verification fields")
    if verification.get("ok") is not True:
        return Audit(Kind.REPORTED_LEDGER_FAILURE, "export does not report a successful ledger integrity check")

    raw_policy = meta.get("paper_policy")
    policy = _json_object(raw_policy)
    if policy is None:
        return Audit(Kind.INCOMPLETE_OR_UNKNOWN, "paper_policy metadata is absent or malformed")
    parent_id = policy.get("parentId")
    active_id = policy.get("activeId")
    revision = policy.get("revision")
    if (not isinstance(parent_id, str) or not parent_id or not isinstance(active_id, str) or not active_id
            or type(revision) is not int or revision < 0):
        return Audit(Kind.INCOMPLETE_OR_UNKNOWN, "paper_policy identity or revision is absent or malformed")

    activations: list[dict[str, Any]] = []
    for row in events:
        if not isinstance(row, dict) or not isinstance(row.get("type"), str):
            return Audit(Kind.INCOMPLETE_OR_UNKNOWN, "event row is incomplete or malformed")
        if row["type"] == "policy_activated":
            payload = _json_object(row.get("payload"))
            if payload is None:
                return Audit(Kind.INCOMPLETE_OR_UNKNOWN, "policy activation payload is absent or malformed")
            activations.append(payload)

    if revision != len(activations):
        return Audit(Kind.INCONSISTENT_EXPORT, "policy revision does not match visible activation count")
    if not activations:
        if active_id != parent_id:
            return Audit(Kind.INCONSISTENT_EXPORT, "parent-only history has a different active policy ID")
        return Audit(Kind.PARENT_PROOF_NOT_EXPORTED,
                     "parent ID and scope are present, but the export omits the signed parent proof")

    last = activations[-1]
    if last.get("parentId") != parent_id or last.get("activeId") != active_id:
        return Audit(Kind.INCONSISTENT_EXPORT, "last visible activation does not match paper_policy metadata")
    digest = last.get("authorizationDigest")
    if not isinstance(digest, str) or not digest:
        return Audit(Kind.INCOMPLETE_OR_UNKNOWN, "last activation has no authorization digest")
    return Audit(Kind.ACTIVATION_PROOF_NOT_EXPORTED,
                 "activation digest and derived scope are present, but the signed activation proof is omitted")
