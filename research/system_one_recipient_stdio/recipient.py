"""Offline, one-shot, read-only display of one independently enrolled receiver output."""
import argparse
import hashlib
import hmac
import json
import os
import re
import stat
import sys

WIRE_LIMIT = 65536
ENROLL_LIMIT = 131072
VERIFIED = "VERIFIED_PICKUP"
UNAVAILABLE = "CURRENT_EVIDENCE_UNAVAILABLE"
MESSAGE = "current evidence unavailable"
REFUSAL = {"status": "WITHHELD_UNVERIFIED", "authorizes_action": False}
BASE = "schema scope review job_id notice_id job_status status evidence_only authorizes_action"
ID = re.compile(r"[A-Za-z0-9_.:/-]{1,96}")
RUN = re.compile(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}")
DIGEST = re.compile(r"[0-9a-f]{64}")


def need(ok):
    if not ok:
        raise ValueError("withhold")


def wire(obj):
    return json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(",", ":"), allow_nan=False).encode()


def digest(data):
    return hashlib.sha256(data).hexdigest()


def pinned(data, pin):
    return type(pin) is str and DIGEST.fullmatch(pin) and hmac.compare_digest(digest(data), pin)


def canonical(data):
    def unique(pairs):
        result = dict(pairs)
        need(len(result) == len(pairs))
        return result
    obj = json.loads(data.decode("utf-8"), object_pairs_hook=unique)
    need(data == wire(obj))  # Reject LF, whitespace/reordered keys, normalization, duplicate keys.
    return obj


def fields(value, names):
    need(type(value) is dict and value.keys() == set(names.split()))


def valid_id(s):
    return type(s) is str and ID.fullmatch(s)


def tick(n):
    return type(n) is int and 0 <= n < 2**63


def load_enrollment(path, pin):
    # No paths are taken from the view. Use the caller-selected regular file only.
    meta = os.lstat(path)
    need(stat.S_ISREG(meta.st_mode) and meta.st_nlink == 1 and meta.st_size <= ENROLL_LIMIT)
    flags = os.O_RDONLY | getattr(os, "O_NOFOLLOW", 0) | getattr(os, "O_NONBLOCK", 0)
    with os.fdopen(os.open(path, flags), "rb") as f:
        opened = os.fstat(f.fileno())
        need(os.path.samestat(meta, opened) and stat.S_ISREG(opened.st_mode) and opened.st_nlink == 1)
        data = f.read(ENROLL_LIMIT + 1)
    need(0 < len(data) <= ENROLL_LIMIT and pinned(data, pin))
    e = canonical(data)
    fields(e, "schema run_id wire_sha256 scope review job_id notice_id status current_cut required source_text")
    need(e["schema"] == "og.system-one-recipient.enrollment/v1" and RUN.fullmatch(e["run_id"])
         and DIGEST.fullmatch(e["wire_sha256"]) and DIGEST.fullmatch(e["notice_id"])
         and valid_id(e["job_id"]) and valid_id(e["review"]) and e["status"] in (VERIFIED, UNAVAILABLE))
    fields(e["scope"], "tenant book generation")
    need(all(valid_id(v) for v in e["scope"].values()))
    return e


def current(e, v):
    """Check only the enrolled current closure, never reopen or use the historical receipt."""
    cut = v["current_cut"]
    fields(cut, "scope committed_seq head_sha256 effective_tick")
    need(wire(cut) == wire(e["current_cut"]) and cut["scope"] == e["scope"]
         and tick(cut["effective_tick"]) and tick(cut["committed_seq"]) and cut["committed_seq"] > 0
         and DIGEST.fullmatch(cut["head_sha256"]))
    p = v["current_proof"]
    fields(p, "schema status cut roots required optional optional_truncated authorizes_action receipt_sha256")
    need(p["schema"] == "orderguard.decision-memory.route/v1" and p["status"] == "RESOLVED"
         and wire(p["cut"]) == wire(cut) and p["roots"] == [e["review"]] and p["optional"] == []
         and p["optional_truncated"] is False and p["authorizes_action"] is False
         and pinned(wire({k: val for k, val in p.items() if k != "receipt_sha256"}), p["receipt_sha256"]))
    rows = p["required"]
    need(type(rows) is list and len(rows) == 2 and wire(rows) == wire(e["required"])
         and wire(v["changed_source"]) == wire(rows[0]) and v["source_byte_ranges_independently_checked"] is True)
    sources = e["source_text"]
    need(type(sources) is dict and len(sources) == 2)
    for row in rows:
        fields(row, "seq claim_key source_sha256 start end quote span_sha256 arrival_id producer kind")
        need(all(valid_id(row[k]) for k in ("arrival_id", "claim_key", "producer")) and tick(row["seq"]))
        raw = sources[row["arrival_id"]].encode()
        shown = row["quote"].encode()
        lo, hi = row["start"], row["end"]
        need(0 < len(raw) <= 4096 and tick(lo) and tick(hi) and lo < hi <= len(raw)
             and raw[lo:hi] == shown and pinned(raw, row["source_sha256"]) and pinned(shown, row["span_sha256"]))
    leaf, root = rows
    need(leaf["arrival_id"] != root["arrival_id"] and leaf["claim_key"] != e["review"]
         and leaf["producer"] == root["producer"] and leaf["source_sha256"] != root["source_sha256"]
         and root["claim_key"] == e["review"] and leaf["kind"] in ("source", "revision")
         and root["kind"] == "decision" and 0 < leaf["seq"] < root["seq"] <= cut["committed_seq"])
    return {"current_cut": cut, "required": rows}


def decide(raw, e, run_id):
    need(run_id == e["run_id"] and 0 < len(raw) <= WIRE_LIMIT and pinned(raw, e["wire_sha256"]))
    v = canonical(raw)
    exact = e["status"] == VERIFIED
    fields(v, BASE + (" historical_completion current_cut current_proof changed_source source_byte_ranges_independently_checked"
                      if exact else " message"))
    need(v["schema"] == "og.system-one-pickup-view/v1" and v["status"] == e["status"]
         and all(v[k] == e[k] for k in ("scope", "review", "job_id", "notice_id"))
         and v["job_status"] == "pending" and v["evidence_only"] is True and v["authorizes_action"] is False)
    if exact:
        # Check only the archived container label, not its old evidence or values.
        archive = v["historical_completion"]
        fields(archive, "status receipt")
        need(archive["status"] == "historical" and type(archive["receipt"]) is dict)
        extra = current(e, v)
    else:
        need(e["current_cut"] is None and e["required"] == [] and e["source_text"] == {} and v["message"] == MESSAGE)
        extra = {"message": MESSAGE}
    return {**{k: v[k] for k in BASE.split()}, "schema": "og.system-one-recipient.display/v1", **extra}


class Args(argparse.ArgumentParser):
    def error(self, message):
        raise ValueError("invalid invocation")


def evidence_pipes(args):
    # Optional research witnesses may write only to separate inherited pipes, not files or stdio.
    out = {}
    occupied = set()
    for number in (0, 1, 2):
        f = os.fstat(number)
        occupied.add((f.st_dev, f.st_ino))
    for label, fd in (("trace", args.trace_fd), ("ingress", args.accepted_ingress_fd)):
        if fd is not None:
            need(fd >= 3)
            f = os.fstat(fd)
            need(stat.S_ISFIFO(f.st_mode) and (f.st_dev, f.st_ino) not in occupied)
            occupied.add((f.st_dev, f.st_ino))
            out[label] = fd
    return out


def emit(fd, raw):
    with os.fdopen(os.dup(fd), "wb") as f:
        f.write(raw)


def main(argv=None):
    parser = Args(description=__doc__, allow_abbrev=False)
    parser.add_argument("--enrollment", required=True)
    parser.add_argument("--enrollment-sha256", required=True)
    parser.add_argument("--run-id", required=True)
    parser.add_argument("--trace-fd", type=int)
    parser.add_argument("--accepted-ingress-fd", type=int)
    try:
        args = parser.parse_args(argv)
        need(RUN.fullmatch(args.run_id))
        pipes = evidence_pipes(args) if args.trace_fd is not None or args.accepted_ingress_fd is not None else {}
        e = load_enrollment(args.enrollment, args.enrollment_sha256)
        raw = sys.stdin.buffer.read(WIRE_LIMIT + 1)
        if "trace" in pipes:
            emit(pipes["trace"], wire({"run_id": args.run_id, "bytes_read": len(raw), "input_sha256": digest(raw)}))
        answer = wire(decide(raw, e, args.run_id))
        if "ingress" in pipes:
            emit(pipes["ingress"], raw)
    except (OSError, ValueError, KeyError, TypeError, AttributeError, OverflowError, RecursionError):
        sys.stdout.buffer.write(wire(REFUSAL))
        return 2
    sys.stdout.buffer.write(answer)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
