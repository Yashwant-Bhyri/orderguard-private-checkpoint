"""Offline evidence-only receiver for one exact independently enrolled pending pickup."""
import argparse
import hmac
import json
import os
from pathlib import Path
import stat
import sys

from ..decision_memory_routes import routes

ENROLLMENT = "og.system-one-pickup-receive.enrollment/v1"
VIEW = "og.system-one-pickup-view/v1"
MAX_WIRE = 65536
MAX_ENROLLMENT = 131072
REFUSAL = {"status": "WITHHELD_UNVERIFIED", "authorizes_action": False}
UNAVAILABLE = "CURRENT_EVIDENCE_UNAVAILABLE"
VERIFIED = "VERIFIED_PICKUP"
MESSAGE = "current evidence unavailable"


def require(ok):
    if not ok:
        raise ValueError("offline pickup not verified")


def fields(value, tokens):
    require(type(value) is dict and value.keys() == set(tokens.split()))


def is_digest(value):
    return type(value) is str and routes.HASH.fullmatch(value) is not None


def pairs(items):
    obj = dict(items)
    require(len(obj) == len(items))
    return obj


def canonical(raw):
    obj = json.loads(raw.decode("utf-8"), object_pairs_hook=pairs)
    require(routes.raw_json(obj) == raw)
    return obj


def pin_matches(raw, pin):
    return is_digest(pin) and hmac.compare_digest(routes.sha(raw), pin)


def scope(value):
    fields(value, "tenant book generation")
    return routes.Scope(**value)


def cut(value, bound):
    fields(value, "scope committed_seq head_sha256 effective_tick")
    require(scope(value["scope"]) == bound and routes.valid_tick(value["effective_tick"])
            and routes.valid_tick(value["committed_seq"]) and value["committed_seq"] > 0
            and is_digest(value["head_sha256"]))


def load_enrollment(path, pin):
    require(is_digest(pin))
    fd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK)
    with os.fdopen(fd, "rb") as stream:
        meta = os.fstat(stream.fileno())
        require(stat.S_ISREG(meta.st_mode) and meta.st_nlink == 1)
        raw = stream.read(MAX_ENROLLMENT + 1)
    require(0 < len(raw) <= MAX_ENROLLMENT and pin_matches(raw, pin))
    enrolled = canonical(raw)
    fields(enrolled, "schema scope review dependency producer job_id notice_id historical_cut current_cut "
           "historical_receipt_sha256 current_receipt_sha256 wire_sha256 source_text")
    require(enrolled["schema"] == ENROLLMENT
            and all(routes.token(enrolled[name]) for name in ("review", "dependency", "producer", "job_id"))
            and enrolled["review"] != enrolled["dependency"]
            and all(is_digest(enrolled[name]) for name in ("notice_id", "historical_receipt_sha256",
                                                           "current_receipt_sha256", "wire_sha256"))
            and enrolled["historical_receipt_sha256"] != enrolled["current_receipt_sha256"])
    bound = scope(enrolled["scope"])
    old, fresh = enrolled["historical_cut"], enrolled["current_cut"]
    cut(old, bound)
    cut(fresh, bound)
    require(old["committed_seq"] < fresh["committed_seq"] and old["head_sha256"] != fresh["head_sha256"]
            and old["effective_tick"] == fresh["effective_tick"])
    originals = enrolled["source_text"]
    require(type(originals) is dict and len(originals) <= 4
            and all(routes.token(k) and type(v) is str and 0 < len(v.encode("utf-8")) <= routes.MAX_BODY
                    for k, v in originals.items()))
    return enrolled


def span(row, enrolled):
    fields(row, "seq claim_key source_sha256 start end quote span_sha256 arrival_id producer kind")
    require(routes.token(row["arrival_id"]) and row["producer"] == enrolled["producer"]
            and routes.valid_tick(row["seq"]) and row["seq"] > 0
            and routes.valid_tick(row["start"]) and routes.valid_tick(row["end"])
            and type(row["quote"]) is str
            and is_digest(row["source_sha256"]) and is_digest(row["span_sha256"]))
    source = enrolled["source_text"][row["arrival_id"]].encode("utf-8")
    quote = row["quote"].encode("utf-8")
    lo, hi = row["start"], row["end"]
    require(0 <= lo < hi <= len(source) and source[lo:hi] == quote
            and pin_matches(source, row["source_sha256"]) and pin_matches(quote, row["span_sha256"]))


def receipt(packet, enrolled, label):
    fields(packet, "schema status authorizes_action cut roots required optional optional_truncated receipt_sha256")
    require(packet["schema"] == routes.SCHEMA and packet["status"] == "RESOLVED"
            and packet["authorizes_action"] is False and packet["optional"] == []
            and packet["optional_truncated"] is False and packet["roots"] == [enrolled["review"]]
            and type(packet["required"]) is list and len(packet["required"]) == 2
            and packet["receipt_sha256"] == enrolled[label + "_receipt_sha256"])
    require(routes.raw_json(packet["cut"]) == routes.raw_json(enrolled[label + "_cut"])
            and pin_matches(routes.raw_json({k: v for k, v in packet.items() if k != "receipt_sha256"}),
                            packet["receipt_sha256"]))
    leaf, decision = packet["required"]
    span(leaf, enrolled)
    span(decision, enrolled)
    require(leaf["claim_key"] == enrolled["dependency"] and leaf["kind"] in ("source", "revision")
            and decision["claim_key"] == enrolled["review"] and decision["kind"] == "decision"
            and leaf["arrival_id"] != decision["arrival_id"] and leaf["source_sha256"] != decision["source_sha256"]
            and leaf["seq"] < decision["seq"] <= packet["cut"]["committed_seq"])
    return leaf


def consume(raw, enrolled):
    require(0 < len(raw) <= MAX_WIRE and pin_matches(raw, enrolled["wire_sha256"]))
    # Stock pickup writes one JSON line. Its LF is part of the enrolled wire.
    payload = canonical(raw[:-1] if raw.endswith(b"\n") else raw)
    base = "status job_id notice_id job_status authorizes_action"
    require(type(payload) is dict)
    status = payload["status"]
    if status == UNAVAILABLE:
        fields(payload, base + " message")
        require(payload["message"] == MESSAGE)
    else:
        require(status == VERIFIED)
        fields(payload, base + " historical_completion current_cut current_proof changed_source")
    require(payload["job_id"] == enrolled["job_id"] and payload["notice_id"] == enrolled["notice_id"]
            and payload["job_status"] == "pending" and payload["authorizes_action"] is False)
    result = {"schema": VIEW, "status": status, "scope": enrolled["scope"], "review": enrolled["review"],
              "job_id": enrolled["job_id"], "notice_id": enrolled["notice_id"], "job_status": "pending",
              "evidence_only": True, "authorizes_action": False}
    if status == UNAVAILABLE:
        return {**result, "message": MESSAGE}
    past = payload["historical_completion"]
    fields(past, "status receipt")
    require(past["status"] == "historical")
    old = receipt(past["receipt"], enrolled, "historical")
    proof = payload["current_proof"]
    new = receipt(proof, enrolled, "current")
    require(routes.raw_json(payload["current_cut"]) == routes.raw_json(enrolled["current_cut"])
            and routes.raw_json(payload["changed_source"]) == routes.raw_json(new)
            and new["seq"] > enrolled["historical_cut"]["committed_seq"]
            and new["arrival_id"] != old["arrival_id"] and new["source_sha256"] != old["source_sha256"]
            and len({row["arrival_id"] for item in (past["receipt"], proof) for row in item["required"]}) == 4)
    return {**result, "historical_completion": past, "current_cut": proof["cut"], "current_proof": proof,
            "changed_source": new, "source_byte_ranges_independently_checked": True}


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.add_argument("--enrollment", type=Path, required=True, help="fixture host's exact local enrollment record")
    parser.add_argument("--enrollment-sha256", required=True, help="independent exact file pin")
    args = parser.parse_args(argv)
    try:
        enrolled = load_enrollment(args.enrollment, args.enrollment_sha256)
        result = consume(sys.stdin.buffer.read(MAX_WIRE + 1), enrolled)
        wire = routes.raw_json(result)
    except (OSError, ValueError, TypeError, KeyError, RecursionError, OverflowError):
        sys.stdout.buffer.write(routes.raw_json(REFUSAL))
        return 2
    sys.stdout.buffer.write(wire)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
