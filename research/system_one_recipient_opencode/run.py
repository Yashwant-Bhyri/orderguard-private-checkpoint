"""Run ONE synthetic arms-length OpenCode transport, not a pickup replay."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import secrets
import shutil
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"memory_architecture/native_compaction_next_request_v1"))
import probe as host
CLI=HERE.parent/"system_one_recipient_stdio/recipient.py"
HOST_PIN="4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422"
CLI_PIN="2abde600900ab9a57b6f93f1f5468a15826257d1851d2ff7008368de9eb753f7"
MODES=("deliver","missing","wrong-call","retained","ambiguous")
REFUSAL={"authorizes_action":False,"status":"WITHHELD_UNVERIFIED"}
def h(b):return hashlib.sha256(b).hexdigest()
def wire(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def need(x,msg):
    if not x: raise RuntimeError(msg)
def load(path,pin,limit):
    with path.open('rb') as f:raw=f.read(limit+1)
    need(0<len(raw)<=limit and h(raw)==pin,"pre-frozen fixture input not available")
    return raw

def run(frame,frame_sha256,enrollment,enrollment_sha256,run_id,mode):
    need(sys.platform=="darwin" and Path("/usr/bin/sandbox-exec").is_file() and h(host.BIN.read_bytes())==HOST_PIN
         and h(CLI.read_bytes())==CLI_PIN,"pinned offline Mac host and unchanged accepted CLI required")
    need(re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.:/-]{0,127}",run_id) and mode in MODES,"invalid invocation")
    raw=load(frame,frame_sha256,65536); frozen=load(enrollment,enrollment_sha256,131072);e=json.loads(frozen)
    need(frozen==wire(e) and re.fullmatch(r"[0-9a-f]{64}",e["wire_sha256"]),"invalid fixture enrollment")
    try:
        parsed=json.loads(raw)
    except (UnicodeError,ValueError,RecursionError):
        parsed=None
    valid_view=isinstance(parsed,dict) and parsed.get("schema")=="og.system-one-pickup-view/v1"
    with tempfile.TemporaryDirectory(prefix="og-read-only-views-") as ctl, tempfile.TemporaryDirectory(prefix="og-native-view-") as tmp:
        w=Path(tmp).resolve(); safe=Path(ctl).resolve()
        src=safe/"pinned.view";src.write_bytes(raw);en=safe/"pinned.enrollment";en.write_bytes(frozen)
        env=host.prepare(w);shutil.copyfile(HERE/"adapter.mjs",w/"stub.mjs")
        probe,out,_=host.run([sys.executable,"-I","-S","-B","-c",
               "import errno,socket;print(socket.socket().connect_ex(('127.0.0.1',9))==errno.EPERM)"],env,w)
        need(probe["rc"]==0 and out.strip()==b"True","network denial not observed")
        cfg=json.loads(env["OPENCODE_CONFIG_CONTENT"]);cfg["compaction"]["auto"]=False
        srv_mode=mode if mode in ("missing","ambiguous") else "deliver"
        cfg.update(mcp={"fixture":{"type":"local","enabled":True,"timeout":12000,
            "command":[sys.executable,"-I","-B",str(HERE/"tool.py"),str(src),frame_sha256,srv_mode]}},
            permission={"*":"deny","fixture_view":"allow"})
        env.update(OPENCODE_CONFIG_CONTENT=json.dumps(cfg),OG_PY=sys.executable,OG_CLI=str(CLI),OG_BRIDGE=str(HERE/"bridge.py"),
                   OG_ENROLL=str(en),OG_RUN=run_id,OG_PIN=enrollment_sha256,OG_EXPECT=e["wire_sha256"])
        db=w/"data/opencode/opencode.db"; tape=w/"receipts";sid=None;known=set();stages=[]
        for stage in (["seed","retained"] if mode=="retained" else [mode]):
            ticket=secrets.token_hex(16); ack=w/(ticket+".receipt")
            n=len(tape.read_text().splitlines()) if tape.exists() else 0
            args=[host.BIN,"run","--model","ogfixture/only","--format","json"]+(
                ["--session",sid] if sid else ["--title","Synthetic read-only operator"])
            m,out,_=host.run(args+["Show only evidence from the enrolled tool result."],
                   dict(env,OG_TICKET=ticket,OG_MODE=stage,OG_ACK=str(ack)),w,45)
            need(m["rc"]==0 and not m["timed_out"] and tape.is_file(),"native invocation failed")
            sessions,_,parts=host.native_rows(db);need(len(sessions)==1 and (sid is None or sid==sessions[0]),"wrong session")
            sid=sessions[0]
            calls={p["callID"]:p for _,p in parts if p.get("type")=="tool"}
            fresh=set(calls)-known
            wanted=("wrong"+ticket) if stage=="wrong-call" else ticket
            need(fresh==({wanted} if stage!="retained" else set()),"wrong native invocation count or ID")
            rs=[json.loads(x) for x in tape.read_text().splitlines()[n:]];r=rs[-1]
            need(len(rs)==(1 if stage=="retained" else 2) and all(not a["handed"] for a in rs[:-1]),"unexpected callback")
            if stage=="retained":need(known and known.issubset(r["seen"]) and not r["fresh_parts"],"old result not actually visible")
            native_hash=None
            if fresh:
                p=calls[wanted];state=p["state"]
                need(p["tool"]=="fixture_view" and state["status"]=="completed" and state["input"]=={},"wrong tool/state")
                b=state["output"].encode();native_hash=h(b)
                if stage in ("deliver","wrong-call","seed"):need(b==raw,"native tool changed prebound frame")
                if stage=="missing":need(b==b"NO-ENROLLED-VIEW","missing control returned a source")
                if stage=="ambiguous":need(b.count(raw)==2,"two actual candidate frames not observed")
                need(wanted in r["seen"],"native output did not reach callback")
            known.update(fresh)
            child=json.loads(ack.read_bytes()) if ack.exists() else None
            expected_launch=stage=="deliver" and h(raw)==e["wire_sha256"] and valid_view
            need(bool(child)==bool(r["handed"])==expected_launch, "unexpected downstream launch or missing witness: "+str(
                (stage, r["fresh_parts"], r["callback_bytes"], r["native_text_leaf_hashes"])))
            display=child["display"] if child is not None else REFUSAL
            # Native CLI emits a stream of JSON events: compare the actual host-visible text *bytes*, not substrings.
            shown=[v["part"]["text"] for line in out.splitlines() if (v:=json.loads(line)).get("type")=="text"]
            need(shown==[wire(display).decode()] and h(wire(display))==r["display_sha256"],"native visible disposition mismatch")
            if child:
                need(r["callback_body_sha256"]==native_hash==child["ingress"]["input_sha256"]==h(raw)
                     and child["ingress"]["bytes_read"]==r["callback_bytes"]==len(raw)
                     and child["run_id"]==child["ingress"]["run_id"]==run_id and
                     child["stdout_sha256"]==h(wire(display)), "cross-boundary receipt mismatch")
                if child["exit"]==0:need(child["accepted_ingress_equal"] and display["authorizes_action"] is False,"no disposition")
                else:need(child["exit"]==2 and display==REFUSAL,"unverified presentation")
            stages.append({"phase":stage,"ticket":ticket,"host_process_pid":m["pid"],"callbacks":len(rs),
                "new_native_calls":len(fresh),"native_call_ids":sorted(fresh),"callback_seen_tool_call_ids":r["seen"],
                "callback_role":"tool" if r["seen"] else None,"callback_tool":"fixture_view" if r["seen"] else None,
                "retained_results_visible":len(set(r["seen"])-fresh),"observed_matching_fresh_parts":r["fresh_parts"],
                "callback_body_sha256":r["callback_body_sha256"],"native_output_sha256":native_hash,
                "callback_body_bytes":r["callback_bytes"],"recipient":child,"display":display})
        need(src.read_bytes()==raw and en.read_bytes()==frozen,"prebound inputs changed")
        return {"schema":"og.offline-opencode-view-transport/v1","mode":mode,"run_id":run_id,
                "native_calls":len(known),"sessions":1,"kernel_loopback_denied":True,"stages":stages}

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__,allow_abbrev=False)
    for k in ("frame","enrollment"):ap.add_argument("--"+k,type=Path,required=True);ap.add_argument("--"+k+"-sha256",required=True)
    ap.add_argument("--run-id",required=True);ap.add_argument("--mode",required=True,choices=MODES)
    print(json.dumps(run(**vars(ap.parse_args())),sort_keys=True,ensure_ascii=False,indent=2))
