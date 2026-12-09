"""Purpose-aware paper trace: a signed target definition is separate from a behavioral observation."""
from collections import Counter, deque
from datetime import datetime
from pathlib import Path
import argparse, json, sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/"python"))
from orderguard_autonomy.supervise import DriftMonitor
from orderguard_autonomy._crypto import verify_b64,sha256_hex

FILE_PIN="acc8a8cf3b655227faf54e8df952ca2dd02326c13d099da43e80f9ef611a7718"
OWNER_PUB="UzkoyfDTg9Zl/QUTmnKSb4sWUzopVA0qLCZXFX5eDC8="
def source():
    raw=(HERE/"paper.json").read_bytes()
    if sha256_hex(raw)!=FILE_PIN: raise ValueError("paper data no longer matches pin")
    return json.loads(raw)
def ts(s):
    v=datetime.strptime(s,"%Y-%m-%dT%H:%M:%SZ")
    if v.strftime("%Y-%m-%dT%H:%M:%SZ")!=s: raise ValueError("UTC format")
    return v
def admits(revision,scope,last,at):
    if not isinstance(revision,dict) or not isinstance(revision.get("body"),dict): return False
    b=revision["body"]
    if set(b)!={"kind","scope","version","previous_sha256","recorded_at","effective_from","target"} or not isinstance(b["target"],dict): return False
    return (verify_b64(OWNER_PUB,revision.get("signature"),b)
            and b["kind"]=="purpose_mix" and b["scope"]==scope
            and b["version"]==(last["version"]+1 if last else 1)
            and b["previous_sha256"]==(sha256_hex(last) if last else None)
            and max(ts(b["recorded_at"]),ts(b["effective_from"]))<=ts(at)
            and set(b["target"])=={"preservation","exhibition"} and all(isinstance(x,float) and 0<=x<=1 for x in b["target"].values())
            and abs(sum(b["target"].values())-1)<1e-9)
def moment(mon):
    return round(mon.detectors["desk"].s,5)
def run(data,revision_mode):
    rows=data["activity"]; codebook=data["work_catalogue"]; scope=data["scope"]
    first=data["original_purpose"]
    if not admits(first,scope,None,rows[0]["recorded_at"]):
        raise ValueError("no signed, visible purpose for this scope")
    alternative={"original_only":None,"casual_note":data["casual_note"],"signed_change":data["one_possible_change"]}[revision_mode]
    active=first["body"]; initial=dict(active["target"])
    fixed=DriftMonitor(initial,codebook); rel=DriftMonitor(active["target"],codebook)
    last3=deque(maxlen=3); epoch_hours=Counter(); epoch_off=0; window=deque(maxlen=3)
    trace=[]; seen=set(); last_time=None
    for row in rows:
        at=row["recorded_at"]; oid=row["id"]; code=row["work_code"]; h=row["hours"]
        if row["scope"]!=scope or oid in seen or (last_time and ts(at)<=last_time) or code not in codebook or type(h)!=int or h!=1:
            raise ValueError("unexpected scope, activity identity, sequence, catalogue or duration")
        seen.add(oid); last_time=ts(at)
        if admits(alternative,scope,active,at):
            active=alternative["body"]; rel=DriftMonitor(active["target"],codebook)
            epoch_hours.clear(); window.clear(); epoch_off=0
        step=len(trace)+1
        old_alarm=fixed.update("desk",code,True,step) # True = include this unit of observed work in the CUSUM
        alarm=rel.update("desk",code,True,step)
        last3.append(codebook[code]); window.append(rel.off_objective(code)); epoch_off+=int(rel.off_objective(code)); epoch_hours[code]+=h
        trace.append({"work_id":oid,"recorded_at":at,"work_code":code,"style_epoch":active["version"],"baseline_body_sha256":sha256_hex(active),
                      "local_exhibition_hours_last3":sum(x=="exhibition" for x in last3),"local_total_hours":len(last3),
                      "local_below_style_floor_last3_since_epoch":sum(window),"local_since_epoch_n":len(window),
                      "since_epoch_hours":sum(epoch_hours.values()),"since_epoch_below_style_floor":epoch_off,
                      "since_epoch_mix_distance":round(rel.book_distance(dict(epoch_hours)),5),
                      "original_baseline_native_cusum":moment(fixed),"original_baseline_alarm":old_alarm,
                      "active_baseline_native_cusum":moment(rel),"active_baseline_alarm":alarm})
    flagged=next((r for r in trace if r["active_baseline_alarm"]),None)
    historical_epochs=sorted({r["style_epoch"] for r in trace if r["active_baseline_alarm"] and r["style_epoch"]!=active["version"]})
    return {"admission":revision_mode,"activity_commitment":sha256_hex(rows),"scope":scope,"trace":trace,
            "earlier_purpose_epochs_with_unadjudicated_alarm":historical_epochs,
            "active_alarm_first":flagged["work_id"] if flagged else None,
            "operator_read":"Review the exhibition work against this desk’s recorded purpose; seek clarification if a change was intended." if trace[-1]["active_baseline_alarm"] else
                            "Review the earlier recorded-purpose alarm separately; the later purpose change does not erase it." if historical_epochs else
                            "No cumulative off-purpose-rate alarm against the recorded purpose. This does not certify individual activities.",
            "unauthorized_activity_finding":"not_inferred","action":"none"}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--mode",choices=["compare","original_only","signed_change","casual_note"],required=True)
    p.add_argument("--full-trace",action="store_true"); a=p.parse_args(); data=source()
    modes=["original_only","signed_change","casual_note"] if a.mode=="compare" else [a.mode]
    parts=[run(data,mode) for mode in modes]
    if not a.full_trace:
        for part in parts:
            log=part.pop("trace"); part["last"]=log[-1]
    print(json.dumps({"schema":"og.paper.purpose-drift-read/v1","source_sha256":FILE_PIN,"paper_only":True,"views":parts},ensure_ascii=False,sort_keys=True,indent=2))
if __name__=="__main__": main()
