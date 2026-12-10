"""Disposable local operator that receives, checks, and renders a scoped Memory handoff."""

import hashlib
import json
from pathlib import Path
import re
import sys

MAX_INPUT = 8192
MAX_PACKET = 2048
CEILING = re.compile(r"Café bulletin: verified ceiling ([0-9]+) parcels\.")


def canonical(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"), allow_nan=False).encode()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def require(value, reason):
    if not value:
        raise ValueError(reason)


def resolved(candidate, scope, root):
    require(candidate.get("schema") == "orderguard.decision-memory.route/v1" and
            candidate.get("cut", {}).get("scope") == scope and candidate.get("roots") == [root] and
            candidate.get("authorizes_action") is False and candidate.get("status") == "RESOLVED"
            and not candidate.get("optional") and len(canonical(candidate)) <= MAX_PACKET,
            "invalid resolved packet")
    claimed = candidate["receipt_sha256"]
    require(sha(canonical({k: v for k, v in candidate.items() if k != "receipt_sha256"})) == claimed,
            "invalid packet digest")
    parts = candidate["required"]
    require([p["claim_key"] for p in parts] == ["parcel-ceiling", "prior-condition", root], "partial closure")
    seqs = []
    for part in parts:
        body = part["quote"].encode()
        require(part["start"] == 0 and part["end"] == len(body) and sha(body) == part["source_sha256"],
                "invalid whole-source evidence")
        seqs.append(part["seq"])
    require(len(set(seqs)) == len(seqs), "duplicate occurrence")
    cap = CEILING.fullmatch(parts[0]["quote"])
    require(cap is not None, "missing typed ceiling")
    return {"ceiling": int(cap.group(1)), "condition": parts[1]["quote"],
            "decision": parts[2]["quote"]}


def operator(envelope, enrollment):
    archive, candidate = envelope["archive"], envelope["current"]
    basis = resolved(archive, enrollment["scope"], enrollment["root"])
    require(archive["receipt_sha256"] == enrollment["archive_receipt"], "wrong independent archive enrollment")
    summary = envelope["compacted"]
    resumed = None
    if summary is not None:
        require(sha(canonical(summary)) == enrollment["summary_sha256"] and summary["mode"] == "modeled-summary"
                and summary["historical_only"] is True
                and summary["archive_receipt"] == enrollment["archive_receipt"],
                "summary changed archive or claims current proof")
        resumed = {"archived_ceiling_in_summary": summary["last_proven_ceiling"],
                   "observations_before_handoff": summary["observations_through"],
                   "observations_prefix_sha256": summary["observations_prefix_sha256"]}
    else:
        require(enrollment["summary_sha256"] is None, "required resume summary is absent")
    if candidate["cut"] != enrollment["current_cut"]:
        proof = {"status": "REJECTED_CUT", "ceiling": None, "reason": "CURRENT_CUT_MISMATCH"}
        step = {"status": "WAIT_FOR_FRESH_PROOF", "changed_since_basis": "UNKNOWN"}
    elif candidate["status"] == "RESOLVED":
        now = resolved(candidate, enrollment["scope"], enrollment["root"])
        if candidate["receipt_sha256"] != enrollment["current_receipt"]:
            proof = {"status": "REJECTED_BASIS", "ceiling": None, "reason": "CURRENT_RECEIPT_MISMATCH"}
            step = {"status": "WAIT_FOR_FRESH_PROOF", "changed_since_basis": "UNKNOWN"}
        else:
            proof = {"status": "VERIFIED", **now}
            allowed = enrollment["planned_parcels"] <= now["ceiling"]
            step = {"status": "KEEP_HYPOTHETICAL_PLAN" if allowed else "REVISE_HYPOTHETICAL_PLAN",
                    "changed_since_basis": now["ceiling"] != basis["ceiling"]}
    else:
        require(candidate.get("roots") == [enrollment["root"]] and
                candidate.get("authorizes_action") is False and candidate["status"] == "REQUIRED_UNAVAILABLE" and
                candidate["required"] == candidate["optional"] == [] and
                "receipt_sha256" not in candidate and enrollment["current_receipt"] is None and
                len(canonical(candidate)) <= MAX_PACKET,
                "partial or malformed result while unavailable")
        proof = {"status": "UNAVAILABLE", "ceiling": None, "reason": candidate["reason"]}
        step = {"status": "WAIT_FOR_FRESH_PROOF", "changed_since_basis": "UNKNOWN"}
    return {"earlier_basis": {"status": "HISTORICAL", **basis}, "current_proof": proof, "next_step": step,
            "worker": enrollment["worker"], "modeled_resume": resumed, "authorizes_action": False}


if __name__ == "__main__":
    original = sys.stdin.buffer.read(MAX_INPUT + 1)
    require(len(original) <= MAX_INPUT, "operator frame too large")
    trusted = json.loads(Path(sys.argv[1]).read_bytes())
    result = operator(json.loads(original), trusted)
    sys.stdout.buffer.write(canonical({**result, "input_sha256": sha(original)}) + b"\n")
