"""Join actual prepared-briefing archive bytes to a disposable local recipient receipt."""

import argparse
import base64
from contextlib import closing
import hashlib
import importlib.util
import json
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

from orderguard_memory import briefing_archive as archive
from orderguard_memory.store import Memory

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
SINK_PROBE = HERE.parent / "w1_local_sink_ack" / "probe.py"
SOURCE_FIXTURE = ROOT / "python/tests/memory/test_mcp_current_evidence.py"
LOCAL_SENDER = "fictional-prepared-brief-operator"
BODY_LIMIT = 4096
COMBINED_BASE = "1c86675c308822c23ee8a35fdd473715fea39e43"
REVIEWED_FILES = (
    "python/orderguard_memory/BRIEFING_ARCHIVE.md",
    "python/orderguard_memory/briefing_archive.py",
    "python/tests/memory/test_briefing_archive.py",
    "research/memory_architecture/w1_local_sink_ack/README.md",
    "research/memory_architecture/w1_local_sink_ack/observed.json",
    "research/memory_architecture/w1_local_sink_ack/probe.py",
    "research/memory_architecture/w1_local_sink_ack/sink.py",
)
EXTRA_FIXTURE_FILES = ("python/orderguard_memory/evidence_briefing.py",
                       "python/tests/memory/test_mcp_current_evidence.py")


def load(path, module_name):
    spec = importlib.util.spec_from_file_location(module_name, path)
    if spec is None or spec.loader is None:
        raise ValueError("required reviewed fixture is unavailable")
    module = importlib.util.module_from_spec(spec)
    sys.modules[module_name] = module
    spec.loader.exec_module(module)
    return module


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def need(ok, note):
    if not ok:
        raise ValueError(note)


def tool(env, module, *args):
    return subprocess.run([sys.executable,"-B","-m",f"orderguard_memory.{module}",*args],
                          cwd=ROOT, env=env, capture_output=True, timeout=15)


def prepare(env, key):
    result = tool(env,"briefing_archive","capture","--claim",key,"--valid-at","12")
    need(result.returncode == 0 and not result.stderr, "capture failed")
    receipt = json.loads(result.stdout)
    need(receipt["status"] == "PREPARED_ONLY" and 0 < receipt["prepared_bytes"] <= BODY_LIMIT,
         "capture did not return a bounded prepared-only receipt")
    return receipt


def terminal(env, key):
    result = tool(env,"evidence_briefing","--claim",key,"--valid-at","12")
    need(result.returncode == 0 and not result.stderr, "current terminal failed")
    return result.stdout


def reopen(env, receipt):
    reply = tool(env,"briefing_archive","reopen","--report-id",receipt["report_id"])
    need(reply.returncode == 0 and not reply.stderr and
         (len(reply.stdout),sha(reply.stdout)) == (receipt["prepared_bytes"],receipt["prepared_sha256"]),
         "reopen did not return the exact prepared bytes")
    return reply.stdout


def archive_rows(path):
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as conn:
        conn.execute("PRAGMA query_only=ON")
        return conn.execute("SELECT id,n,kind,origin,body,hash FROM log ORDER BY n").fetchall()


def request(receipt):
    return {"message_id":receipt["report_id"],"scope":receipt["scope"],"sender":LOCAL_SENDER}


def enrollment_for(sink_root, receipt):
    # Set the intake pin from the capture RECEIPT, not from the later bytes about
    # to be forwarded. This fixture host step precedes reopen and dispatch.
    request_fields = request(receipt)
    host = {receipt["report_id"]: {**request_fields,"body_bytes":receipt["prepared_bytes"],
                                  "body_sha256":receipt["prepared_sha256"]}}
    enroll = sink_root/"enrollment.json"
    with enroll.open("xb") as out:
        out.write(wire(host))
    return enroll, sha(enroll.read_bytes())


def exact_local_receipt(sink, root, req, body):
    result = sink.invoke(root,"lookup",req,body)
    need(result["status"] == "COMMITTED_LOCAL_RECEIPT" and result["receipt"] is not None,
         "fresh lookup did not find a committed receipt")
    receipt = result["receipt"]
    raw = base64.b64decode(result["body_base64"], validate=True)
    expect = {"schema":"og.synthetic.local-sink-receipt/v1", **req, "body_sha256":sha(body),
              "body_bytes":len(body),"recipient":"fictional-local-stdin-sink"}
    need(raw == body and receipt == {**expect, "receipt_id":sha(wire(expect))},
         "local recipient row differed from original prepared bytes or bound identity")
    return result


def verified_inputs():
    result = {}
    for name in (*REVIEWED_FILES,*EXTRA_FIXTURE_FILES):
        expected = subprocess.check_output(["git","show",f"{COMBINED_BASE}:{name}"],cwd=ROOT)
        actual = (ROOT/name).read_bytes()
        need(actual == expected, "reviewed archive/sink/fixture file differs from combined base")
        result[name] = sha(actual)
    return result


def run():
    inputs = verified_inputs()
    source = load(SOURCE_FIXTURE,"prepared_join_writer_fixture")
    sink = load(SINK_PROBE,"prepared_join_verified_sink_probe")
    with tempfile.TemporaryDirectory(prefix="og-prepared-local-sink-join-") as tmp:
        root = Path(tmp)
        generations = root/"generations"
        sink_root = root/"local-sink"
        generations.mkdir()
        sink_root.mkdir()
        source_fixture = source.Fixture(generations)
        with closing(source_fixture.writer.db):
            need(source_fixture.writer.db.execute("PRAGMA journal_mode=WAL").fetchone() == ("wal",),
                 "could not enroll active WAL source for correction")
            archive_path = root/"prepared.sqlite"
            archive_writer = Memory(archive_path)
            with closing(archive_writer.db):
                archive_writer.add(archive.HEADER_ID,source.STAMP,archive.HEADER_KIND,source.SCOPE,
                                   "archive enrollment",archive.header_body(source.SCOPE))
            env = source_fixture.environment() | {archive.ARCHIVE_ENV:str(archive_path),"PYTHONIOENCODING":"utf-8"}
            archived_env = {"PYTHONPATH":env["PYTHONPATH"],archive.ARCHIVE_ENV:str(archive_path),
                            archive.ENV+"SCOPE":source.SCOPE,"PYTHONIOENCODING":"utf-8"}
            subprocess.run(sink.command(sink_root,"init"),check=True,timeout=6)

            direct_before = terminal(env,source.KEY)
            r1 = prepare(env,source.KEY)
            initial_rows = archive_rows(archive_path)
            need(len(initial_rows) == 2 and initial_rows[1][0] == r1["report_id"]
                 and r1["scope"] == source.SCOPE and r1["sampled_writer_frontier"]["sequence"] == 2,
                 "R1 did not make an isolated prepared archive record")
            need(sink.row_count(sink_root) == 0, "preparing R1 initiated delivery")

            binding_path,binding_pin = enrollment_for(sink_root,r1)
            r1_request = request(r1)
            first = reopen(archived_env,r1)
            need(first == direct_before and source.OLD.encode("utf-8") in first,
                 "reopen differed from original terminal bytes")
            # The verified helper brackets the recipient fault and independently observes row count
            # for the test; that count alone is NOT joined to the caller's sender-side knowledge.
            need(sha(binding_path.read_bytes()) == binding_pin, "sink enrollment changed before handoff")
            loss = sink.stopped(sink_root,r1_request,"after-commit",first,b"BARRIER:COMMITTED_BEFORE_ACK")
            need(loss["stdout_ack_bytes"] == 0 and loss["observer_row_count_at_barrier"] == 1,
                 "actual committed-then-lost-ACK boundary was not observed")
            caller_status = "UNKNOWN_BEFORE_EXACT_LOOKUP"
            accepted = exact_local_receipt(sink,sink_root,r1_request,first)
            retry = sink.invoke(sink_root,"deliver",r1_request,first)
            need(retry == {"status":"ACK","receipt":accepted["receipt"]} and sink.row_count(sink_root) == 1,
                 "R1 exact retry changed the receipt or row count")

            pinned_archive = archive_path.read_bytes()
            pinned_sink = (sink_root/"receipts.sqlite").read_bytes()
            prior_manifest = source_fixture.pointer.read_bytes()
            source_fixture.advance_writer()
            writer_head = source_fixture.writer.db.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()
            need(writer_head[0] == 3 and source_fixture.writer_path.with_name("writer.sqlite-wal").exists()
                 and source_fixture.pointer.read_bytes() == prior_manifest,
                 "source correction did not commit under the previous publication")
            lag = tool(env,"briefing_archive","capture","--claim",source.KEY,"--valid-at","12")
            need(lag.returncode == 3 and lag.stdout == b"" and
                 lag.stderr == b"Prepared briefing unavailable: PUBLICATION_LAG\n" and
                 archive_path.read_bytes() == pinned_archive and
                 (sink_root/"receipts.sqlite").read_bytes() == pinned_sink and sink.row_count(sink_root) == 1,
                 "lag created a new prepared record, bytes, or handoff")
            need(reopen(archived_env,r1) == first, "R1 was not independently reopenable during lag")

            source_fixture.publish("corrected")
            r2 = prepare(env,source.KEY)
            later_rows = archive_rows(archive_path)
            need(len(later_rows) == 3 and later_rows[:2] == initial_rows and
                 r2["report_id"] != r1["report_id"] and r2["prepared_sha256"] != r1["prepared_sha256"] and
                 r2["sampled_writer_frontier"] == {"sequence":writer_head[0],"head_sha256":writer_head[1]},
                 "correction did not create a distinct R2 or rewrote R1")
            need((sink_root/"receipts.sqlite").read_bytes() == pinned_sink and sink.row_count(sink_root) == 1,
                 "preparing R2 delivered or altered a prior receipt")
            second = reopen(archived_env,r2)
            need(second == terminal(env,source.KEY) and source.NEW.encode("utf-8") in second and second != first,
                 "R2 reopen did not contain exact corrected terminal bytes")
            need(reopen(archived_env,r1) == first and sha(binding_path.read_bytes()) == binding_pin,
                 "R1 archive or host enrollment changed")
            # An explicit negative invocation is NOT an automatic R2 delivery. It passes R2
            # bytes using R1's enrolled ID; the unchanged sink must refuse before any write.
            wrong = sink.invoke(sink_root,"deliver",r1_request,second)
            unenrolled = sink.invoke(sink_root,"lookup",request(r2),second)
            need(wrong == unenrolled == {"status":"REQUEST_NOT_ENROLLED","receipt":None} and
                 exact_local_receipt(sink,sink_root,r1_request,first) == accepted and
                 (sink_root/"receipts.sqlite").read_bytes() == pinned_sink and sink.row_count(sink_root) == 1,
                 "R2 borrowed R1's receipt or changed sink state")

            return {
                "schema":"og.synthetic.prepared-local-sink-join/v1","status":"PASS",
                "base":COMBINED_BASE, "checked_out_head":subprocess.check_output(
                    ["git","rev-parse","HEAD"],cwd=ROOT,text=True).strip(),
                "tested_files_sha256":inputs,
                "r1":{"capture":r1,"raw_bytes_base64":base64.b64encode(first).decode("ascii"),
                      "sink_rows_after_prepare":0,"host_admission_sha256":binding_pin,
                      "actual_fault":loss,"sender_status_after_missing_ack":caller_status,
                      "fresh_local_lookup_before_retry":accepted,"same_receipt_on_retry":True,"sink_rows_after_retry":1},
                "writer_lag":{"status":"PUBLICATION_LAG","new_prepared_stdout_bytes":0,
                              "archive_and_sink_unchanged":True,"r1_historical_reopen_matches":True},
                "r2":{"capture":r2,"raw_bytes_base64":base64.b64encode(second).decode("ascii"),
                      "local_acceptance":"NOT_OBSERVED","automatic_delivery":False,
                      "explicit_r2_using_r1_id":wrong["status"],"r2_lookup":unenrolled["status"]},
                "final":{"old_archive_record_unchanged":True,"old_reopened_bytes_unchanged":True,
                         "old_sink_row_and_database_unchanged":True,"sink_rows":1,
                         "owner_delivery":"NOT_OBSERVED","owner_reading":"NOT_OBSERVED",
                         "provider_delivery":"NOT_OBSERVED"},
            }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report",type=Path)
    args = parser.parse_args()
    raw = wire(run())+b"\n"
    if args.report:
        args.report.write_bytes(raw)
    else:
        sys.stdout.buffer.write(raw)


if __name__ == "__main__":
    main()
