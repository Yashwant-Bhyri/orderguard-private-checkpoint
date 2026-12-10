"""Bracket a lost local ACK, then independently confirm and retry exact fictional stdin."""

import argparse
import base64
from contextlib import closing
import hashlib
import json
from pathlib import Path
import select
import signal
import sqlite3
import subprocess
import sys
import tempfile


HERE = Path(__file__).resolve().parent
SINK = HERE / "sink.py"
ROOT = HERE.parents[2]
BODY = b"Illustrative local memo\r\nNorth warehouse\r\n" + "北・未配信".encode("utf-8") + b"\r\n"
ALTERED = BODY.replace(b"North", b"South")
SCHEMA = "og.synthetic.local-sink-receipt/v1"
MAIN = {"message_id":"memo-north-001","scope":"fictional/warehouse/north","sender":"fictional-fixture-writer"}
PRE = {**MAIN,"message_id":"memo-north-pre-handoff"}
WITH_COLLISION = {**MAIN, "sender":"fictional-other-sender"}


def need(ok, note):
    if not ok:
        raise ValueError(note)


def wire(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def digest(raw):
    return hashlib.sha256(raw).hexdigest()


def expected(request, raw):
    value = {"schema":SCHEMA,"recipient":"fictional-local-stdin-sink",**request,
             "body_sha256":digest(raw),"body_bytes":len(raw)}
    return {**value,"receipt_id":digest(wire(value))}


def command(root, op, req=None, gate=None, enrollment="enrollment.json"):
    path = root / enrollment
    parts = [sys.executable,"-B",str(SINK),op,"--db",str(root/"receipts.sqlite")]
    if req is not None:
        parts += ["--enrollment",str(path),"--pin",digest(path.read_bytes()),"--message-id",req["message_id"],
                  "--sender",req["sender"],"--scope",req["scope"]]
    if gate:
        parts += ["--gate",gate]
    return parts


def invoke(root, op, req, body, *, enrollment="enrollment.json"):
    output = subprocess.run(command(root,op,req,enrollment=enrollment),input=body,
                            capture_output=True,check=True,timeout=6)
    need(output.stderr == b"", "normal local sink emitted an unexpected side-channel message")
    return json.loads(output.stdout)


def row_count(root):
    db = root/"receipts.sqlite"
    with closing(sqlite3.connect(db.as_uri()+"?mode=ro",uri=True)) as conn:
        conn.execute("PRAGMA query_only=ON")
        return conn.execute("SELECT count(*) FROM receipts").fetchone()[0]


def stopped(root, req, gate, raw, marker):
    process = subprocess.Popen(command(root,"deliver",req,gate), stdin=subprocess.PIPE,
                               stdout=subprocess.PIPE, stderr=subprocess.PIPE)
    try:
        if raw is not None:
            process.stdin.write(raw)
            process.stdin.close()
            process.stdin = None
        readable, _, _ = select.select([process.stderr],[],[],5)
        need(readable and process.stderr.readline().strip() == marker and process.poll() is None,
             "recipient did not reach the intended fault boundary")
        ready, _, _ = select.select([process.stdout],[],[],0)
        need(not ready, "recipient acknowledged before the intended termination point")
        # Observe the transaction from another DB connection while the child is still paused.
        committed_at_barrier = row_count(root)
        process.send_signal(signal.SIGKILL)
        out, err = process.communicate(timeout=5)
        need(process.returncode == -signal.SIGKILL and out == err == b"", "lost ACK fault not established")
        return {"actual_signal":"SIGKILL","returncode":process.returncode,"stdout_ack_bytes":len(out),
                "observer_row_count_at_barrier":committed_at_barrier}
    finally:
        if process.poll() is None:
            process.kill()
            process.communicate(timeout=5)


def ack_proves_commit(root, request, body, ack):
    """An ACK matches only if a separate fresh lookup verifies receipt and exact body."""
    looked = invoke(root,"lookup",request,body)
    return (ack == {"status":"ACK","receipt":expected(request, body)}
            and looked == {"status":"COMMITTED_LOCAL_RECEIPT","receipt":expected(request,body),
                           "body_base64":base64.b64encode(body).decode("ascii")})


def run():
    with tempfile.TemporaryDirectory(prefix="og-local-sink-ack-") as tmp:
        root = Path(tmp)
        host = {r["message_id"]:{**r,"body_sha256":digest(BODY),"body_bytes":len(BODY)} for r in (MAIN,PRE)}
        enrolled = root/"enrollment.json"
        enrolled.write_bytes(wire(host))
        subprocess.run(command(root,"init"),check=True,timeout=6)
        before = stopped(root,PRE,"before-stdin",None,b"BARRIER:WAITING_FOR_STDIN")
        need(before["observer_row_count_at_barrier"] == row_count(root) == 0, "pre-handoff created a row")
        absent = invoke(root,"lookup",PRE,BODY)
        need(absent == {"status":"NO_MATCHING_COMMIT","receipt":None}, "pre-handoff receipt exists")
        fabricated = {"status":"ACK","receipt":expected(PRE,BODY)}
        need(not ack_proves_commit(root,PRE,BODY,fabricated), "uncommitted ACK proved receipt")

        after = stopped(root,MAIN,"after-commit",BODY,b"BARRIER:COMMITTED_BEFORE_ACK")
        need(after["observer_row_count_at_barrier"] == row_count(root) == 1, "missing committed recipient row")
        # This lookup must happen before any delivery retry, in a fresh child.
        first_read = invoke(root,"lookup",MAIN,BODY)
        expected_body = base64.b64encode(BODY).decode("ascii")
        need(first_read == {"status":"COMMITTED_LOCAL_RECEIPT","receipt":expected(MAIN,BODY),
                            "body_base64":expected_body}, "fresh lookup lost exact bytes or receipt")
        ack = invoke(root,"deliver",MAIN,BODY)
        need(ack_proves_commit(root,MAIN,BODY,ack) and ack["receipt"] == first_read["receipt"]
             and row_count(root) == 1, "exact retry added work or changed receipt")

        invalid = {"wrong_scope":({**MAIN,"scope":"fictional/warehouse/south"},BODY),
                   "wrong_sender":(WITH_COLLISION,BODY),"wrong_content":(MAIN,ALTERED)}
        failures = {}
        for name,(request,body) in invalid.items():
            lookup = invoke(root,"lookup",request,body)
            retry = invoke(root,"deliver",request,body)
            need(retry == lookup == {"status":"REQUEST_NOT_ENROLLED","receipt":None} and row_count(root) == 1,
                 "wrong delivery was accepted or leaked a receipt")
            failures[name] = retry["status"]

        # The stored row itself is checked even if a new host enrollment claims another sender for this ID.
        collision = root/"collision.json"
        collision.write_bytes(wire({MAIN["message_id"]:{**WITH_COLLISION,"body_sha256":digest(BODY),
                                                         "body_bytes":len(BODY)}}))
        need(invoke(root,"deliver",WITH_COLLISION,BODY,enrollment=collision.name) ==
             {"status":"COMMIT_MISMATCH","receipt":None}, "new host pin could overwrite this receipt")
        need(not ack_proves_commit(root,MAIN,ALTERED,ack), "original ACK covered different bytes")
        need(row_count(root) == 1 and invoke(root,"lookup",MAIN,BODY) == first_read
             and invoke(root,"lookup",PRE,BODY) == absent, "fault controls changed final state")
        return {
            "schema":"og.synthetic.local-stdin-sink-ack-probe/v1","status":"PASS",
            "checkout":subprocess.check_output(["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
            "prepared":{"scope":MAIN["scope"],"sender":MAIN["sender"],"message_id":MAIN["message_id"],
                        "bytes":len(BODY),"sha256":digest(BODY),"enrollment_sha256":digest(enrolled.read_bytes())},
            "before_stdin":{**before,"lookup":absent["status"]},
            "commit_before_ack_exit":after,"fresh_read_before_retry":first_read,
            "retry":{"status":ack["status"],"receipt_unchanged":True,"committed_row_count":1},
            "controls":{**failures,"fabricated_ack_without_commit":False,
                        "real_ack_wrong_bytes":False,"new_enrollment_existing_id":"COMMIT_MISMATCH"},
            "owner_delivery":"NOT_OBSERVED","owner_reading":"NOT_OBSERVED",
            "limits":"Disposable local subprocess and SQLite only; host fixture metadata is not authenticated "
                     "external sender identity. No owner transport, acknowledgement or reading.",
        }


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--report",type=Path)
    args = p.parse_args()
    raw = wire(run())+b"\n"
    if args.report:
        args.report.write_bytes(raw)
    else:
        sys.stdout.buffer.write(raw)


if __name__ == "__main__":
    main()
