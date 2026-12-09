"""Independent specimen trace reconciliation and deterministic capacity reference."""
import argparse, collections, hashlib, json, pathlib
def h(b):return hashlib.sha256(b).hexdigest()
def virtual(plan,mode):
    # An exact discrete schedule. Service is a declared 1ms, NOT a fitted performance model.
    queues=[[],[]] if mode=="isolated" else [[]]
    running=[None,None];rows={}; nxt=0
    def lane(x):return (x["scope_key"]=="cold") if mode=="isolated" else 0
    def spread(t):
        for w in range(2):
            if running[w] is None:
                q=queues[w if mode=="isolated" else 0]
                if q:
                    x=q.pop(0);ready=max(t,320) if x["scope_key"]=="hot" else t
                    running[w]=(ready+1,x)
    while nxt<len(plan) or any(v is not None for v in running) or any(queues):
        choices=[v[0] for v in running if v is not None]+([plan[nxt]["ms"]] if nxt<len(plan) else [])
        t=min(choices)
        for w,v in enumerate(running):
            if v and v[0]==t:
                rows[v[1]["id"]]=t;running[w]=None
        spread(t)
        while nxt<len(plan) and plan[nxt]["ms"]==t:
            x=plan[nxt];nxt+=1
            a=queues[lane(x)]
            if len(a)==(2 if mode=="isolated" else 4):rows[x["id"]]=None
            else:a.append(x);spread(t)
    return rows
def audit(paths):
    faults=[];out=[]
    def ck(val,key):
        if not val:faults.append(key)
    hashes=set()
    for path in paths:
        pfile=path/"predeclared-input-and-oracle.json";plan=json.loads(pfile.read_text());rep=json.loads((path/"report.json").read_text())
        pids=[x["id"] for x in plan];hashes.add(h(pfile.read_bytes()))
        ck(h(pfile.read_bytes())==rep["plan_sha256"] and len(pids)==len(set(pids))==23,"planned ids")
        for run in rep["runs"]:
            f=path/run["trace_file"];trace=json.loads(f.read_text());tag=str(f)
            ck(h(f.read_bytes())==run["trace_sha256"],"sha "+tag)
            ck([x["id"] for x in trace]==pids,"trace ids "+tag)
            for peak in ("hot","cold"):
                r=run["stats"][peak];pairs=[(e,z) for e,z in zip(plan,trace) if e["scope_key"]==peak]
                ck(r["offered"]==len(pairs)==r["response_count"]+r["unsuccessful_enqueues"],"offer balance "+tag)
                ck(sum(not z["enqueue_ok"] for _,z in pairs)==r["unsuccessful_enqueues"],"shed "+tag)
                ck(sum(z.get("ended_ns",10**15)<320000000 for x,z in pairs if x["ms"]<320)==r["replies_before_release"],"period "+tag)
                for x,z in pairs:
                    ck(z["due_ns"]==x["ms"]*1000000 and z["offer_ns"]>=z["due_ns"],"offer time "+tag)
                    if z["enqueue_ok"]:
                        ck(z["reply"]==x["expected"] and z["error"] is None and z["offer_ns"]<=z["dequeued_ns"]<=z["invoked_ns"]<=z["ended_ns"],"result or time "+tag)
                        if run["adapter_hot_stall"] and peak=="hot":ck(z["invoked_ns"]>=320000000,"hot stall "+tag)
                    else:ck("reply" not in z and "invoked_ns" not in z,"fabricated result "+tag)
            if run["adapter_hot_stall"]:
                c=run["stats"]["cold"]
                out.append([path.name,run["repeat"],run["mode"],c["replies_before_release"],c["pre_release_shed"],run["stats"]["hot"]["unsuccessful_enqueues"]])
    ck(len(hashes)==1,"changed input")
    pred={}
    for mode in ("shared","isolated"):
        sim=virtual(plan,mode)
        ids=[x["id"] for x in plan if x["scope_key"]=="cold" and x["ms"]<320]
        pred[mode]={"cold_before_release":sum(sim[i] is not None and sim[i]<320 for i in ids),"cold_shed_before_release":sum(sim[i] is None for i in ids),"late_or_shed":sum(sim[i] is None or sim[i]>=320 for i in ids),"total_shed":sum(y is None for y in sim.values())}
    return {"artifact_errors":faults,"unchanged_plan":len(hashes)==1,"check":"reconciled payloads/counts/times; not an assurance all experiments met hypothesis","observed_columns":["matrix","repeat","queue","cold_replies_before_release_of_6","cold_shed_before_release","all_hot_shed"],"actual":out,"discrete_reference_1ms_service_on_time_offers":pred}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("paths",nargs="+",type=pathlib.Path);a=p.parse_args()
    j=audit(a.paths);print(json.dumps(j,indent=2));raise SystemExit(bool(j["artifact_errors"]))
