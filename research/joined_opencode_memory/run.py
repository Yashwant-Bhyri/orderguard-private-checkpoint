"""Join native OpenCode CLI, stock Memory MCP, and the #14 operator transcript in one bounded paper experiment."""
import argparse
from contextlib import closing
from hashlib import sha256
import json
from pathlib import Path
import secrets
import shutil
import subprocess
import sys
import tempfile
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
CONTRACT=HERE.parent/"joined_evidence_contract"
sys.path[:0]=[str(CONTRACT),str(CONTRACT/"operator_review"),
              str(HERE.parent/"memory_architecture/native_compaction_next_request_v1")]
import probe as host
import test_memory_export as fixture
import transcript
from memory_export import canonical_bytes

TOOL="og_read_current_memory_evidence"
BINARY_SHA="4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422"


def need(cond, reason):
    if not cond:raise RuntimeError(reason)


def check(repo):
    need(sys.platform=="darwin" and not sys.flags.optimize and Path("/usr/bin/sandbox-exec").is_file() and
         host.SHA(host.BIN.read_bytes())==BINARY_SHA,"requires pinned OpenCode on macOS with OS sandbox")
    need(subprocess.check_output(["/usr/bin/git","-C",str(repo),"rev-parse","HEAD"],text=True).strip()==fixture.PIN,
         "requires exact reviewed Memory source checkout")
    fixture.pinned_repo(repo)


def main(repo):
    check(repo)
    sys.path[:0]=[str(repo/fixture.HELPER),str(repo/"python")]
    import accept
    from synthetic_fixture import STAMP
    from orderguard_memory.store import Memory
    with tempfile.TemporaryDirectory(prefix="og-native-joined-") as tmp:
        w=Path(tmp).resolve()
        env=host.prepare(w)
        shutil.copyfile(HERE/"adapter.mjs",w/"stub.mjs")
        # Run an actually denied network syscall under the same profile before inspecting evidence.
        control,out,_=host.run([sys.executable,"-I","-S","-B","-c",
            "import errno,socket;s=socket.socket();print(s.connect_ex(('127.0.0.1',9))==errno.EPERM)"],env,w)
        need(control["rc"]==0 and out.strip()==b"True","wrong network isolation")
        doc=w/"review";doc.mkdir()
        f=w/"enrolled-original";f.mkdir()
        later=w/"enrolled-current";later.mkdir()
        # Reuse #14's immutable enrollment/publication constructor. Replace its last callback only:
        # these setup calls perform NO stock read; all evidence DTOs must arrive through OpenCode.
        with patch.object(accept,"mcp",return_value=(None,None)):
            _,p0,s0,_=fixture.build_mcp(repo,f,"prior")
            _,p1,s1,_=fixture.build_mcp(repo,later,"corrected")
        active=f/"active.json";shutil.copyfile(f/"old.json",active)
        writer=f/"old-writer.sqlite"
        cfg=json.loads(env["OPENCODE_CONFIG_CONTENT"])
        cfg["compaction"]["auto"]=False
        cfg.update(mcp={"og":{"type":"local","enabled":True,"timeout":15000,
            "command":[sys.executable,"-B","-m","orderguard_mcp"],
            "environment":{"PYTHONPATH":str(repo/"python"),"ORDERGUARD_HOME":str(w/"home"),"OG_LLM":"replay",
            "ORDERGUARD_RECEIVER_URL":"","ORDERGUARD_MEMORY_EVIDENCE_SCOPE":fixture.SCOPE,
            "ORDERGUARD_MEMORY_EVIDENCE_WRITER_STREAM":fixture.STREAM,"ORDERGUARD_MEMORY_EVIDENCE_WRITER_DB":str(writer),
            "ORDERGUARD_MEMORY_EVIDENCE_PUBLICATION":str(active)}}},permission={"*":"deny",TOOL:"allow"})
        env.update(OPENCODE_CONFIG_CONTENT=json.dumps(cfg),OG_JOIN_PY=sys.executable,OG_JOIN_READER=str(HERE/"reader.py"),
                   OG_JOIN_ROOT=str(doc))
        db=w/"data/opencode/opencode.db"; sid=None; known=set();summary={};pids=[];prefix=[]
        def stage(phase,pin,sources,expect=None):
            nonlocal sid,prefix
            fresh=pin is not None
            ticket=secrets.token_hex(16) if fresh else "none"
            before=sorted(doc.glob("*.receipt"))
            if fresh:(doc/"ticket.json").write_bytes(canonical_bytes({"phase":phase,"ticket":ticket,"pin":pin,
                                                "sources":{k:v.decode() for k,v in sources.items()}}))
            nrows=len((w/"receipts").read_text().splitlines()) if (w/"receipts").exists() else 0
            argv=[host.BIN,"run","--model","ogfixture/only","--format","json"]
            argv+=["--session",sid] if sid else ["--title","Fictional source review"]
            proc,out,_=host.run(argv+["Review the enrolled fictional source."],dict(env,OG_JOIN_CALL=ticket,OG_JOIN_PHASE=phase),w,45)
            need(proc["rc"]==0 and not proc["timed_out"],"OpenCode run failed: "+phase)
            pids.append(proc["pid"])
            sessions,_,parts=host.native_rows(db)
            need(len(sessions)==1 and (sid is None or sid==sessions[0]),"native session mismatch")
            sid=sessions[0]
            calls={part["callID"]:part for _,part in parts if part.get("type")=="tool"}
            need(set(calls)-known==({ticket} if fresh else set()),"unexpected new native tool")
            events=[json.loads(r) for r in (w/"receipts").read_text().splitlines()[nrows:]]
            need(len(events)==(2 if fresh else 1) and all(x in events[-1]["history"] for x in known),
                 "older result not genuinely retained")
            known.update(calls)
            if not fresh:
                need(sorted(doc.glob("*.receipt"))==before and b"NO-FRESH-READ" in out and not events[-1]["handed"],
                     "retained result treated as fresh")
                summary[phase]={"new_read":False,"new_transcript_observation":False,"retained_native_results":len(known)}
                return
            call=calls[ticket]
            need(call["tool"]==TOOL and call["state"]["status"]=="completed" and call["state"]["input"]==
                 {"claim_key":fixture.ROOT,"valid_at":fixture.TICK},"wrong native tool result")
            need(events[0]["ask"] and not events[0]["handed"] and events[-1]["handed"] and ticket in events[-1]["history"],
                 "joined call and receiver were not bound")
            ack=json.loads((doc/(phase+".receipt")).read_bytes())
            # Native state.output is the stock tool text projected by OpenCode, not the local recipient's output.
            actual_raw=call["state"]["output"].encode()
            need(sha256(actual_raw).hexdigest()==ack["input_sha256"] and ack["ticket"]==ticket,
                 "native tool text differed from recipient stdin")
            dto=json.loads(actual_raw); view=ack["view"]; rows=view["observations"]
            need(rows[:-1]==prefix and ack["display"]==expect and ("TRANSCRIPT: "+expect).encode() in out,
                 "native CLI did not acknowledge the exact locally rendered transcript")
            prefix=rows
            summary[phase]={"new_read":True,"tool_status":dto["status"],"native_output_equals_reader_stdin":True,
                "known_cut":rows[-1]["known_cut"],"status":rows[-1]["status"],"display":expect,
                "spans":len(rows[-1]["evidence"] or []),"packet_sha256":ack["packet_sha256"],"earlier_rows_unchanged":True}
        labels=lambda n:f"Fictional appendix: limit {n} widgets. | Fictional root: scope {n} widgets."
        stage("prior",p0,s0,labels(25))
        # Mutate the SAME writer path through stock Memory.add; keep the old publication bound.
        with closing(Memory(writer).db) as conn:
            mem=Memory(db=conn)
            for key,_,d,body in fixture.declarations()[2:]:
                mem.add(d["source_id"],STAMP,"memory-evidence-source-v1",fixture.SCOPE,key,body)
            frontier=conn.execute("select n,hash from log order by n desc limit 1").fetchone()
            need(mem.verify() and tuple(frontier)==(p1["frontier"]["sequence"],p1["frontier"]["head_sha256"]),"wrong writer")
        stage("retained_only",None,None)
        stage("lag",p1,s1,"UNAVAILABLE")
        next_pointer=f/"next.json";shutil.copyfile(f/"new.json",next_pointer);next_pointer.replace(active)
        stage("corrected",p1,s1,labels(15))
        need(len(known)==3 and len(set(pids))==4 and [r["known_cut"] for r in prefix]==[3,5,5]
             and prefix[1]["evidence"] is None,"wrong trajectory")
        return {"schema":"og.native.host-memory-system-one-review/v1","memory_pin":fixture.PIN,
            "opencode_sha256":BINARY_SHA,"native_sessions":1,"native_host_processes":4,"new_native_reads":3,
            "loopback_connect_denied":True,"stages":summary,"owner_intent":"not_established",
            "real_model_used":False,"authorizes_action":False,"default_changed":False}


if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--memory-repo",required=True,type=Path)
    print(json.dumps(main(ap.parse_args().memory_repo.resolve()),indent=2,sort_keys=True))
