"""Read one synthetic, independently enrolled pickup result; no execution authority."""
import argparse
import hashlib
import hmac
import json
import os
import re
import stat
import sys

ENROLLMENT = "og.single-review.enrollment/v1"
OBSERVATION = "og.single-review.observation/v1"
DISPLAY = "og.single-review.display/v1"
PROOF = "orderguard.decision-memory.route/v1"
VERIFIED = "VERIFIED_CURRENT"
UNAVAILABLE = "CURRENT_EVIDENCE_UNAVAILABLE"
FOREIGN = "FOREIGN_SCOPE"
UNVERIFIED = "WITHHELD_UNVERIFIED"
MESSAGE = "current evidence unavailable"
LIMIT = 131072
IDENTITY = "seq claim_key arrival_id producer kind"
BOUND = "job_id notice_id job_status authorizes_action status"


def require(condition):
    if not condition:
        raise ValueError("unverified input")


def wire(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"),
                      allow_nan=False).encode("utf-8")


def unique(items):
    out = dict(items)
    require(len(out) == len(items))
    return out


def canonical(raw):
    require(0 < len(raw) <= LIMIT)
    value = json.loads(raw.decode("utf-8"), object_pairs_hook=unique)
    require(wire(value) == raw)
    return value


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def digest(value):
    return type(value) is str and re.fullmatch(r"[0-9a-f]{64}", value) is not None


def matches(raw, expected):
    return digest(expected) and hmac.compare_digest(sha(raw), expected)


def token(value):
    return type(value) is str and re.fullmatch(r"[A-Za-z0-9_.:/-]{1,96}", value) is not None


def tick(value):
    return type(value) is int and 0 <= value < 2**63


def fields(obj, names):
    require(type(obj) is dict and obj.keys() == set(names.split()))


def scope(value):
    fields(value, "tenant book generation")
    require(all(token(x) for x in value.values()))


def cut(value, bound):
    fields(value, "scope committed_seq head_sha256 effective_tick")
    scope(value["scope"])
    require(value["scope"] == bound and tick(value["committed_seq"])
            and value["committed_seq"] > 0 and tick(value["effective_tick"])
            and digest(value["head_sha256"]))


def load(path, expected):
    require(digest(expected))
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        meta = os.fstat(stream.fileno())
        require(stat.S_ISREG(meta.st_mode) and meta.st_nlink == 1 and 0 < meta.st_size <= LIMIT)
        raw = stream.read(LIMIT + 1)
    require(matches(raw, expected))
    return canonical(raw)


def check_enrollment(e):
    fields(e, "schema issuer scope review job_id notice_id current_cut receipt_sha256 required")
    require(e["schema"] == ENROLLMENT
            and all(token(e[k]) for k in ("issuer", "review", "job_id"))
            and all(digest(e[k]) for k in ("notice_id", "receipt_sha256")))
    scope(e["scope"])
    cut(e["current_cut"], e["scope"])
    require(type(e["required"]) is list and len(e["required"]) == 2)
    for entry in e["required"]:
        fields(entry, IDENTITY + " source_text")
        require(tick(entry["seq"]) and all(token(entry[k]) for k in ("claim_key", "arrival_id", "producer"))
                and type(entry["source_text"]) is str and 0 < len(entry["source_text"].encode("utf-8")) <= 4096)
    leaf, root = e["required"]
    require(leaf["kind"] in ("source", "revision") and root["kind"] == "decision"
            and leaf["claim_key"] != e["review"] and root["claim_key"] == e["review"]
            and leaf["arrival_id"] != root["arrival_id"] and leaf["producer"] == root["producer"]
            and leaf["source_text"] != root["source_text"]
            and 0 < leaf["seq"] < root["seq"] <= e["current_cut"]["committed_seq"])


def check_observation(o, e, enrollment_sha, run_id, raw):
    fields(o, "schema issuer run_id enrollment_sha256 observed_scope fresh_cut pickup_wire_sha256")
    require(o["schema"] == OBSERVATION and token(run_id)
            and o["issuer"] == e["issuer"] and o["run_id"] == run_id
            and o["enrollment_sha256"] == enrollment_sha
            and 0 < len(raw) <= LIMIT and matches(raw, o["pickup_wire_sha256"]))
    scope(o["observed_scope"])
    if o["fresh_cut"] is not None:
        cut(o["fresh_cut"], o["observed_scope"])


def proof_rows(payload, e):
    p = payload["current_proof"]
    fields(p, "schema status authorizes_action cut roots required optional optional_truncated receipt_sha256")
    require(p["schema"] == PROOF and p["status"] == "RESOLVED" and p["authorizes_action"] is False
            and p["roots"] == [e["review"]] and p["optional"] == [] and p["optional_truncated"] is False
            and p["receipt_sha256"] == e["receipt_sha256"]
            and matches(wire({k: v for k, v in p.items() if k != "receipt_sha256"}), e["receipt_sha256"]))
    cut(p["cut"], e["scope"])
    require(wire(p["cut"]) == wire(e["current_cut"]) == wire(payload["current_cut"]))
    require(type(p["required"]) is list and len(p["required"]) == len(e["required"]))
    result = []
    for row, expected in zip(p["required"], e["required"]):
        fields(row, IDENTITY + " source_sha256 start end quote span_sha256")
        require(tick(row["seq"]) and all(row[k] == expected[k] for k in IDENTITY.split()))
        source = expected["source_text"].encode("utf-8")
        lo, hi = row["start"], row["end"]
        require(tick(lo) and tick(hi) and 0 <= lo < hi <= len(source) and type(row["quote"]) is str)
        quote = row["quote"].encode("utf-8")
        require(source[lo:hi] == quote and matches(source, row["source_sha256"])
                and matches(quote, row["span_sha256"]))
        result.append({k: row[k] for k in ("arrival_id", "claim_key", "start", "end", "quote", "span_sha256")})
    require(wire(payload["changed_source"]) == wire(p["required"][0]))
    return result


def result(status):
    return {"schema": DISPLAY, "status": status, "evidence_only": True, "authorizes_action": False}


def receive(raw, e, o, enrollment_sha, run_id):
    check_enrollment(e)
    check_observation(o, e, enrollment_sha, run_id, raw)
    if o["observed_scope"] != e["scope"]:
        # A trusted observation of scope under the same enrollment and run; no foreign text or IDs.
        return result(FOREIGN)
    require(raw.endswith(b"\n"))
    payload = canonical(raw[:-1])
    require(type(payload) is dict and payload.get("status") in ("VERIFIED_PICKUP", UNAVAILABLE))
    exact = payload["status"] == "VERIFIED_PICKUP"
    fields(payload, BOUND + (" historical_completion current_cut current_proof changed_source" if exact else " message"))
    require(payload["job_id"] == e["job_id"] and payload["notice_id"] == e["notice_id"]
            and payload["job_status"] == "pending" and payload["authorizes_action"] is False)
    bound = {**{k: e[k] for k in ("scope", "review", "job_id", "notice_id")}, "run_id": run_id,
             "job_status": "pending", "observed_pickup_sha256": o["pickup_wire_sha256"]}
    if not exact:
        require(payload["message"] == MESSAGE)
        return {**result(UNAVAILABLE), **bound, "message": MESSAGE}

    archive = payload["historical_completion"]
    fields(archive, "status receipt")
    require(archive["status"] == "historical" and type(archive["receipt"]) is dict)
    rows = proof_rows(payload, e)
    if o["fresh_cut"] != e["current_cut"]:
        return {**result(UNAVAILABLE), **bound, "message": MESSAGE}
    return {**result(VERIFIED), **bound, "current_cut": e["current_cut"], "required": rows}


def main(argv=None):
    a = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    for option in ("run-id", "enrollment", "enrollment-sha256", "observation", "observation-sha256"):
        a.add_argument("--" + option, required=True)
    args = a.parse_args(argv)
    try:
        enrollment = load(args.enrollment, args.enrollment_sha256)
        observation = load(args.observation, args.observation_sha256)
        data = receive(sys.stdin.buffer.read(LIMIT + 1), enrollment, observation,
                       args.enrollment_sha256, args.run_id)
        answer = wire(data)
    except (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError):
        sys.stdout.buffer.write(wire(result(UNVERIFIED)) + b"\n")
        return 2
    sys.stdout.buffer.write(answer + b"\n")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
