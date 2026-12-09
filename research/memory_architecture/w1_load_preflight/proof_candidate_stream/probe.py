"""A small open-loop subprocess probe, strictly synthetic and offline."""
import argparse, base64, collections, hashlib, json, math, os, pathlib, platform
import sqlite3, subprocess, sys, tempfile, threading, time
from datetime import datetime, timezone

HERE = pathlib.Path(__file__).resolve().parent
DEFAULT_CANDIDATE = HERE.parent.parent / "w1_proof_receipt" / "candidate.py"
HZ = 40
SEED = "w1-load-cli-dev-r1"
N = 8
CYCLES = 10
b64 = lambda b: base64.b64encode(b).decode()
sha = lambda b: hashlib.sha256(b).hexdigest()
def canonical(v):
    return json.dumps(v, separators=(",",":"), ensure_ascii=True, sort_keys=True).encode()
def wrap(r):
    return {"ok":True,"result":r}
def fail(message):
    return {"ok":False,"error":message}
def scope(i):
    return {"tenant":f"F{i:02}","book":"test-book","role":"observer"}
def request(op, sc, **kw):
    return {"op":op,"scope":sc,**kw}

def build_plan():
    phases = {"preload":[],"timed":[],"reopen":[]}
    def add(phase, label, q, ans):
        lane = phases[phase]
        lane.append({"id":f"{phase}/{len(lane):03d}","label":label,"q":q,"expect":ans})
    def fact(i,ver,commit):
        sc=scope(i)
        # Same entity, field, revision, and occurrence names can appear in different scopes.
        val=f"量{i:02}.{ver:02}".encode()
        raw=("証:"+SEED+":").encode()+val+b"."
        pos=raw.index(val)
        item={"entity":"same-item","field":"amount-text","occ":"notice","revision":str(ver),"start":pos,"end":pos+len(val),"effective":7,"source_digest":sha(raw),"source_commit":commit,"commit":commit+1,"published":100+ver,"observed":1000+ver,"value_b64":b64(val)}
        return sc,raw,item
    def source(sc,raw,leaf):
        q=request("source",sc,**{k:leaf[k] for k in ("occ","revision","published","observed")},body_b64=b64(raw))
        return q, wrap({"source_digest":sha(raw),"commit":leaf["source_commit"]})
    def put(sc,leaf):
        q=request("put",sc,**{k:leaf[k] for k in ("entity","field","occ","revision","start","end","value_b64","effective")})
        return q,wrap({"commit":leaf["commit"]})
    def read(sc,leaf,cut):
        return request("read",sc,entity="same-item",fields=["amount-text"],valid_at=7,cut=cut),wrap({"cells":{"amount-text":leaf},"cut":cut,"valid_at":7,"scope":sc,"reducer":"leaf-step/v1"})
    def rawreq(sc,leaf,cut):
        return request("raw",sc,occ=leaf["occ"],revision=leaf["revision"],cut=cut)
    originals={}
    head=0
    for i in range(N):
        sc,raw,leaf=fact(i,0,head+1)
        add("preload","seed-source",*source(sc,raw,leaf))
        add("preload","seed-field",*put(sc,leaf))
        head+=2
        originals[i]=leaf
    initial=head
    current=dict(originals)
    for n in range(CYCLES):
        i=n%4; s,body,leaf=fact(i,1+n//4,head+1)
        old=current[i]
        add("timed","append-immutable-source",*source(s,body,leaf))
        add("timed","new-source-not-yet-accepted",*read(s,old,head+1))
        add("timed","extract-exact-field",*put(s,leaf))
        add("timed","current-after-correction",*read(s,leaf,head+2))
        add("timed","historic-even-after-correction",*read(s,originals[i],initial))
        add("timed","raw-exact-at-commit",rawreq(s,leaf,head+1),wrap({"scope":s,"occ":leaf["occ"],"revision":leaf["revision"],"commit":leaf["source_commit"],"published":leaf["published"],"observed":leaf["observed"],"source_digest":sha(body),"body_b64":b64(body)}))
        add("timed","new-revision-not-visible-yesterday",rawreq(s,leaf,head),fail("source unavailable at scoped cut"))
        add("timed","exact-origin",request("origin",s,**{k:leaf[k] for k in ("entity","field","commit","source_digest","value_b64")}),wrap(leaf))
        add("timed","reject-wrong-scope",rawreq(scope(7),leaf,head+2),fail("source unavailable at scoped cut"))
        q,_=read(s,leaf,head+3)
        add("timed","reject-future-cut",q,fail("unknown commit cut"))
        current[i]=leaf;head+=2
    for i in range(N):
        add("reopen","historic-after-restart",*read(scope(i),originals[i],initial))
        add("reopen","current-after-restart",*read(scope(i),current[i],head))
    return phases, head

def call_batch(candidate,db,phase):
    p=subprocess.run([sys.executable,"-B",str(candidate),str(db)],input=b"".join(canonical(x["q"])+b"\n" for x in phase),capture_output=True,timeout=12)
    if p.returncode!=0: raise RuntimeError(f"candidate exited {p.returncode}")
    return [json.loads(line) for line in p.stdout.splitlines()]

def timed_cli(candidate,db,phase):
    # No request is timed by waiting for the prior response. The child's interface
    # has no echoed ID, so correlate strictly by ordered lines and verify full payloads.
    proc=subprocess.Popen([sys.executable,"-B",str(candidate),str(db)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=0)
    arrived=[]; errs=[]; submitted=[]
    def receive():
        try:
            for line in proc.stdout:
                stamp=time.perf_counter_ns()
                arrived.append((stamp,json.loads(line)))
        except Exception as exc:
            errs.append(type(exc).__name__)
    watchdog=threading.Timer(15,proc.kill)
    watchdog.start()
    thread=threading.Thread(target=receive);thread.start()
    epoch=time.perf_counter_ns()+100_000_000
    try:
        for k,row in enumerate(phase):
            due=epoch+k*1_000_000_000//HZ
            delta=(due-time.perf_counter_ns())/1e9
            if delta>0:time.sleep(delta)
            begin=time.perf_counter_ns()
            body=canonical(row["q"])+b"\n"
            n=proc.stdin.write(body)
            if n!=len(body): raise RuntimeError("short request write")
            submitted.append((due,begin,time.perf_counter_ns()))
        proc.stdin.close();thread.join(10)
        proc.wait(timeout=3)
        if thread.is_alive() or proc.returncode!=0 or errs or proc.stderr.read(): raise RuntimeError("candidate process/protocol failure")
    finally:
        if proc.poll() is None:proc.kill();proc.wait()
        watchdog.cancel();proc.stdout.close();proc.stderr.close()
        if not proc.stdin.closed:proc.stdin.close()
    return epoch,submitted,arrived

def mismatch_ids(phase,actuals):
    bad=[x["id"] for x,y in zip(phase,actuals) if x["expect"]!=y]
    bad.extend(x["id"] for x in phase[len(actuals):])
    if len(actuals)>len(phase):bad.append("EXTRA_RESPONSE")
    return bad

def summary_latency(vals):
    xs=sorted(vals)
    return {k:round(xs[math.ceil(p*len(xs))-1]/1e6,3) for k,p in (("p50",.5),("p95",.95),("p99",.99),("max",1))} if xs else {}

def trial(candidate,phases,head):
    with tempfile.TemporaryDirectory() as d:
        db=pathlib.Path(d)/"synthetic.sqlite"
        prior=call_batch(candidate,db,phases["preload"])
        if mismatch_ids(phases["preload"],prior):raise RuntimeError("preload differed")
        epoch,sent,arr=timed_cli(candidate,db,phases["timed"])
        # A new process opens the DB; this is not a cold disk or crash test.
        reopened=call_batch(candidate,db,phases["reopen"])
        with sqlite3.connect(db.as_uri()+"?mode=ro",uri=True) as conn:
            clock=conn.execute("SELECT seq,kind FROM clock ORDER BY seq").fetchall()
        if len(sent)!=len(phases["timed"]):raise RuntimeError("offers missing")
        actuals=[r for _,r in arr]
        missing=mismatch_ids(phases["timed"],actuals)+mismatch_ids(phases["reopen"],reopened)
        by_op=collections.defaultdict(list)
        traces=[]
        for x,(due,begin,flushed),(observed,res) in zip(phases["timed"],sent,arr):
            by_op[x["q"]["op"]].append(observed-due)
            traces.append({"id":x["id"],"op":x["q"]["op"],"due_rel_ns":due-epoch,"offer_rel_ns":begin-epoch,"write_return_rel_ns":flushed-epoch,"response_rel_ns":observed-epoch,"response":res})
        expected_clock=[(i+1,"source" if i%2==0 else "put") for i in range(head)]
        peak=pend=0
        for _,delta in sorted([(b,1) for _,b,_ in sent]+[(s,-1) for s,_ in arr]):
            pend+=delta;peak=max(peak,pend)
        snapshot_end=epoch+len(phases["timed"])*1_000_000_000//HZ
        return {"preloaded_mutations_not_in_timed_counts":len(prior),"offered":len(sent),"timed_replies":len(arr),
                "timed_ok":sum(r.get("ok") is True for r in actuals),"timed_rejected":sum(r.get("ok") is False for r in actuals),
                "response_counts_by_operation":dict(collections.Counter(t["op"] for t in traces)),"timed_write_commits":sum(r.get("ok") and x["q"]["op"] in ("source","put") for x,r in zip(phases["timed"],actuals)),
                "reopen_read_checks":len(reopened),"mismatched_ids":missing,"result_sha256":sha(canonical(actuals)),"reopen_result_sha256":sha(canonical(reopened)),
                "clock_contiguous_and_in_declared_order":clock==expected_clock,"final_database_mutations":len(clock),
                "max_outstanding_including_process_and_transit":peak,"responses_observed_by_window_end":sum(t<=snapshot_end for t,_ in arr),
                "scheduled_to_response_ms_by_operation":{k:summary_latency(v) for k,v in by_op.items()},"offer_lateness_ms":summary_latency([b-a for a,b,_ in sent]),
                "observations":traces,"reopened":reopened}

def main():
    p=argparse.ArgumentParser();p.add_argument("--candidate",type=pathlib.Path,default=DEFAULT_CANDIDATE);p.add_argument("--out",type=pathlib.Path,required=True)
    args=p.parse_args(); ph,head=build_plan(); before=sha(args.candidate.read_bytes())
    args.out.mkdir(parents=True,exist_ok=False)
    (args.out/"frozen-plan.json").write_bytes(canonical(ph)+b"\n")
    planned_hash=sha(canonical(ph))
    trials=[trial(args.candidate,ph,head) for _ in range(2)]
    # Mutate an emitted historic value offline to show that matching counts aren't enough.
    replies=[v["response"] for v in trials[0]["observations"]]
    damaged=json.loads(json.dumps(replies))
    damaged[4]["result"]["cells"]["amount-text"]["source_digest"]="0"*64
    mutant=mismatch_ids(ph["timed"],damaged)
    checks={"no_semantic_or_cardinality_mismatches":all(not t["mismatched_ids"] for t in trials),
            "same_replies_after_repeats":len({(t["result_sha256"],t["reopen_result_sha256"]) for t in trials})==1,
            "no_lost_or_phantom_commits":all(t["clock_contiguous_and_in_declared_order"] and t["timed_write_commits"]==2*CYCLES for t in trials),
            "control_detects_changed_digest":mutant==["timed/004"],"candidate_unchanged":before==sha(args.candidate.read_bytes())}
    for i,t in enumerate(trials):
        (args.out/f"observations-{i+1}.json").write_bytes(canonical({"timed":t.pop("observations"),"reopened":t.pop("reopened")})+b"\n")
    report={"scope":"actual experimental W1 proof CLI only; no RMS, model, exchange, Stage 2, or production claim","seed":SEED,"rate_hz":HZ,"trials":trials,"checks":checks,"mutant_bad_ids":mutant,"plan_sha256_canonical_payload":planned_hash,"candidate_sha256":before,"probe_sha256":sha(pathlib.Path(__file__).read_bytes()),"python":platform.python_version(),"sqlite":sqlite3.sqlite_version,"generated_at":datetime.now(timezone.utc).isoformat()}
    (args.out/"report.json").write_text(json.dumps(report,indent=2,sort_keys=True)+"\n")
    print(json.dumps(checks,sort_keys=True))
    return 0 if all(checks.values()) else 1
if __name__=="__main__":
    raise SystemExit(main())
