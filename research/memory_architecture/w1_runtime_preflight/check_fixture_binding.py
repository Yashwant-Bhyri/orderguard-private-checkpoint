"""Read-only binding check for an existing synthetic replay fixture.

This imports the existing test fixture without editing its generator or grader.
It never claims a model-boundary capture; input status remains prepared-only.
"""

from __future__ import annotations

import hashlib
import json
from pathlib import Path
from typing import Any

from test_experiment import time_records


HERE = Path(__file__).resolve().parent
CONTRACT = HERE / "fixture_binding.json"
HASH_FIELDS = (
    "id", "account", "recorded_at", "source_published_at", "kind", "origin",
    "title", "body", "effective_at", "effective_until", "entity", "fact",
    "value", "supersedes",
)


def fixture_rows() -> list[dict[str, Any]]:
    return [{name: getattr(row, name) for name in HASH_FIELDS} for row in time_records()]


def rows_digest(rows: list[dict[str, Any]]) -> str:
    encoded = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    return hashlib.sha256(encoded).hexdigest()


def verify_binding(contract: dict[str, Any]) -> dict[str, Any]:
    rows = fixture_rows()
    digest_ok = rows_digest(rows) == contract.get("fixture_rows_sha256")
    scope = contract.get("scope")
    known_at = contract.get("known_at")
    visible_ids = [row["id"] for row in rows
                   if row["account"] == scope and isinstance(known_at, str) and row["recorded_at"] <= known_at]
    intended = contract.get("intended_hook_input")
    status_ok = isinstance(intended, dict) and intended.get("capture_status") == "PREPARED_NOT_TRANSMITTED"
    order_ok = isinstance(intended, dict) and intended.get("ordered_source_ids") == visible_ids
    return {
        "accepted": digest_ok and status_ok and order_ok,
        "fixture_hash_matches": digest_ok,
        "ordered_ids_match_known_prefix": order_ok,
        "capture_status_is_not_observed": status_ok,
        "actual_visible_ordered_ids": visible_ids,
        "authority": "NONE",
    }


def load_contract() -> dict[str, Any]:
    return json.loads(CONTRACT.read_text(encoding="utf-8"))


if __name__ == "__main__":
    print(json.dumps(verify_binding(load_contract()), ensure_ascii=False, sort_keys=True))
