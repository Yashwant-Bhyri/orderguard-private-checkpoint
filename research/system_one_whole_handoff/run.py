"""One continuous offline stock pickup → receiver → pinned OpenCode → portable operator presentation."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import signal
import stat
import subprocess
import sys
import tempfile
from unittest.mock import patch

from ..system_one_recipient_opencode import run as transport

ROOT=Path(__file__).resolve().parents[2]
UP="research.p3_review_job_pickup.read"
S1="research.system_one_pickup_receive.receive"
WIT="research.system_one_whole_handoff.witness"
SHA=lambda b:hashlib.sha256(b).hexdigest()
def wire(obj):return json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False,allow_nan=False).encode()
def need(ok,msg):
    if not ok:raise ValueError(msg)
def capped(path,n):
    with path.open("rb") as f:raw=f.read(n+1)
    need(0<len(raw)<=n,"unexpected or oversized fixture")
    return raw
def load(path,pin,n):
    raw=capped(path,n)
    need(SHA(raw)==pin,"fixture pin differs")
    return raw
def info(root):
    rows={}
    for path in [root,*root.rglob("*")]:
        st=path.lstat()
        need(len(rows)<512 and (stat.S_ISDIR(st.st_mode) or stat.S_ISREG(st.st_mode)) and st.st_size<=12_000_000,
             "requires small synthetic protected fixture, without links/special files")
        rows[str(path.relative_to(root))]=(st.st_dev,st.st_ino,st.st_mode,st.st_mtime_ns,st.st_uid,st.st_gid,
                                      st.st_nlink,SHA(path.read_bytes()) if stat.S_ISREG(st.st_mode) else None)
    return rows
def item(root,ref,n):
    need(isinstance(ref,list) and len(ref)==2,"expected relative fixture path and SHA")
    rel=Path(ref[0]);p=root/rel
    need(not rel.is_absolute() and '..' not in rel.parts and p.resolve()==p and p.is_file(),"path not an enrolled file")
    return p,load(p,ref[1],n)
def rule(op,path):return "("+op+" (subpath "+json.dumps(str(path))+"))"
def stock(root,allowed,mod,args,stdin=subprocess.DEVNULL):
    # For this protected fixture root, allow reads of only the selected producer subtree OR selected receiver enrollment.
    # All file writes/network are disallowed. stdin is an inherited read-only fd on the actual producer stdout spool.
    sb="(version 1)(allow default)(deny network*)(deny file-write*)"+rule("deny file-read*",root)+rule("allow file-read*",allowed)
    # realpath of an authorized file needs metadata on its parent components, not directory contents.
    for parent in allowed.parents:
        if parent==root or parent.is_relative_to(root):
            sb+="(allow file-read-metadata (literal "+json.dumps(str(parent))+"))"
    env={"HOME":str(root/"home"),"TMPDIR":str(root/"home"),"PATH":"/usr/bin:/bin","PYTHONDONTWRITEBYTECODE":"1"}
    with subprocess.Popen(["/usr/bin/sandbox-exec","-p",sb,sys.executable,"-B","-m",mod,*map(str,args)],cwd=ROOT,
        env=env,stdin=stdin,stdout=subprocess.PIPE,stderr=subprocess.PIPE) as p:
        try:out,err=p.communicate(timeout=20)
        except subprocess.TimeoutExpired:p.kill();p.communicate();raise
        need(p.returncode==0 and not err,"stock measured process failed: "+mod)
        return out,p.pid
def host_with_denial(root):
    def launch(argv,env,wr,timeout=25):
        # Preserve accepted host sandbox; additionally conceal actual protected upstream state and all reference oracles.
        profile="(version 1)(allow default)(deny network*)(deny file-write*)"+rule("allow file-write*",wr)+rule("deny file-read*",root)
        with subprocess.Popen(["/usr/bin/sandbox-exec","-p",profile,*map(str,argv)],stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,env=env,cwd=wr/"project",start_new_session=True) as p:
            try:out,err=p.communicate(timeout=timeout)
            except subprocess.TimeoutExpired:
                os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate()
                return {"pid":p.pid,"rc":p.returncode,"timed_out":True},out,err
            return {"pid":p.pid,"rc":p.returncode,"timed_out":False},out,err
    return launch

def run(plan,plan_sha256):
    need(sys.platform=="darwin","pinned offline macOS runtime required")
    for path,pin in {UP:"b2b9575828be5bda692b0fc3f3aeeb848995126c9eb2d6e1cfc3b78e07b804f6",
        S1:"af1cb8ed6d892a6847a661372e77159d2bb094440fa0dd2a97b0e07931dced52",
        "research.system_one_recipient_opencode.run":"30b9343062971fe89542bad04357de75b3c97f630d009c8f546d8627e7392b97"}.items():
        need(SHA((ROOT/(path.replace(".","/")+".py")).read_bytes())==pin,"component source pin mismatch")
    encoded=load(plan,plan_sha256,32768); spec=json.loads(encoded); root=Path(spec["root"]).resolve()
    tmp=Path(tempfile.gettempdir()).resolve()
    need(any(root!=base and root.is_relative_to(base) for base in (tmp,Path("/tmp").resolve())) and (root/"home").is_dir(),"requires a dedicated temporary synthetic root/home")
    need(encoded==wire(spec) and spec["schema"]=="og.whole-handoff.plan/v1" and len(spec["arms"])==2,"wrong plan interface")
    need(sorted(a["case"] for a in spec["arms"])==["complete","lag"] and len({a["run_id"] for a in spec["arms"]})==2,
         "require two distinct arms and fresh invocation IDs")
    initial=info(root); prepared=[]; results={}
    for a in spec["arms"]:
        files={k:item(root,a[k],131072) for k in ("pickup","system_one","recipient","frame","view","display")}
        pp,pickraw=files["pickup"];p=json.loads(pickraw);e=json.loads(files["recipient"][1]);r=json.loads(files["system_one"][1])
        frame,view,disp=[files[k][1] for k in ("frame","view","display")]
        need(frame.endswith(b"\n") and wire(json.loads(frame))+b"\n"==frame and wire(json.loads(view))==view
             and wire(json.loads(disp))==disp and r["wire_sha256"]==SHA(frame) and e["wire_sha256"]==SHA(view)
             and e["run_id"]==a["run_id"],"frozen wires or enrollment disagree")
        for k in ("scope","review","job_id","notice_id"):need(p[k]==e[k]==r[k],"independent target differs")
        need(e["status"]==("VERIFIED_PICKUP" if a["case"]=="complete" else "CURRENT_EVIDENCE_UNAVAILABLE"),"wrong enrolled status")
        need(pp.parent!=root and all(not files[k][0].is_relative_to(pp.parent) for k in
                  ("system_one","recipient","frame","view","display")),"producer can access other roles")
        prepared.append((a,files,p,e))
    for i,(a,files,p,e) in enumerate(prepared):
        other=prepared[1-i][1]["pickup"][0].parent
        pp=files["pickup"][0]; ff=files["frame"][1]; vv=files["view"][1];dd=files["display"][1]
        need(not other.is_relative_to(pp.parent),"unrelated producer not isolated")
        stable=lambda:need(info(root)==initial,"protected fixture changed")
        seen,_=stock(root,pp.parent,WIT,[pp]);obs=json.loads(seen);stable()
        case=a["case"];sc=e["scope"]
        need(obs["published_seq"]==p["pending"]["committed_seq"] and obs["published_head"]==p["pending"]["head_sha256"]
             and obs["pointer_sha256"]==a["pointer_sha256"],"different independently enrolled publication")
        need((case=="lag" and obs["writer_seq"]>obs["published_seq"] and obs["status"]=="PUBLICATION_LAG"
              and not obs["packet_present"]) or (case=="complete" and obs["status"]=="RESOLVED"
              and (obs["writer_seq"],obs["writer_head"])==(obs["published_seq"],obs["published_head"])
              and obs["receipt_sha256"]==p["evidence_receipt_sha256"]),"source did not witness enrolled arm")
        raw,pid=stock(root,pp.parent,UP,["--enrollment",pp,"--enrollment-sha256",a["pickup"][1],
                "--frontier-sha256",a["frontier_sha256"],"--tenant",sc["tenant"],"--book",sc["book"],
                "--generation",sc["generation"],"--job-id",e["job_id"],"--review",e["review"]])
        need(raw==ff,"actual pickup stdout differs from frozen oracle");stable()
        with tempfile.TemporaryDirectory(prefix="og-actual-wire-") as t:
            scratch=Path(t).resolve(); fp=scratch/"pickup.stdout";fp.write_bytes(raw)
            with fp.open("rb",buffering=0) as fd:
                fp.unlink()
                need(os.pread(fd.fileno(),len(raw)+1,0)==raw and fd.tell()==0,"spool not byte-exact")
                rp=files["system_one"][0];actual,rpid=stock(root,rp,S1,["--enrollment",rp,"--enrollment-sha256",a["system_one"][1]],fd)
                offset=fd.tell()
                need(offset==len(raw) and actual==vv,"stock receiver did not consume complete frame or emit exact view")
            stable()
            # Only measured receiver stdout is fed forward; the independent oracle is never an OpenCode tool input.
            vp=scratch/"actual-system-one.stdout";vp.write_bytes(actual)
            with patch.object(transport.host,"run",host_with_denial(root)):
                native=transport.run(vp,a["view"][1],files["recipient"][0],a["recipient"][1],a["run_id"],"deliver")
            stable()
        stage,=native["stages"];child=stage["recipient"]
        need(native["kernel_loopback_denied"] and native["native_calls"]==1 and stage["callbacks"]==2 and
             stage["native_call_ids"]==stage["callback_seen_tool_call_ids"]==[stage["ticket"]] and
             stage["native_output_sha256"]==stage["callback_body_sha256"]==child["ingress"]["input_sha256"]==SHA(actual)
             and stage["callback_body_bytes"]==child["ingress"]["bytes_read"]==len(actual) and child["accepted_ingress_equal"]
             and child["exit"]==0 and child["run_id"]==native["run_id"]==a["run_id"]
             and wire(stage["display"])==dd==wire(child["display"]) and child["stdout_sha256"]==SHA(dd),
             "continuous downstream child/call/display binding failed")
        display=stage["display"]
        need(display["job_status"]=="pending" and display["status"]==e["status"] and display["evidence_only"] is True
             and display["authorizes_action"] is False and all(display[k]==e[k] for k in ("scope","review","job_id","notice_id"))
             and ((case=="complete" and len(e["required"])==2 and display["required"]==e["required"] and
                 display["current_cut"]==e["current_cut"]) or (case=="lag" and "required" not in display and
                 "current_cut" not in display and display["message"]=="current evidence unavailable")),"invalid presentation")
        results[case]={"run_id":a["run_id"],"source_witness":obs,"pickup":{"pid":pid,"stdout_bytes":len(raw),"stdout_sha256":SHA(raw),
            "ends_in_lf":True},"system_one":{"pid":rpid,"stdin_offset_after_read":offset,"stdin_exact_match":True,
            "stdout_bytes":len(actual),"stdout_sha256":SHA(actual),"ends_in_lf":False},"native":stage,
            "protected_inventory_entries":len(initial),"protected_inventory_unchanged":True,"measured_pickups":1,
            "measured_system_one_receivers":1,"measured_opencode_processes":1,"measured_portable_recipients":1,
            "separate_stock_source_witness_reads":1,"denied_operation_attempt_counts":None}
    return {"schema":"og.whole-handoff.receipt/v1","arms":results,"authorizes_action":False,"default_changed":False}

if __name__=="__main__":
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument("--plan",required=True,type=Path);ap.add_argument("--plan-sha256",required=True)
    print(json.dumps(run(**vars(ap.parse_args())),indent=2,sort_keys=True,ensure_ascii=False))
