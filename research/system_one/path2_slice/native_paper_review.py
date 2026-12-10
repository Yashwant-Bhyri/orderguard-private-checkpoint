"""Read the packaged T/A paper fixture through the native no-egress shadow reader.

A standalone advisory view for one synthetic ledger, not an admission route,
decision response, delivery receipt, policy lookup, model call or Memory join.
The CLI accepts only the named fixture and two bounded negative probes.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[3]
MEMORY_RESEARCH = ROOT / "research/memory_architecture"
SNAPSHOT = MEMORY_RESEARCH / "w1_native_s0_evidence_reader/frozen/scope-a.closed.sqlite"
READ_SCOPE = MEMORY_RESEARCH / "w1_native_v2_review_demo/fixture-read-scope.json"
NATIVE_READER = ROOT / "receiver/bridge/paper-v2-shadow.mjs"
SNAPSHOT_PIN = "d9a7d2bb9931837bd6a5838c0c91d72ed44293fcc3ca402e65238961c1deb7ac"
SCOPE_PIN = "a0211099ccd769a4ebc07261de90e6031e5b39ccc1fd655bf2b7213474cf194f"
SIDE_CARS = ("-wal", "-shm", "-journal")
TENANT, MANDATE = "T", "g1a-synthetic-A"
HASH = re.compile(r"[a-f0-9]{64}")
ORDER = re.compile(r"og_[a-f0-9]{16}")


class ReviewUnavailable(ValueError):
    """The fixed sources or the native response did not pass verification."""


class FixtureParser(argparse.ArgumentParser):
    def error(self, message):
        self.exit(2, "native-paper-review: expected --book A|B or --request-id O1|missing\n")


def require(condition):
    if not condition:
        raise ReviewUnavailable


def pinned_bytes(path, expected, limit):
    require(path.is_file() and not path.is_symlink())
    with path.open("rb") as file:
        content = file.read(limit + 1)
    require(0 < len(content) <= limit and hashlib.sha256(content).hexdigest() == expected)


def check_sources():
    for suffix in SIDE_CARS:
        side = SNAPSHOT.with_name(SNAPSHOT.name + suffix)
        require(not side.exists() and not side.is_symlink())
    pinned_bytes(SNAPSHOT, SNAPSHOT_PIN, 2 * 1024 * 1024)
    pinned_bytes(READ_SCOPE, SCOPE_PIN, 16 * 1024)


def _unique(pairs):
    value = dict(pairs)
    require(len(value) == len(pairs))
    return value


def _native_result(book, request_id):
    check_sources()
    request = {
        "v": "og-paper-shadow/1", "tenant": TENANT, "book": book, "mandate_id": MANDATE,
        "client_order_id": request_id,
        "action": {"symbol": "SYN", "side": "buy", "quantity": 6, "limit_price": 100},
    }
    env = {key: os.environ[key] for key in ("PATH", "TMPDIR", "LANG", "LC_ALL") if key in os.environ}
    env["NODE_NO_WARNINGS"] = "1"
    try:
        process = subprocess.run(
            ["node", "--experimental-strip-types", str(NATIVE_READER), "--snapshot", str(SNAPSHOT),
             "--sha256", SNAPSHOT_PIN, "--read-scope", str(READ_SCOPE)],
            cwd=ROOT, env=env, input=(json.dumps(request) + "\n").encode(), capture_output=True,
            timeout=10, check=False,
        )
    finally:
        check_sources()
    require(process.returncode == 0 and 0 < len(process.stdout) <= 16 * 1024)
    return json.loads(process.stdout, object_pairs_hook=_unique)


def _verify_common(result, request_id, status, reason):
    require(isinstance(result, dict) and result["mode"] == "shadow_read_only" and result["admission"] == "HOLD"
            and result["request_id"] == request_id and result["status"] == status and result["reason"] == reason
            and result["grants_authority"] is False and result["new_effect"] is False
            and result["original_response_evidence"] == "unavailable"
            and all(result[key] is None for key in ("original_decision_response", "original_delivery", "delivered_to_owner")))


def _project_native(result):
    event, current, provenance = (
        result[key] for key in ("original_economic_event", "current_disposition", "provenance")
    )
    head = provenance["head"]
    reserved, residual = event["originally_reserved_cents"], current["order_residual_reserved_cents"]
    require(provenance["physical_sha256"] == SNAPSHOT_PIN
            and provenance["read_association"] == "operator_pinned_fixture_only"
            and head == current["current_native_head"]
            and type(event["seq"]) is int and type(head["seq"]) is int and 0 < event["seq"] < head["seq"]
            and bool(HASH.fullmatch(event["event_sha256"])) and bool(HASH.fullmatch(head["hash"]))
            and bool(ORDER.fullmatch(event["order_id"])) and event["order_id"] == current["order_id"]
            and event["type"] == "held" and current["native_status"] == "cancelled"
            and type(reserved) is int and reserved > 0 and event["notional_cents"] == reserved
            and type(residual) is int and residual == 0)
    return {
        "observed_scope": {"tenant": TENANT, "book": "A", "mandate_id": MANDATE},
        "archived_native_event": {
            "status": event["type"], "reserved_cents": reserved, "sequence": event["seq"],
            "event_sha256": event["event_sha256"], "order_id": event["order_id"],
        },
        "current_local_state": {
            "status": current["native_status"], "reserved_cents": residual,
            "head": {"seq": head["seq"], "hash": head["hash"]},
            "order_id": current["order_id"],
        },
        "fixture_sha256": SNAPSHOT_PIN,
        "original_response": "unknown",
        "original_delivery": "unknown",
        "purpose": {"status": "unavailable", "reason": "no_same_scope_owner_instruction"},
        "next_review_step": {
            "needed_record": "applicable owner instruction",
            "scope": "observed_scope",
            "reason": "Owner purpose cannot be inferred from local order state.",
        },
        "summary": (
            f"The archived local event recorded a {reserved // 100:,}.{reserved % 100:02d} USD hold. "
            f"The same order is locally cancelled with {residual // 100:,}.{residual % 100:02d} USD reserved "
            "in the pinned snapshot. The original response, delivery and owner purpose are unknown."
        ),
    }


def review(book, request_id):
    require(book in ("A", "B") and request_id in ("O1", "missing"))
    if book == "B":
        status, reason = "withheld", "fixture_read_scope_unproved"
    elif request_id == "missing":
        status, reason = "unavailable", "no_attributable_order_evidence"
    else:
        status, reason = "observed", "local_paper_evidence_only"
    native = _native_result(book, request_id)
    _verify_common(native, request_id, status, reason)
    output = {
        "mode": "synthetic_paper_advisory_review", "status": status, "reason": reason,
        "query": {"tenant": TENANT, "book": book, "request_id": request_id},
        "grants_authority": False, "new_effect": False, "pinned_sources_unchanged": True,
    }
    if status == "observed":
        return {**output, **_project_native(native)}
    require(native["original_economic_event"] is None and native["current_disposition"] is None)
    return output


def main(argv=None):
    parser = FixtureParser(description=__doc__)
    parser.add_argument("--book", choices=("A", "B"), default="A", help="B exercises scope withholding")
    parser.add_argument("--request-id", choices=("O1", "missing"), default="O1", help="fixed fictional identifier")
    args = parser.parse_args(argv)
    try:
        output = review(args.book, args.request_id)
    except (OSError, ValueError, TypeError, KeyError, RecursionError, subprocess.SubprocessError):
        print("native-paper-review: pinned synthetic review unavailable", file=sys.stderr)
        return 2
    print(json.dumps(output, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
