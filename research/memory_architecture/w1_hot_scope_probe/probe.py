"""True W1 candidate reads behind two candidate-independent bounded queue topologies."""
import argparse, base64, collections, datetime, hashlib, json, os, platform
import pathlib, queue, select, sqlite3, subprocess, sys, tempfile, threading, time

HERE=pathlib.Path(__file__).resolve().parent
CANDIDATE=HERE.parent/"w1_proof_receipt"/"candidate.py"
CANDIDATE_HASH="5969aa97a940084a41c8d80a9a9a86cd39ff28695cec6aa90d99efe59d1d975e"
STALLED_UNTIL_MS=320
WINDOW_END_MS=480
STOP=object()
digest=lambda b:hashlib.sha256(b).hexdigest()
wire=lambda x:json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
b64=lambda b:base64.b64encode(b).decode("ascii")
now=time.perf_counter_ns
def sleep_to(at):
    left=(at-now())/1e9
    if left>0:time.sleep(left)
def scope(k):
    return {"tenant":"sandbox-"+k,"book":"book-A","role":"review"}
def q(k,op,**kw):
    return {"op":op,"scope":scope(k),**kw}
def yes(result):
    return {"ok":True,"result":result}
def fixture():
    setup=[];queries={}
    for k,j in (("hot",0),("cold",1)):
        # Identical identifiers, differing byte values. Byte offsets include a UTF-8 prefix.
        v=("刻-"+k).encode(); prefix="数字:".encode(); body=prefix+v+b"."
        seq=2*j+1
        base={"occ":"note","revision":"1","published":17,"observed":19}
        part={"entity":"same","field":"text","occ":"note","revision":"1","start":len(prefix),"end":len(prefix)+len(v),"value_b64":b64(v),"effective":0}
        leaf=dict(part,commit=seq+1,source_commit=seq,source_digest=digest(body),published=17,observed=19)
        setup.append((q(k,"source",**base,body_b64=b64(body)),yes({"commit":seq,"source_digest":digest(body)})))
        setup.append((q(k,"put",**part),yes({"commit":seq+1})))
        queries[(k,"read")]=(q(k,"read",entity="same",fields=["text"],valid_at=1,cut=4),
              yes({"cells":{"text":leaf},"scope":scope(k),"cut":4,"valid_at":1,"reducer":"leaf-step/v1"}))
        queries[(k,"raw")]=(q(k,"raw",occ="note",revision="1",cut=4),yes(dict(base,scope=scope(k),commit=seq,source_digest=digest(body),body_b64=b64(body))))
        queries[(k,"future")]=(q(k,"raw",occ="note",revision="1",cut=5),{"ok":False,"error":"unknown commit cut"})
    return setup,queries

def make_plan():
    # Two early hot requests can occupy both shared workers; subsequent independent
    # offers interleave. This is a predeclared skew case, not randomized traffic.
    pairs=[(0,"hot"),(12,"hot")]
    for i in range(10):
        pairs.append((32+19*i,"hot"))
        if i%2==0:pairs.append((40+19*i,"cold"))
    pairs.extend([(245,"cold"),(355,"cold"),(380,"hot"),(400,"cold"),(425,"hot"),(450,"cold")])
    pairs.sort()
    per=collections.Counter()
    _,qs=fixture()
    out=[]
    for offs,lane in pairs:
        i=per[lane];per[lane]+=1
        kind="future" if i==6 else ("read" if i%2==0 else "raw")
        ask,ans=qs[lane,kind]
        out.append({"id":f"{lane}/{i:02}","ms":offs,"scope_key":lane,"kind":kind,"q":ask,"expected":ans})
    return out

def can_separate(domains_a,domains_b):
    # A declaration checked by this specimen, NOT domain discovery or authZ.
    return bool(domains_a and domains_b) and domains_a.isdisjoint(domains_b)

class Client:
    def __init__(self,db):
        self.p=subprocess.Popen([sys.executable,"-B",str(CANDIDATE),str(db)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=0)
    def ask(self,req):
        body=wire(req)+b"\n"
        if self.p.stdin.write(body)!=len(body):raise RuntimeError("short write")
        if not select.select([self.p.stdout],[],[],3)[0]:raise RuntimeError("reply timeout")
        line=self.p.stdout.readline()
        if not line:raise RuntimeError("CLI exited without reply")
        return json.loads(line)
    def close(self):
        self.p.stdin.close()
        try: rc=self.p.wait(timeout=2)
        except subprocess.TimeoutExpired:
            self.p.kill(); self.p.wait(); raise
        finally: self.p.stdout.close(); self.p.stderr.close()
        if rc:raise RuntimeError("CLI exit status "+str(rc))
def run(mode,stall,plan):
    setup,qs=fixture()
    if mode=="isolated" and not can_separate({"tenant/hot/note@4"},{"tenant/cold/note@4"}):raise ValueError("not disjoint")
    with tempfile.TemporaryDirectory() as d:
        db=pathlib.Path(d)/"probe.sqlite"
        c=Client(db)
        try:
            for req,expected in setup:
                if c.ask(req)!=expected:raise RuntimeError("preload mismatch")
        finally:c.close()
        # Two ready, warm CLI subprocesses for both topologies; same database,
        # same inputs, same *total* waiting capacity (4) and service slots (2).
        clients=[]
        for i in range(2):
            c=Client(db);clients.append(c)
            req,expected=qs["cold","raw"]
            if c.ask(req)!=expected:raise RuntimeError("warmup mismatch")
        if mode=="shared":
            a=queue.Queue(4);lanes=[a,a];routes={"hot":a,"cold":a}
        else:
            a,b=queue.Queue(2),queue.Queue(2);lanes=[a,b];routes={"hot":a,"cold":b}
        tasks=[];enq_rows=[];locks=threading.Lock()
        def work(slot):
            while True:
                packet=lanes[slot].get()
                try:
                    if packet is STOP:return
                    x,epoch=packet; start=now()-epoch
                    if stall and x["scope_key"]=="hot":
                        sleep_to(epoch+STALLED_UNTIL_MS*1_000_000) # adapter gate only
                    invoked=now()-epoch
                    try:reply=clients[slot].ask(x["q"]);err=None
                    except Exception as exc:reply=None;err=type(exc).__name__+":"+str(exc)
                    end=now()-epoch
                    with locks: tasks.append({"id":x["id"],"worker":slot,"dequeued_ns":start,"invoked_ns":invoked,"ended_ns":end,"reply":reply,"error":err})
                finally:lanes[slot].task_done()
        threads=[threading.Thread(target=work,args=(i,)) for i in range(2)]
        for th in threads: th.start()
        epoch=now()+60_000_000
        try:
            for x in plan:
                due=x["ms"]*1_000_000; sleep_to(epoch+due)
                offered=now()-epoch
                try:routes[x["scope_key"]].put_nowait((x,epoch));accepted=True
                except queue.Full:accepted=False
                enq_rows.append({"id":x["id"],"due_ns":due,"offer_ns":offered,"enqueue_ok":accepted})
            for lane in set(lanes):lane.join()
        finally:
            for lane in lanes: lane.put(STOP)
            for t in threads:t.join(4)
            for c in clients:c.close()
        with sqlite3.connect(db.as_uri()+"?mode=ro",uri=True) as c:
            clock=c.execute("SELECT seq,kind FROM clock ORDER BY seq").fetchall()
        if any(t.is_alive() for t in threads): raise RuntimeError("stuck worker")
        lookup={v["id"]:v for v in tasks}; checks={}
        checks["four_preload_commits_unchanged"]=clock==[(1,"source"),(2,"put"),(3,"source"),(4,"put")]
        checks["every_offer_has_exactly_one_disposition"]=(len(enq_rows)==len(plan) and [x["id"] for x in enq_rows]==[x["id"] for x in plan] and len(lookup)==len(tasks) and set(lookup)=={r["id"] for r in enq_rows if r["enqueue_ok"]})
        checks["every_candidate_reply_matches_independent_bytes_and_cut"]=all(r["reply"]==x["expected"] and r["error"] is None for x in plan for r in [lookup.get(x["id"])] if r is not None)
        raw=[dict(a,**{k:v for k,v in lookup.get(a["id"],{}).items() if k!="id"}) for a in enq_rows]
        checks["timeline_ordering"]=all(a["due_ns"]<=a["offer_ns"] and (not a["enqueue_ok"] or a["offer_ns"]<=a["dequeued_ns"]<=a["invoked_ns"]<=a["ended_ns"]) for a in raw)
        def stats(lane):
            pairs=[(x,r) for x,r in zip(plan,raw) if x["scope_key"]==lane];arr=[r for x,r in pairs if r["enqueue_ok"]];pre=[(x,r) for x,r in pairs if x["ms"]<STALLED_UNTIL_MS]
            return {"offered":len(pairs),"unsuccessful_enqueues":len(pairs)-len(arr),"response_count":len(arr),"candidate_ok":sum(r["reply"] is not None and r["reply"]["ok"] for r in arr),"candidate_rejected":sum(r["reply"] is not None and not r["reply"]["ok"] for r in arr),"transport_faults":sum(r["error"] is not None for r in arr),"pre_release_offers":len(pre),"pre_release_shed":sum(not r["enqueue_ok"] for x,r in pre),"replies_before_release":sum(r["enqueue_ok"] and r["ended_ns"]<STALLED_UNTIL_MS*1e6 for x,r in pre),"worst_scheduled_to_reply_ms":round(max((r["ended_ns"]-r["due_ns"] for r in arr),default=0)/1e6,3),"worst_offer_lateness_ms":round(max(r["offer_ns"]-r["due_ns"] for _,r in pairs)/1e6,3),"responses_by_window_end":sum(r["ended_ns"]<=WINDOW_END_MS*1e6 for r in arr)}
        return {"mode":mode,"adapter_hot_stall":stall,"checks":checks,"stats":{k:stats(k) for k in ("hot","cold")},"trace":raw}

def main():
    par=argparse.ArgumentParser()
    par.add_argument("--out",type=pathlib.Path,required=True)
    opts=par.parse_args()
    if digest(CANDIDATE.read_bytes())!=CANDIDATE_HASH: raise ValueError("candidate changed; review prior to replay")
    plan=make_plan()
    opts.out.mkdir(exist_ok=False)
    plan_raw=wire(plan)+b"\n"
    (opts.out/"predeclared-input-and-oracle.json").write_bytes(plan_raw)
    runs=[]
    # Reverse topology order on the repeat. Each matrix cell has a new temporary DB.
    for rep,modes in enumerate([("shared","isolated"),("isolated","shared")],1):
        for stall in (False,True):
            for mode in modes:
                r=run(mode,stall,plan);r["repeat"]=rep
                trace=wire(r.pop("trace"))+b"\n";name=f"trace-{rep}-{mode}-{'stall' if stall else 'clean'}.json"
                (opts.out/name).write_bytes(trace);r["trace_file"]=name;r["trace_sha256"]=digest(trace);runs.append(r)
    checks={"every_run_semantically_accounted":all(all(r["checks"].values()) for r in runs),"all_clean_offers_answered":all(sum(s["unsuccessful_enqueues"] for s in r["stats"].values())==0 for r in runs if not r["adapter_hot_stall"]),
            "both_isolated_repeats_serve_every_pre_release_cold_offer_before_release":all(r["stats"]["cold"]["replies_before_release"]==r["stats"]["cold"]["pre_release_offers"] for r in runs if r["adapter_hot_stall"] and r["mode"]=="isolated"),
            "both_shared_repeats_have_pre_release_cold_loss_or_delay":all(r["stats"]["cold"]["replies_before_release"]<r["stats"]["cold"]["pre_release_offers"] for r in runs if r["adapter_hot_stall"] and r["mode"]=="shared"),
            "cold_loss_not_hidden":all(r["stats"]["cold"]["pre_release_shed"]>0 for r in runs if r["adapter_hot_stall"] and r["mode"]=="shared"),
            "shared_or_unknown_domains_not_eligible":not can_separate({"hot-source","group-cap"},{"cold-source","group-cap"}) and not can_separate(set(),{"cold-source"})}
    rep={"date_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),"runtime":platform.python_version(),"sqlite":sqlite3.sqlite_version,"probe_sha256":digest(pathlib.Path(__file__).read_bytes()),"candidate_sha256":CANDIDATE_HASH,"plan_sha256":digest(plan_raw),"timed_offers_per_run":len(plan),"checks":checks,"runs":runs}
    (opts.out/"report.json").write_text(json.dumps(rep,indent=2,sort_keys=True)+"\n")
    print(json.dumps(checks,sort_keys=True));return 0 if all(checks.values()) else 1
if __name__=="__main__": raise SystemExit(main())
