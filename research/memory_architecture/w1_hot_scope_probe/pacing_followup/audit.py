"""Consumes only serialized artifacts; no producer/candidate imports. Exits 1 if any mismatch."""
import argparse, base64, collections, hashlib, json, pathlib
def analyze(root):
    m=json.loads((root/"preregistered.json").read_bytes()); plan=m["plan"]; bad=[]
    scope_cats=("scheduler_miss","queue_shed","transport_error","candidate_reject","candidate_success")
    index={x["id"]:x for x in plan}
    def ck(v,e):
        if not v:bad.append(e)
    ck(len(index)==len(plan)==m["offers_per_trial"]==23,"inconsistent preregistration")
    findings=[]
    for rep in (1,2):
        for mode in m["modes"]:
            path=root/f"{rep}-{mode}.json";trace=json.loads(path.read_bytes());suffix=f"{rep}-{mode}"
            prev=None;prevdue=None;stats={}
            ck([z["id"] for z in trace]==list(index),"plan ids "+suffix)
            for x,z in zip(plan,trace):
                key=z["id"]+" "+suffix;cat=z["outcome"];due=x["ms"]*1_000_000;actual=z.get("offer_ns")
                ck(cat in scope_cats and z["due_ns"]==due,"disposition/due "+key)
                if mode!="unmodified_baseline":
                    target=x["original_observed_offer_ns"]
                    if mode!="catchup" and prev is not None:target=max(target,prev+due-prevdue)
                    ck(z["target_ns"]==target,"spacing control "+key)
                    if cat=="scheduler_miss":
                        ck(mode=="paced_window" and (target>m["nominal_window_ns"] or z["decision_ns"]>m["nominal_window_ns"]) and actual is None,"bad deadline classification "+key)
                    else:
                        ck(isinstance(actual,int) and actual>=target and actual==z["decision_ns"],"missing or incorrect release time "+key)
                        if mode=="paced_window":ck(isinstance(actual,int) and actual<=m["nominal_window_ns"],"missing or post-cut admission "+key)
                if actual is not None:
                    ck(actual>=due,"early "+key)
                    if prev is not None and mode in ("paced_window","paced_drain"):
                        ck(actual-prev>=due-prevdue,"compressed pacing "+key)
                    prev,prevdue=actual,due
                if cat in ("scheduler_miss","queue_shed"):
                    ck(not any(k in z for k in ("invoked_ns","dequeued_ns","reply","ended_ns")),"phantom reply "+key)
                else:
                    ck(actual is not None and actual<=z["dequeued_ns"]<=z["invoked_ns"]<=z["ended_ns"],"bad response timing "+key)
                    if x["scope_key"]=="hot":ck(z["invoked_ns"]>=m["hot_adapter_release_ns"],"stall not applied "+key)
                    ck(z.get("error") is None and z.get("reply")==x["expected"],"unexpected reply "+key)
                    ck(cat==("candidate_success" if x["expected"]["ok"] else "candidate_reject"),"wrong response category "+key)
                    if x["kind"]=="raw" and cat=="candidate_success":
                        body=base64.b64decode(z["reply"]["result"]["body_b64"],validate=True)
                        ck(hashlib.sha256(body).hexdigest()==z["reply"]["result"]["source_digest"],"source hash "+key)
            for k,rows in [("all",trace),("cold",[z for z in trace if index[z["id"]]["scope_key"]=="cold"]),("hot",[z for z in trace if index[z["id"]]["scope_key"]=="hot"])]:
                counts={c:sum(z["outcome"]==c for z in rows) for c in scope_cats}
                ck(sum(counts.values())==len(rows),"denominator "+suffix+k)
                submitted=[z for z in rows if "offer_ns" in z];replied=[z for z in rows if "ended_ns" in z]
                stats[k]={"planned":len(rows),"actually_offered":len(submitted),**counts,"offered_after_480ms":sum(z["offer_ns"]>m["nominal_window_ns"] for z in submitted),"late_offers_over_15ms_diagnostic":sum(z["offer_ns"]-z["due_ns"]>m["late_offer_diagnostic_ns"] for z in submitted),"received_by_480ms":sum(z["ended_ns"]<=m["nominal_window_ns"] for z in replied),"received_before_320ms_of_nominally_early":sum(z["ended_ns"]<m["hot_adapter_release_ns"] and z["due_ns"]<m["hot_adapter_release_ns"] for z in replied),"intervals_compressed_by_over_1ms":sum(z["offer_ns"]-p["offer_ns"] < z["due_ns"]-p["due_ns"]-1_000_000 for p,z in zip(submitted,submitted[1:])),"last_offer_ms":round(max((z["offer_ns"] for z in submitted),default=0)/1e6,3)}
            findings.append({"repeat":rep,"mode":mode,"stats":stats,"trace_sha256":hashlib.sha256(path.read_bytes()).hexdigest()})
    return {"errors":bad,"artifact_pass":not bad,"preregistration_sha256":hashlib.sha256((root/"preregistered.json").read_bytes()).hexdigest(),"runs":findings}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("dir",type=pathlib.Path);a=p.parse_args();r=analyze(a.dir);print(json.dumps(r,indent=2,sort_keys=True));raise SystemExit(bool(r["errors"]))
