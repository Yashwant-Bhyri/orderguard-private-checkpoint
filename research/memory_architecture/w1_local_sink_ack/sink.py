"""Disposable local recipient: commit exact stdin and receipt before emitting an ACK."""

import argparse
import base64
from contextlib import closing
import hashlib
import json
from pathlib import Path
import signal
import sqlite3
import sys


MAX_BODY = 4096
MAX_ENROLLMENT = 8192
SCHEMA = "og.synthetic.local-sink-receipt/v1"


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def read_pin(path, pin):
    with path.open("rb") as file:
        raw = file.read(MAX_ENROLLMENT + 1)
    if not 0 < len(raw) <= MAX_ENROLLMENT or sha(raw) != pin:
        raise ValueError("unverified host enrollment")
    return json.loads(raw)


def init(path):
    if path.exists():
        raise ValueError("scratch database already exists")
    with closing(sqlite3.connect(path, isolation_level=None)) as conn:
        conn.execute("PRAGMA journal_mode=DELETE")
        conn.execute("PRAGMA synchronous=FULL")
        conn.execute("""CREATE TABLE receipts (
            message_id TEXT PRIMARY KEY, sender TEXT NOT NULL, scope TEXT NOT NULL,
            body BLOB NOT NULL, receipt BLOB NOT NULL
        ) STRICT""")


def receipt_for(request, body):
    value = {"schema":SCHEMA, **request, "body_sha256":sha(body), "body_bytes":len(body),
             "recipient":"fictional-local-stdin-sink"}
    return {**value, "receipt_id":sha(wire(value))}


def enrolled(request, body, host):
    record = host.get(request["message_id"])
    return record == {**request, "body_sha256":sha(body), "body_bytes":len(body)}


def shape_status(status):
    return {"status":status,"receipt":None}


def perform(path, operation, host, request, body, gate):
    if not 0 < len(body) <= MAX_BODY or not enrolled(request, body, host):
        # Do not expose a receipt or disclose whether this message ID was already present.
        return shape_status("REQUEST_NOT_ENROLLED")
    expected = receipt_for(request, body)
    encoded = wire(expected)
    mode = "ro" if operation == "lookup" else "rw"
    with closing(sqlite3.connect(path.as_uri() + f"?mode={mode}", uri=True, isolation_level=None,
                                 timeout=1.0)) as conn:
        if operation == "deliver":
            conn.execute("PRAGMA synchronous=FULL")
            conn.execute("BEGIN IMMEDIATE")
        else:
            conn.execute("PRAGMA query_only=ON")
        row = conn.execute("SELECT sender,scope,body,receipt FROM receipts WHERE message_id=?",
                           (request["message_id"],)).fetchone()
        wanted = (request["sender"],request["scope"],body,encoded)
        if row is not None and row != wanted:
            if operation == "deliver":
                conn.execute("ROLLBACK")
            return shape_status("COMMIT_MISMATCH")
        if operation == "lookup":
            if row is None:
                return shape_status("NO_MATCHING_COMMIT")
            return {"status":"COMMITTED_LOCAL_RECEIPT","receipt":expected,
                    "body_base64":base64.b64encode(row[2]).decode("ascii")}
        if row is None:
            conn.execute("INSERT INTO receipts VALUES(?,?,?,?,?)", (request["message_id"],*wanted))
        conn.execute("COMMIT")

    if gate == "after-commit":
        # Observers may use this only to bracket a local fault. It is not an ACK.
        print("BARRIER:COMMITTED_BEFORE_ACK", file=sys.stderr, flush=True)
        while True:
            signal.pause()
    return {"status":"ACK", "receipt":expected}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("operation", choices=("init","deliver","lookup"))
    p.add_argument("--db", type=Path, required=True)
    p.add_argument("--enrollment", type=Path)
    p.add_argument("--pin")
    p.add_argument("--message-id")
    p.add_argument("--scope")
    p.add_argument("--sender")
    p.add_argument("--gate", choices=("before-stdin","after-commit"))
    args = p.parse_args()
    path = args.db.resolve()
    if args.operation == "init":
        init(path)
        return
    host = read_pin(args.enrollment, args.pin)
    request = {"message_id":args.message_id,"scope":args.scope,"sender":args.sender}
    if args.gate == "before-stdin":
        print("BARRIER:WAITING_FOR_STDIN", file=sys.stderr, flush=True)
    body = sys.stdin.buffer.read(MAX_BODY + 1)
    reply = perform(path,args.operation,host,request,body,args.gate)
    sys.stdout.buffer.write(wire(reply)+b"\n")
    sys.stdout.buffer.flush()


if __name__ == "__main__":
    main()
