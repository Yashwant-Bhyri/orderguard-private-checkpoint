"""Matched, read-only W1 CLI pacing experiment; no writes to any existing artifact."""
import argparse, collections, hashlib, json, pathlib, queue, sqlite3, sys, tempfile, threading
HERE=pathlib.Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent))
import probe as original

H=lambda b:hashlib.sha256(b).hexdigest()
wire=original.wire
src=HERE.parent/"observed/trace-2-isolated-stall.json"
REPLAY_HASH="07d6f534aea975c441b94414b963f97873c381741d8f9d032fbe36e424d78d36"
MODES=("catchup","paced_drain","paced_window")
WINDOW=480_000_000
def manifest():
    assert H(src.read_bytes())==REPLAY_HASH and H(original.CANDIDATE.read_bytes())==original.CANDIDATE_HASH
    p=original.make_plan();record=json.loads(src.read_text()); assert [x["id"] for x in p]==[x["id"] for x in record]
    for x,r in zip(p,record):x["original_observed_offer_ns"]=r["offer_ns"]
    return {"version":1,"question":"On replay of a captured producer stall, what costs does spacing actual attempts impose? Does the original queue-loss pattern recur?","offers_per_trial":23,"nominal_window_ns":WINDOW,"hot_adapter_release_ns":320_000_000,"late_offer_diagnostic_ns":15_000_000,"replay_hash":REPLAY_HASH,"prior_probe_hash":H((HERE.parent/"probe.py").read_bytes()),"candidate_hash":original.CANDIDATE_HASH,"timed_domain":"immutable reads only; 4 preload mutations not in denominator","queue_slots_per_scope":2,"worker_count_per_scope":1,"must_hold":["identical planned offers and expected responses","each plan ID in one and only one final outcome","produced payloads match frozen truth; head unchanged","actual pacing gap >= difference in adjacent nominal due times for every offered consecutive pair","no admission in paced_window after 480 ms","record actual before-window responses and all late or skipped work"],"hypotheses_not_safety_gates":["catchup can compress intervals; paced variants cannot","cold drops may disappear at the cost of delay or deadline misses; no universal win expected"],"mutually_exclusive_outcomes":["scheduler_miss","queue_shed","transport_error","candidate_reject","candidate_success"],"repeats":2,"modes":["unmodified_baseline",*MODES],"plan":p}
def save(p,x):
    p.write_bytes(wire(x)+b"\n")

def run(m,mode):
    setup,qs=original.fixture()
    with tempfile.TemporaryDirectory() as d:
        db=pathlib.Path(d)/"proof.sqlite"
        c=original.Client(db)
        try:
            for q,expect in setup:
                if c.ask(q)!=expect:raise RuntimeError("wrong preload")
        finally:c.close()
        lanes={k:queue.Queue(2) for k in ("hot","cold")}
        clients={};results={};offered=[]
        for k in lanes:
            c=original.Client(db);clients[k]=c
            q,expect=qs[k,"raw"]
            if c.ask(q)!=expect: raise RuntimeError("wrong warmup")
        def serve(k):
            channel=lanes[k]
            while True:
                job=channel.get()
                try:
                    if job is None: return
                    x,e=job;dequeued=original.now()-e
                    if k=="hot":original.sleep_to(e+320_000_000)
                    invoked=original.now()-e
                    try: reply=clients[k].ask(x["q"]);err=None
                    except Exception as er:reply=None;err=type(er).__name__
                    ended=original.now()-e
                    results[x["id"]]={"reply":reply,"error":err,"dequeued_ns":dequeued,"invoked_ns":invoked,"ended_ns":ended}
                finally:channel.task_done()
        threads={k:threading.Thread(target=serve,args=(k,)) for k in lanes}
        for t in threads.values():t.start()
        try:
            epoch=original.now()+50_000_000;last=None;prevdue=None
            for x in m["plan"]:
                due=x["ms"]*1_000_000
                target=x["original_observed_offer_ns"]
                if mode!="catchup" and last is not None:target=max(target,last+due-prevdue)
                original.sleep_to(epoch+min(target,WINDOW) if mode=="paced_window" else epoch+target)
                seen=original.now()-epoch
                row={"id":x["id"],"due_ns":due,"target_ns":target,"decision_ns":seen}
                if mode=="paced_window" and (target>WINDOW or seen>WINDOW):
                    row["outcome"]="scheduler_miss"  # never touches queue, no imagined ACK
                else:
                    row["offer_ns"]=seen
                    try:lanes[x["scope_key"]].put_nowait((x,epoch));row["outcome"]="accepted_for_dispatch"
                    except queue.Full:row["outcome"]="queue_shed"
                    last=seen;prevdue=due           # count attempted admissions including shed
                offered.append(row)
            for a in lanes.values():a.join()
        finally:
            for a in lanes.values():a.put(None)
            for t in threads.values():t.join(5)
            for c in clients.values():c.close()
        for row in offered:
            if row["outcome"]=="accepted_for_dispatch":
                v=results[row["id"]];row.update(v)
                row["outcome"]=("transport_error" if v["error"] else "candidate_success" if v["reply"].get("ok") else "candidate_reject")
        with sqlite3.connect(db.as_uri()+"?mode=ro",uri=True) as c:
            rows=c.execute("SELECT seq,kind FROM clock ORDER BY seq").fetchall()
        if rows!=[(1,"source"),(2,"put"),(3,"source"),(4,"put")]:raise RuntimeError("timed request mutated DB")
        return offered

def control(m):
    # Unmodified worker/dispatcher/producer code, not a reconstructed baseline.
    p=original.make_plan()
    r=original.run("isolated",True,p)
    if not all(r["checks"].values()): raise RuntimeError("unmodified baseline invariant")
    arr=[]
    for z in r["trace"]:
        y=dict(z)
        y["outcome"]=("queue_shed" if not y.pop("enqueue_ok") else "transport_error" if y["error"] else "candidate_success" if y["reply"]["ok"] else "candidate_reject")
        arr.append(y)
    return arr

def main():
    par=argparse.ArgumentParser();par.add_argument("--out",required=True,type=pathlib.Path);opts=par.parse_args()
    opts.out.mkdir(exist_ok=False);m=manifest()
    save(opts.out/"preregistered.json",m)
    for rep,modes in enumerate((("unmodified_baseline",*MODES),tuple(reversed(("unmodified_baseline",*MODES)))),1):
        for mode in modes:
            rows=control(m) if mode=="unmodified_baseline" else run(m,mode)
            save(opts.out/f"{rep}-{mode}.json",rows)
    print("8 fresh trials saved. Independently audit before interpreting.")
if __name__=="__main__":main()
