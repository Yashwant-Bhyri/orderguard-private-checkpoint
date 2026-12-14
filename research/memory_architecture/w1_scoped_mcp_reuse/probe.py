"""Frozen fresh-vs-retained Memory MCP benchmark, local synthetic only."""

import argparse
import asyncio
from contextlib import AsyncExitStack, asynccontextmanager, closing
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import os
import runpy
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DESIGN_COMMIT = "791544b90e99a655697c320c45664c0594a8ebb6"
PRODUCT_BASE = "9d4952fb3ef4c14412fc1a3aaaa204dad0d612b6"
DENSE = HERE.parent / "w1_dense_history_mcp" / "probe.py"
DENSE_SHA = "a7f42639a3feb8dadf1ec3203c6282906f893664e72b0ea63af699d42abaea15"
DESIGN_SHA = "c0f51946019a6e4bbe3215c5b4c69979126d16e7c3b6ef74503b1a52789b84e5"
ENV = "ORDERGUARD_MEMORY_EVIDENCE_"
STAMP = "2042-01-01T00:00:00Z"
TOOL = "read_current_memory_evidence"
ARCHIVE = "compare_memory_evidence"
KEY, FOREIGN, TICK = "stored_count", "south_only", 19
CAT = "fixture/catalog"
HEADER = "orderguard/writer-enrollment/v1"
HEADER_KIND = "memory-writer-enrollment-v1"
SOURCE_KIND = "memory-evidence-source-v1"
CAT_KIND = "memory-evidence-catalog-v1"
REC_KIND = "fictional-claim-record"
BARRIER_S = 0.02
ARMS = ("fresh","retained")
READS = {
    "initial": ("initial_current","initial_foreign"),
    "lag": ("lag_current","lag_history"),
    "corrected": ("corrected_current","corrected_history","corrected_foreign"),
}
RESTART = ("restart_current","restart_history","restart_foreign")
WORDS = {"r1":"北库 8 箱","r2":"北库 7 箱","s1":"南库独立 18 箱"}


def need(ok,note):
    if not ok:
        raise ValueError(note)


def clk():
    return time.perf_counter_ns()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def wire(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode("utf-8")


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT).decode().strip()


def body(rev):
    word = WORDS[rev]
    return f"{word}\r\n前段：この候補は例示。【確認】{word}\r\n"


def expected_proof(key,rev,seq):
    quote = WORDS[rev]
    exact = quote.encode("utf-8")
    prefix = (quote + "\r\n前段：この候補は例示。【確認】").encode("utf-8")
    raw = body(rev).encode("utf-8")
    end = len(prefix)+len(exact)
    need(raw[len(prefix):end]==exact and raw.find(exact)==0, "independent UTF-8 oracle is not a repeated span")
    return {"key":key,"revision":rev,"known_from":seq,"valid_from":1,"valid_until":20,
            "dependencies":[],"source_field":"body","encoding":"UTF-8","source_id":"occ/"+rev,
            "source_sha256":sha(raw),"start":len(prefix),"end":end,"span_sha256":sha(exact),"quote":quote}


def writer_frontier(path,scope):
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True,isolation_level=None)) as conn:
        conn.execute("PRAGMA query_only=ON")
        conn.execute("BEGIN")
        rows=conn.execute("SELECT id,n,seen_at,kind,origin,title,body,hash FROM log ORDER BY n").fetchall()
    last=""
    for expected_n,(sid,n,at,kind,origin,title,text,stored) in enumerate(rows,1):
        expected=sha(json.dumps((last,n,sid,at,kind,origin,title,text),ensure_ascii=False).encode())
        need(n==expected_n and origin==scope and expected==stored,"independent committed WAL chain differs")
        last=expected
    need(bool(rows),"writer has no committed enrollment")
    return {"sequence":len(rows),"head_sha256":last}


class Fixture:
    def __init__(self,root,book):
        from orderguard_memory.store import Memory
        self.root=root
        root.mkdir()
        self.scope,self.stream=f"fictional/reuse/{book}",f"fictional/writer/reuse/{book}"
        self.key=KEY if book=="north" else FOREIGN
        self.writer_path=root/"writer.sqlite"
        self.pointer=root/"active.json"
        self.writer=Memory(self.writer_path)
        need(self.writer.db.execute("PRAGMA journal_mode=WAL").fetchone()==("wal",),"real WAL required")
        self.writer.db.execute("PRAGMA wal_autocheckpoint=0")
        self.writer.add(HEADER,STAMP,HEADER_KIND,self.scope,"scoped fixture",wire({"scope":self.scope,
                        "stream":self.stream}).decode())
        self.append("r1" if book=="north" else "s1")
        self.initial=self.publish("initial")

    def append(self,rev):
        self.writer.add("occ/"+rev,STAMP,REC_KIND,self.scope,self.key,body(rev))
        return writer_frontier(self.writer_path,self.scope)

    def publish(self,name):
        from orderguard_memory.store import Memory
        frontier=writer_frontier(self.writer_path,self.scope)
        path=self.root/(name+".sqlite")
        need(not path.exists(),"publication artifact already exists")
        with closing(Memory(path).db) as conn:
            out=Memory(db=conn)
            rows=[]
            for n,sid,key,text in self.writer.db.execute(
                    "SELECT n,id,title,body FROM log WHERE kind=? ORDER BY n",(REC_KIND,)):
                rev=sid.split("/")[-1]
                raw=text.encode("utf-8")
                fragment=WORDS[rev].encode("utf-8")
                start=raw.rindex(fragment)  # independent oracle uses explicit byte prefix
                rows.append({"key":key,"revision":rev,"known_from":n,"previous":"r1" if rev=="r2" else None,
                             "valid_from":1,"valid_until":20,"deps":[],
                             "pointer":{"source_id":sid,"source_sha256":sha(raw),"start":start,"end":start+len(fragment),
                                        "span_sha256":sha(raw[start:start+len(fragment)])}})
                out.add(sid,STAMP,SOURCE_KIND,self.scope,key,text)
            cat=wire({"schema":"orderguard.memory.pinned-catalog/v1","scope":self.scope,
                      "through_cut":frontier["sequence"],"revisions":rows})
            out.add(CAT,STAMP,CAT_KIND,self.scope,"fixture catalog",cat.decode())
            need(out.verify(),"projected synthetic export does not verify")
        with path.open("rb") as f:
            os.fsync(f.fileno())
            raw=f.read()
        manifest={"schema":"orderguard.memory.publication/v1","scope":self.scope,"stream":self.stream,
                  "through":frontier["sequence"],"source_head":frontier["head_sha256"],"export":path.name,
                  "export_sha256":sha(raw),"catalog_id":CAT,"catalog_sha256":sha(cat)}
        pending=self.root/".active.next"
        with pending.open("wb") as file:
            file.write(wire(manifest))
            file.flush()
            os.fsync(file.fileno())
        pending.replace(self.pointer)
        fd=os.open(self.root,os.O_RDONLY|os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
        return manifest

    def verify_publication(self,pub):
        path=self.root/pub["export"]
        raw=path.read_bytes()
        need(raw[18:20]==b"\x01\x01" and sha(raw)==pub["export_sha256"] and
             json.loads(self.pointer.read_bytes())==pub,"publication pointer/image not independently pinned")
        with closing(sqlite3.connect(path.as_uri()+"?mode=ro",uri=True)) as conn:
            kind,scope,text=conn.execute("SELECT kind,origin,body FROM log WHERE id=?",(CAT,)).fetchone()
            need((kind,scope,sha(text.encode()))==(CAT_KIND,self.scope,pub["catalog_sha256"]),
                 "publication catalog is not independently pinned")
        need(pub["scope"]==self.scope and pub["stream"]==self.stream and
             not any(Path(str(path)+s).exists() for s in ("-wal","-shm","-journal")),"closed scope/export mismatch")

    def env(self):
        return {"PYTHONPATH":str(ROOT/"python"),"HOME":str(self.root),"ORDERGUARD_HOME":str(self.root),
                "OG_LLM":"replay","ORDERGUARD_OFFLINE":"1","ORDERGUARD_RECEIVER_URL":"",
                ENV+"SCOPE":self.scope,ENV+"WRITER_STREAM":self.stream,ENV+"WRITER_DB":str(self.writer_path),
                ENV+"PUBLICATION":str(self.pointer),ENV+"EXPORT":str(self.root/self.initial["export"]),
                ENV+"EXPORT_SHA256":self.initial["export_sha256"],ENV+"CATALOG_ID":CAT,
                ENV+"CATALOG_SHA256":self.initial["catalog_sha256"]}


def process_identity(pid):
    status={}
    for line in Path(f"/proc/{pid}/status").read_text().splitlines():
        key,_,value=line.partition(":")
        status[key]=value.strip()
    ticks=int(Path(f"/proc/{pid}/stat").read_text().rsplit(") ",1)[1].split()[19])
    return {"pid":pid,"start_ticks":ticks,"seccomp_filters":int(status["Seccomp_filters"]),
            "rss_kib":int(status["VmRSS"].split()[0]),"fd_count":len(os.listdir(f"/proc/{pid}/fd"))}


def same_proc(a,b):
    return (a["pid"],a["start_ticks"])==(b["pid"],b["start_ticks"])


def filter_count():
    return next(int(l.split()[1]) for l in Path("/proc/self/status").read_text().splitlines()
                if l.startswith("Seccomp_filters:"))


@asynccontextmanager
async def actual_session(env):
    from mcp import ClientSession,StdioServerParameters
    from mcp.client import stdio
    started=clk()
    spawned=[]
    normal=stdio._create_platform_compatible_process

    async def observe_spawn(*args,**kwargs):
        process=await normal(*args,**kwargs)
        observed=process_identity(process.pid)
        need(observed["seccomp_filters"]==filter_count(),"actual MCP child did not inherit the offline fence")
        spawned.append((process,observed,clk()))
        return process

    params=StdioServerParameters(command=sys.executable,args=["-B","-m","orderguard_mcp"],cwd=ROOT,env=env)
    async with AsyncExitStack() as stack:
        # Observe the SDK's actual returned child only; do not replace its launcher, stdio, or server.
        with patch.object(stdio,"_create_platform_compatible_process",observe_spawn):
            streams=await stack.enter_async_context(stdio.stdio_client(params))
        client=await stack.enter_async_context(ClientSession(*streams))
        await client.initialize()
        tools={tool.name:tool for tool in (await client.list_tools()).tools}
        ready=clk()
        need(set((TOOL,ARCHIVE))<=tools.keys() and tools[TOOL].annotations.readOnlyHint
             and tools[ARCHIVE].annotations.readOnlyHint and len(spawned)==1,"native MCP not ready/read-only")
        process,iden,observed_at=spawned[0]
        row={"identity":iden,"spawned_observed_ns":observed_at-started,
             "spawn_to_ready_ns":ready-started,"requests":[]}
        yield client,row
        close_started=clk()
    row["teardown_ns"]=clk()-close_started
    row["exit_code"]=process.returncode
    need(row["exit_code"]==0,"stdio did not exit cleanly")


def arguments(label):
    if label.endswith("history"):
        return ARCHIVE,{"claim_key":KEY,"valid_at":TICK,"earlier_known_cut":1,"later_known_cut":2}
    return TOOL,{"claim_key":FOREIGN if label.endswith("foreign") or label.startswith("control") else KEY,
                 "valid_at":TICK}


async def rpc(client,session,label):
    tool,args=arguments(label)
    t=clk()
    reply=await client.call_tool(tool,args)
    need(not reply.isError and len(reply.content)==1 and reply.content[0].type=="text","MCP failed")
    text=reply.content[0].text.encode("utf-8")
    response=json.loads(text)
    latency=clk()-t
    state=process_identity(session["identity"]["pid"])
    need(reply.structuredContent==response and same_proc(state,session["identity"]) and
         state["seccomp_filters"]==session["identity"]["seccomp_filters"],"response/process binding changed")
    row={"label":label,"tool":tool,"ready_to_parsed_response_ns":latency,"text_payload_bytes":len(text),
         "process_identity":[state["pid"],state["start_ticks"]],"rss_kib":state["rss_kib"],"fd_count":state["fd_count"]}
    session["requests"].append(row)
    return response


def expect_bundle(data,scope,seq,key,rev):
    need(data["scope"]==scope and data["known_cut"]==seq and data["valid_at"]==TICK
         and data["status"]=="EVIDENCE_RESOLVED" and data["authorizes_action"] is False
         and data["proofs"]==[expected_proof(key,rev,seq)],"exact independent proof oracle mismatch")


def validate(label,response,scope,stream,old,new,initial):
    need(response["authorizes_action"] is False,"unexpected authority")
    if label.endswith("history"):
        earlier,later=response["earlier"],response["later"]
        need(earlier["status"]=="NOT_YET_KNOWN" and earlier["proofs"]==[] and earlier["scope"]==scope
             and earlier["known_cut"]==1 and later["snapshot_sha256"]==initial["export_sha256"]
             and later["catalog_sha256"]==initial["catalog_sha256"],"historical input/cut drifted")
        expect_bundle(later,scope,2,KEY,"r1")
        return later["status"]
    frontier=new if label.startswith(("lag","corrected","restart")) else old
    need(response["scope"]==scope and response["stream"]==stream and
         response["sampled_writer_frontier"]==frontier,"actual frontier/scope differs from independent writer")
    if label=="lag_current" or label.endswith("foreign"):
        reason="PUBLICATION_LAG" if label=="lag_current" else "MISSING_EVIDENCE"
        need(response["status"]==reason and response["evidence"] is None and
             expected_proof(FOREIGN,"s1",2)["source_sha256"] not in json.dumps(response) and
             "occ/s1" not in json.dumps(response) and WORDS["s1"] not in wire(response).decode(),
             "lag/foreign output contained stale, partial or cross-scope proof")
        return reason
    need(response["status"]=="EVIDENCE_RESOLVED","expected exact current evidence")
    key,rev=(FOREIGN,"s1") if label.startswith("control") else (KEY,"r1" if label=="initial_current" else "r2")
    expect_bundle(response["evidence"],scope,frontier["sequence"],key,rev)
    return response["status"]


async def restart_client(config):
    need(filter_count()==config["seccomp_filters"],"fresh SDK client lacked inherited offline filter")
    async with actual_session(config["environment"]) as (client,session):
        responses={label:await rpc(client,session,label) for label in RESTART}
    return {"client_identity":process_identity(os.getpid()),"session":session,"responses":responses}


async def explicit_restart(env):
    t=clk()
    raw=wire({"environment":env,"seccomp_filters":filter_count()})
    p=await asyncio.create_subprocess_exec(sys.executable,"-B",str(Path(__file__).resolve()),"--restart-client",
                                           stdin=asyncio.subprocess.PIPE,stdout=asyncio.subprocess.PIPE,stderr=None)
    out,_=await asyncio.wait_for(p.communicate(raw),timeout=15)
    need(p.returncode==0,"external fresh SDK client did not complete cleanly")
    result=json.loads(out)
    need(result["client_identity"]["pid"]==p.pid and p.pid!=os.getpid(),"SDK client process did not restart")
    result["total_ns"]=clk()-t
    return result


async def arm(root,mode):
    setup=clk()
    root.mkdir()
    target,control=Fixture(root/"target","north"),Fixture(root/"control","south")
    try:
        old=writer_frontier(target.writer_path,target.scope)
        independent=writer_frontier(control.writer_path,control.scope)
        target.verify_publication(target.initial)
        control.verify_publication(control.initial)
        need(old["sequence"]==independent["sequence"]==2,"wrong fixture committed starting cuts")
        target_env,control_env=target.env(),control.env()
        result={"mode":mode,"fixture_setup_ns":clk()-setup,"target_sessions":[],"control_sessions":[],
                "status":{},"proof_receipts":{},"excluded_ns":{}}
        responses={}
        initial_pointer=target.pointer.read_bytes()
        original_path=target.root/target.initial["export"]
        original_image=original_path.read_bytes()
        control_pointer=control.pointer.read_bytes()
        new=None
        start=clk()
        async with AsyncExitStack() as kept:
            if mode=="retained":
                kept_target=await kept.enter_async_context(actual_session(target_env))
                result["target_sessions"].append(kept_target[1])
            for phase,labels in READS.items():
                if phase=="lag":
                    t=clk()
                    new=target.append("r2")
                    need(new["sequence"]==3 and old["head_sha256"]!=new["head_sha256"] and
                         target.pointer.read_bytes()==initial_pointer and
                         target.writer_path.with_name("writer.sqlite-wal").is_file(),"real correction did not outrun manifest")
                    result["excluded_ns"]["writer_append_and_verify"]=clk()-t
                if phase=="corrected":
                    t=clk()
                    pub=target.publish("corrected")
                    target.verify_publication(pub)
                    need((pub["through"],pub["source_head"])==(new["sequence"],new["head_sha256"]) and
                         pub["export_sha256"]!=target.initial["export_sha256"],"corrected publication did not follow writer")
                    result["excluded_ns"]["publication_and_verify"]=clk()-t
                for label in labels:
                    if mode=="fresh":
                        async with actual_session(target_env) as (client,session):
                            response=await rpc(client,session,label)
                        result["target_sessions"].append(session)
                    else:
                        response=await rpc(*kept_target,label)
                    result["status"][label]=validate(label,response,target.scope,target.stream,old,new,target.initial)
                    responses[label]=response
                t=clk()
                label="control_"+phase
                if mode=="fresh":
                    async with actual_session(control_env) as (client,session):
                        observed=await rpc(client,session,label)
                    result["control_sessions"].append(session)
                else:
                    if phase=="initial":
                        kept_control=await kept.enter_async_context(actual_session(control_env))
                        result["control_sessions"].append(kept_control[1])
                    observed=await rpc(*kept_control,label)
                need(writer_frontier(control.writer_path,control.scope)==independent and
                     control.pointer.read_bytes()==control_pointer,"independent writer/publication moved")
                result["status"][label]=validate(label,observed,control.scope,control.stream,independent,None,control.initial)
                responses[label]=observed
                result["excluded_ns"][label]=clk()-t
                if phase=="lag":
                    t=clk()
                    await asyncio.sleep(BARRIER_S)
                    result["excluded_ns"]["deliberate_barrier_wait"]=clk()-t
        if mode=="retained":
            # Startup/control calls were excluded in their phase; account for the separately retained
            # control's real teardown without excluding target teardown.
            result["excluded_ns"]["control_teardown"]=result["control_sessions"][0]["teardown_ns"]
        result["target_wall_ns"]=clk()-start
        result["useful_session_ns"]=result["target_wall_ns"]-sum(result["excluded_ns"].values())
        need(result["useful_session_ns"]>0 and target.env()==target_env and control.env()==control_env,
             "whole-session accounting or host scope/pins changed")
        # Fresh external SDK client and new production MCP child, after both original scope sessions close.
        restarted=await explicit_restart(target_env)
        for label,reply in restarted.pop("responses").items():
            result["status"][label]=validate(label,reply,target.scope,target.stream,old,new,target.initial)
            responses[label]=reply
        result["restart"]=restarted
        for sessions,count,width in [(result["target_sessions"],7,7 if mode=="retained" else 1),
                                      (result["control_sessions"],3,3 if mode=="retained" else 1)]:
            need(len(sessions)==(1 if mode=="retained" else count) and
                 sum(len(s["requests"]) for s in sessions)==count and all(len(s["requests"])==width for s in sessions),
                 "wrong observed process/session topology")
        identities=[(s["identity"]["pid"],s["identity"]["start_ticks"]) for s in
                    result["target_sessions"]+result["control_sessions"]+[restarted["session"]]]
        need(len(identities)==len(set(identities)) and original_path.read_bytes()==original_image and
             responses["lag_history"]==responses["corrected_history"]==responses["restart_history"] and
             responses["control_initial"]==responses["control_lag"]==responses["control_corrected"] and
             responses["corrected_current"]==responses["restart_current"],"scope/start event or stored proof changed")
        result["proof_receipts"]={label:sha(wire(value)) for label,value in responses.items()}
        result["correctness_inputs"]={"old_frontier":old,"new_frontier":new,"unaffected_frontier":independent,
                                     "initial_export":target.initial["export_sha256"],"corrected_export":pub["export_sha256"],
                                     "unaffected_export":control.initial["export_sha256"]}
        return result
    finally:
        target.writer.db.close()
        control.writer.db.close()


def pstat(samples):
    samples=sorted(samples)
    need(bool(samples),"empty timing series")
    return {"n":len(samples),"median_ns":statistics.median(samples),
            "p95_ns":samples[math.ceil(0.95*len(samples))-1],"max_ns":samples[-1]}


def summarize(pairs):
    gains=[]
    total={}
    fields={}
    for mode in ARMS:
        rows=[p["arms"][mode] for p in pairs]
        initial,warm,lag,rpc_bytes=[],[],[],[]
        for row in rows:
            calls=[r for session in row["target_sessions"] for r in session["requests"]]
            initial.append(calls[0]["ready_to_parsed_response_ns"])
            warm.extend(r["ready_to_parsed_response_ns"] for r in calls[1:])
            lag.extend(r["ready_to_parsed_response_ns"] for r in calls if r["label"]=="lag_current")
            rpc_bytes.extend(r["text_payload_bytes"] for r in calls)
        total[mode]={
            "first_start":pstat([r["target_sessions"][0]["spawn_to_ready_ns"] for r in rows]),
            "first_rpc":pstat(initial),"post_initial_rpc":pstat(warm),"lag_rpc":pstat(lag),
            "whole_useful_target":pstat([r["useful_session_ns"] for r in rows]),
            "explicit_restart":pstat([r["restart"]["total_ns"] for r in rows]),
            "fixture_setup":pstat([r["fixture_setup_ns"] for r in rows]),
            "deliberate_barrier_wait":pstat([r["excluded_ns"]["deliberate_barrier_wait"] for r in rows]),
            "source_transition_and_publication":pstat([r["excluded_ns"]["writer_append_and_verify"]+
                r["excluded_ns"]["publication_and_verify"] for r in rows]),
            "separately_enrolled_control":pstat([sum(v for k,v in r["excluded_ns"].items() if k.startswith("control"))
                                                  for r in rows]),
            "bounds":{"target_mcp_children_per_session":len(rows[0]["target_sessions"]),
                      "control_mcp_children_per_session":len(rows[0]["control_sessions"]),
                      "max_concurrent_mcp_children":1 if mode=="fresh" else 2,
                      "max_sampled_rss_kib_per_child":max(r["rss_kib"] for row in rows for session in
                          row["target_sessions"]+row["control_sessions"]+[row["restart"]["session"]] for r in session["requests"]),
                      "max_sampled_fds_per_child":max(r["fd_count"] for row in rows for session in
                          row["target_sessions"]+row["control_sessions"]+[row["restart"]["session"]] for r in session["requests"]),
                      "primary_rpc_payload_bytes":{"n":len(rpc_bytes),"min":min(rpc_bytes),"max":max(rpc_bytes)}},
        }
    for pair in pairs:
        f=pair["arms"]["fresh"]["useful_session_ns"]
        r=pair["arms"]["retained"]["useful_session_ns"]
        gains.append((f-r)/f)
    win=sum(x>0 for x in gains)
    for metric in ("post_initial_rpc","lag_rpc"):
        f,r=(total[a][metric]["p95_ns"] for a in ARMS)
        fields[metric]={"absolute_change_ns":r-f,"relative_change":(r-f)/f,
                        "failed_frozen_guard": r-f>10_000_000 and (r-f)/f>0.10}
    median=statistics.median(gains)
    eligible=median>=0.20 and win>=9 and not any(g["failed_frozen_guard"] for g in fields.values())
    return {"time_unit":"monotonic_ns","p95_rule":"empirical nearest rank, no SLO",
            "arm_timings":total,"paired_useful_gain_fraction":gains,"median_paired_gain_fraction":median,
            "retained_faster_pairs":win,"fresh_faster_pairs":sum(x<0 for x in gains),"tied_pairs":sum(x==0 for x in gains),
            "warm_and_lag_p95_guard":fields,"optional_research_continuation":eligible,
            "product_default_changed":False}


async def run(root,smoke):
    rounds=1 if smoke else 14
    all_pairs=[]
    freeze=None
    for i in range(rounds):
        warmup=i<2
        order=ARMS if i%2==0 else ARMS[::-1]
        pair_dir=root/f"fixture-pair-{i:02}"
        pair_dir.mkdir()
        arms={}
        for mode in order:
            arms[mode]=await arm(pair_dir/mode,mode)
        for key in ("status","proof_receipts","correctness_inputs"):
            need(arms["fresh"][key]==arms["retained"][key],f"paired exact logical output differs: {key}")
        stable={k:arms["fresh"][k] for k in ("proof_receipts","status","correctness_inputs")}
        if freeze is None:
            freeze=stable
        need(freeze==stable,"fixed input/correctness outputs changed across repetitions")
        all_pairs.append({"i":i,"phase":"warmup" if warmup else "measured","order":list(order),"arms":arms})
    return all_pairs,freeze


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report",type=Path)
    parser.add_argument("--smoke",action="store_true")
    parser.add_argument("--restart-client",action="store_true",help=argparse.SUPPRESS)
    args=parser.parse_args()
    if args.restart_client:
        raw=sys.stdin.buffer.read(16_385)
        need(0<len(raw)<=16384,"restart config outside fixture bounds")
        sys.stdout.buffer.write(wire(asyncio.run(asyncio.wait_for(restart_client(json.loads(raw)),timeout=13)))+b"\n")
        return
    need(args.report is not None,"--report required")
    need(sha((HERE/"DESIGN.md").read_bytes())==DESIGN_SHA and sha(DENSE.read_bytes())==DENSE_SHA,
         "frozen design or reviewed offline helper changed")
    product=("python/orderguard_memory","python/orderguard_mcp")
    need(subprocess.run(["git","diff","--quiet",PRODUCT_BASE,"--",*product],cwd=ROOT).returncode==0 and
         not git("ls-files","--others","--exclude-standard","--",*product),"pinned product code differs")
    if hasattr(sys.stdout,"reconfigure"):
        sys.stdout.reconfigure(line_buffering=True)
    with tempfile.TemporaryDirectory(prefix="og-scoped-mcp-reuse-") as tmp:
        root=Path(tmp)
        fence=runpy.run_path(str(DENSE))
        fence["restrict_env"](root)
        isolation=fence["offline"]()
        pairs,stable=asyncio.run(asyncio.wait_for(run(root,args.smoke),timeout=260))
        measured=[p for p in pairs if p["phase"]=="measured"]
        if not args.smoke:
            need(len(measured)==12 and [sum(tuple(p["order"])==o for p in measured)
                                      for o in (ARMS,ARMS[::-1])]==[6,6],"not twelve six/six measured pairs")
        result={"schema":"og.path1.scoped-mcp-reuse-calibration/v1","status":"SMOKE_PASS" if args.smoke else "PASS",
                "checkout":git("rev-parse","HEAD"),"design_commit":DESIGN_COMMIT,"design_sha256":DESIGN_SHA,
                "product_base":PRODUCT_BASE,"product_trees":{p:git("rev-parse",f"{PRODUCT_BASE}:{p}") for p in product},
                "offline_helper_sha256":DENSE_SHA,"offline":isolation,"correctness_failures":0,"stable_receipts":stable,
                "environment":{"python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,
                               "mcp":importlib.metadata.version("mcp"),"pydantic":importlib.metadata.version("pydantic"),
                               "host_observed_cpus":os.cpu_count()},
                "sample":{"warmups":len(pairs)-len(measured),"measured_pairs":len(measured),
                          "target_requests_per_arm":7,"independent_control_requests_per_arm":3,
                          "external_restart_requests_per_arm":3,"deliberately_held_wait_ns":int(BARRIER_S*1e9)},
                "summary":summarize(measured) if measured else None,"pairs":pairs}
        args.report.write_bytes(wire(result)+b"\n")
    print(f"{result['status']}: scoped actual MCP stdio with no stale proof or cross-scope evidence.")


if __name__=="__main__":
    main()
