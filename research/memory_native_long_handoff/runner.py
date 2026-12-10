"""Run one synthetic long Memory journey through actual pinned OpenCode compaction and MCP."""

import argparse
from dataclasses import asdict
import json
from pathlib import Path
import secrets
import shutil
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
sys.path[:0] = [str(HERE.parent / "memory_long_handoff"),
                str(HERE.parent / "memory_architecture/native_compaction_next_request_v1")]

import probe as host
import runner as fixture

BINARY_SHA = "4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422"
TOOL = "og_read_src_memory_current"
READ_SCHEMA = "og.memory-native-tool.read/v1"
ENROLL_SCHEMA = "og.memory-native-tool.enrollment/v1"
PUBLICATION_SCHEMA = "og.memory-native-tool.publication/v1"
SUMMARY = "ARCHIVED TRANSCRIPT, NOT CURRENT: TRANSCRIPT: CURRENT VERIFIED 25 | KEEP_HYPOTHETICAL_PLAN"

add, digest, need, wire = fixture.add, fixture.digest, fixture.need, fixture.wire
MAIN, PEER = fixture.MAIN, fixture.PEER
PRODUCER, EFFECTIVE, ROOT, QUERY, BUDGET = fixture.PRODUCER, fixture.EFFECTIVE, fixture.ROOT, fixture.QUERY, fixture.BUDGET


def scope_db(path, scope):
    return fixture.Intake(path, fixture.Enrollment(scope, PRODUCER))


def load_sources(path):
    sources = {MAIN: [], PEER: []}
    with scope_db(path, MAIN) as svc:
        add(svc, MAIN, "appendix-v1", "parcel-ceiling", "Café bulletin: verified ceiling 25 parcels.")
        add(svc, MAIN, "rule-v1", "prior-condition", "Keep the night courier exception attached.")
        add(svc, MAIN, "root-v1", ROOT, "Transfer review, revision one.", "decision",
            deps=("appendix-v1", "rule-v1"))
    for scope, count in ((MAIN, 480), (PEER, 160)):
        with scope_db(path, scope) as svc:
            for i in range(count):
                arrival = f"doc-{i:04d}"
                body = f"Parcel morning progress transfer note {i:04d} from {scope.book}."
                ref = add(svc, scope, arrival, arrival, body)
                sources[scope].append((arrival, body.encode(), ref.seq))
    return sources


def correction(svc):
    add(svc, MAIN, "appendix-v2", "parcel-ceiling", "Café bulletin: verified ceiling 15 parcels.",
        "revision", target="appendix-v1")


def rebind(svc):
    add(svc, MAIN, "root-v2", ROOT, "Transfer review, revision two.", "decision",
        target="root-v1", deps=("appendix-v2", "rule-v1"))


def withdraw(svc):
    add(svc, MAIN, "appendix-v3", "parcel-ceiling", "Café bulletin: previous ceiling withdrawn.",
        "withdrawal", target="appendix-v2")


def pin(svc):
    cut = svc.store.capture(MAIN, EFFECTIVE)
    return {"committed_seq": cut.committed_seq, "head_sha256": cut.head_sha256}


def make_enrollment(w):
    # Compute host-approved exact heads without letting the real runtime output
    # enroll itself. Only deterministic writer setup is replayed here, not the lookup journey.
    preflight = w / "expected.sqlite"
    load_sources(preflight)
    with scope_db(preflight, MAIN) as svc:
        pins = [pin(svc)]
        for change in (correction, rebind, withdraw):
            change(svc)
            pins.append(pin(svc))
    enrollment = {"schema": ENROLL_SCHEMA, "scope": asdict(MAIN), "producer": PRODUCER,
                  "effective_tick": EFFECTIVE, "roots": [ROOT], "query": QUERY, "byte_budget": BUDGET,
                  "optional_limit": 0, "publications": pins}
    path = w / "tool-enrollment.json"
    raw = wire(enrollment)
    path.write_bytes(raw)
    return path, digest(raw), pins


def close_for_publish(path, enrollment_sha, expected_pin, svc):
    need(pin(svc) == expected_pin, "actual writer diverged from separately enrolled publication")
    temp = path.with_suffix(".next")
    temp.write_bytes(wire({"schema": PUBLICATION_SCHEMA, "enrollment_sha256": enrollment_sha, **expected_pin}))
    temp.replace(path)


def outcome(svc, archive=False):
    return svc.read_current(EFFECTIVE, (ROOT,), QUERY, byte_budget=BUDGET, optional_limit=0, archive=archive)


def tool_bytes(packet):
    return wire({"schema": READ_SCHEMA, "status": packet["status"] if packet is not None else "PUBLICATION_LAG",
                 "authorizes_action": False, "packet": packet})


def run():
    need(sys.platform == "darwin" and not sys.flags.optimize and host.SHA(host.BIN.read_bytes()) == BINARY_SHA,
         "native journey requires reviewed OpenCode 1.18.18 on macOS")
    expected = json.loads(fixture.EXPECTED.read_bytes())
    with tempfile.TemporaryDirectory(prefix="og-opencode-native-long-") as d:
        w = Path(d).resolve()
        env = host.prepare(w)
        shutil.copyfile(HERE / "adapter.mjs", w / "stub.mjs")
        control, output, _ = host.run([sys.executable, "-I", "-S", "-B", "-c",
            "import errno,socket;s=socket.socket();print(s.connect_ex(('127.0.0.1',9))==errno.EPERM)"], env, w)
        need(control["rc"] == 0 and output.strip() == b"True", "expected real network deny")
        enrollment, enrollment_sha, pins = make_enrollment(w)
        writer, publication = w / "writer.sqlite", w / "publication.json"
        sources = load_sources(writer)
        journal = fixture.Journal(writer, w / "native-journey-events.ndjson", sources)
        cfg = json.loads(env["OPENCODE_CONFIG_CONTENT"])
        cfg.update(mcp={"og": {"type": "local", "enabled": True, "timeout": 15000,
            "command": [sys.executable, "-B", "-m", "research.memory_native_tool.server", "--db", str(writer),
                        "--enrollment", str(enrollment), "--enrollment-sha256", enrollment_sha,
                        "--publication", str(publication)],
            "environment": {"PYTHONPATH": str(REPO)}}},
            permission={"*": "deny", TOOL: "allow"})
        recipient = w / "recipient.json"
        received = recipient.with_suffix(".received")
        env.update(OPENCODE_CONFIG_CONTENT=json.dumps(cfg), OG_NATIVE_TOOL=TOOL, OG_NATIVE_ARGS="{}",
                   OG_NATIVE_PY=sys.executable, OG_NATIVE_READER=str(HERE / "delivery_reader.py"),
                   OG_NATIVE_ENROLL=str(recipient))
        db = w / "data/opencode/opencode.db"
        sid, witness, archive, summary, summary_pin = None, None, None, None, None
        pids, known, stages = set(), set(), {}
        archive_raw, corrected_raw = None, None

        def stage(name, cut, *, packet=None, fresh=True, worker="reader-b"):
            nonlocal sid, witness
            journal.record(name, cut)
            ticket = secrets.token_hex(16) if fresh else "none"
            received.unlink(missing_ok=True)
            if fresh:
                recipient.write_bytes(wire({"phase": name, "native_call_id": ticket,
                    "archive": archive, "summary": summary, "tool_output_sha256": digest(tool_bytes(packet)),
                    "recipient": {"scope": asdict(MAIN), "root": ROOT, "worker": worker,
                                  "archive_receipt": archive["receipt_sha256"],
                                  "current_cut": asdict(cut), "planned_parcels": 20,
                                  "summary_sha256": summary_pin,
                                  "current_receipt": packet.get("receipt_sha256") if packet else None}}))
            trace = w / "receipts"
            count = len(trace.read_bytes().splitlines()) if trace.exists() else 0
            args = [host.BIN, "run", "--model", "ogfixture/only", "--format", "json"]
            args += ["--session", sid] if sid else ["--title", "Native fictional Memory handoff"]
            message = ("FICTIONAL-COMPACTION-PADDING " + "test " * 6800 if name == "compaction"
                       else "Review the enrolled fictional parcel source.")
            proc, output, error = host.run(args + [message],
                dict(env, OG_NATIVE_CALL=ticket, OG_NATIVE_PHASE=name), w, 45)
            need(proc["rc"] == 0 and not proc["timed_out"],
                 f"native stage failed/stalled ({name}): {error.decode(errors='replace')[:600]}")
            pids.add(proc["pid"])
            sessions, messages, parts = host.native_rows(db)
            need(len(sessions) == 1 and (sid is None or sessions[0] == sid), "wrong native session")
            sid = sessions[0]
            seen = {x["callID"]: x for _, x in parts if x.get("type") == "tool"}
            need(set(seen) - known == ({ticket} if fresh else set()), f"wrong native tool call IDs ({name})")
            callbacks = [json.loads(line) for line in trace.read_bytes().splitlines()[count:]]
            if name == "compaction":
                summaries = [(mid, m) for mid, m in messages if m.get("agent") == "compaction" and m.get("summary") is True]
                markers = [mid for mid, data in parts if data.get("type") == "compaction"]
                need(len(summaries) == len(markers) == 1 and summaries[0][1]["parentID"] == markers[0],
                     "no real linked native compaction")
                mid = summaries[0][0]
                texts = [p["text"] for ref, p in parts if ref == mid and p.get("type") == "text"]
                need(texts == [SUMMARY], "compaction lost the verified archival display")
                comp = [i for i, r in enumerate(callbacks) if r["model"] == "summary"]
                need(len(comp) == 1 and callbacks[comp[0]]["sawArchive"] and
                     any(r["model"] == "only" and r["sawSummary"] for r in callbacks[comp[0] + 1:]),
                     "real summary did not cross both callbacks")
                witness = mid
                stages[name] = {"new_native_read": False, "native_summary_records": 1,
                                "summary_sha256": digest(SUMMARY.encode()), "archive_consumed": True,
                                "ordinary_callback_saw_summary": True}
            elif witness:
                need(any(ref == witness and p.get("text") == SUMMARY for ref, p in parts)
                     and all(r["model"] == "only" and r["sawSummary"] for r in callbacks),
                     "stored compaction summary was not delivered after native reopen")
            if not fresh:
                need(not received.exists() and not any(r["ask"] or r["delivered"] for r in callbacks)
                     and b"NO-FRESH-READ" in output, "summary or old transcript yielded a current proof")
                if name != "compaction":
                    stages[name] = {"new_native_read": False, "new_recipient_receipt": False,
                                    "summary_in_callback": bool(witness)}
                return
            need(len(callbacks) == 2 and callbacks[0]["ask"] and not callbacks[0]["delivered"]
                 and callbacks[1]["delivered"] and ticket in callbacks[1]["seen"],
                 f"native callback did not send a new tool result ({name})")
            call = seen[ticket]
            need(call["tool"] == TOOL and call["state"]["status"] == "completed" and call["state"]["input"] == {},
                 "native tool name or arguments drifted")
            raw = call["state"]["output"].encode()
            ack = json.loads(received.read_bytes())
            need(ack.pop("native_call_id") == ticket and ack["input_sha256"] == digest(raw)
                 and raw == tool_bytes(packet) and ("TRANSCRIPT: " + ack["display"]).encode() in output,
                 "native tool persistence/input/stdin/CLI trace mismatch")
            keys = ("earlier_basis", "current_proof", "next_step")
            need(all(ack[k] == expected[name][k] for k in keys), f"wrong graded answers ({name})")
            known.add(ticket)
            stages[name] = {**ack, "native_call_identity_verified": True, "new_native_read": True,
                            "known_cut": cut.committed_seq, "source_status": json.loads(raw)["status"],
                            "prior_summary_in_callback": bool(witness)}
            return ack

        with scope_db(writer, MAIN) as svc:
            cut = svc.store.capture(MAIN, EFFECTIVE)
            close_for_publish(publication, enrollment_sha, pins[0], svc)
            archive = outcome(svc, archive=True)
            archive_raw = wire(archive)
            a = stage("original", cut, packet=archive, worker="reader-a")
            stage("compaction", cut, fresh=False)
            summary_pin = fixture.compact_summary(w / "capsule.json", archive, archive,
                                                  a["current_proof"]["ceiling"], journal)
            summary = json.loads((w / "capsule.json").read_bytes())
        with scope_db(writer, MAIN) as svc:
            correction(svc)
            cut = svc.store.capture(MAIN, EFFECTIVE)
            stage("retained_only", cut, fresh=False)
            stage("publication_lag", cut, packet=None)
            close_for_publish(publication, enrollment_sha, pins[1], svc)
            stage("revision_unbound", cut, packet=outcome(svc))
            rebind(svc)
            cut = svc.store.capture(MAIN, EFFECTIVE)
            close_for_publish(publication, enrollment_sha, pins[2], svc)
            fresh = outcome(svc, archive=True)
            corrected_raw = wire(fresh)
            a = stage("corrected", cut, packet=fresh)
            summary_pin = fixture.compact_summary(w / "capsule.json", archive, fresh,
                                                  a["current_proof"]["ceiling"], journal)
            summary = json.loads((w / "capsule.json").read_bytes())
        with scope_db(writer, MAIN) as svc:
            withdraw(svc)
            cut = svc.store.capture(MAIN, EFFECTIVE)
            close_for_publish(publication, enrollment_sha, pins[3], svc)
            stage("withdrawn", cut, packet=outcome(svc), worker="reader-c")
            need(wire(svc.store.reopen(MAIN, archive["receipt_sha256"])) == archive_raw and
                 wire(svc.store.reopen(MAIN, fresh["receipt_sha256"])) == corrected_raw and
                 svc.store.reopen(PEER, archive["receipt_sha256"]) is None,
                 "archive reopened with different bytes or crossed scope")
        need(len(known) == 5 and len(pids) == 7 and witness is not None, "wrong final native journey counts")
        return {"schema": "og.native-long-memory-handoff/v1", "synthetic_only": True,
                "opencode_sha256": BINARY_SHA, "authorizes_action": False, "model_used": False,
                "native_sessions": 1, "native_cli_processes": len(pids), "native_mcp_calls": len(known),
                "network_loopback_denied": True, "archives_reproduce_exactly": True,
                "initial_source_documents": {s.book: len(rows) for s, rows in sources.items()},
                "replayed_local_source_lookups": journal.summary(), "stage_order": list(stages), "stages": stages}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.parse_args()
    print(json.dumps(run(), ensure_ascii=False, indent=2, sort_keys=True))
