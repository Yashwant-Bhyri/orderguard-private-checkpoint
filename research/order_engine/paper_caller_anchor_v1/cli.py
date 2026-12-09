"""Opt-in one-slot caller rehearsal. Recovery has no proposal transport and no writer."""
import argparse
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/"python"))
from orderguard_guard.broker import OrderRouter,OutcomeUnconfirmed,ReceiverPaperBroker
from orderguard_guard.paper_attempt import CaptureOnlyPaperReceiver,Enrollment,provision,read_original

SCOPE=dict(caller_id="paper-client-alpha",tenant="DEMO",book="A",mandate_id="demo-lifecycle-A",
           receiver_epoch="fixture/closed-paper-A/v1")
ACTION=dict(symbol="SYN",side="buy",quantity=40,limit_price=10.0)
KEY="paper-40"
DB_PIN="6f8a7ecd2da55d44e108cd9a0a4724cb81f900f7f6bb098c51198b96fb078f34"
MAP_PIN="b19328a22bb166f57155ee89716a87c3a2462446016c134c56d0e777428729ba"
NATIVE=ROOT/"research/memory_architecture/w1_paper_order_lifecycle/fixture"


def sha(b):return hashlib.sha256(b).hexdigest()


def lookup(record):
    cfg=record["enrollment"]
    if any(cfg.get(k)!=v for k,v in SCOPE.items()):return "receiver_epoch_or_scope_not_enrolled",None,0
    sm=NATIVE/"tape/scope.json"
    if sha(sm.read_bytes())!=MAP_PIN:return "receiver_scope_pin_changed",None,0
    req={k:cfg[k] for k in ("tenant","book","mandate_id","client_order_id")}
    req.update(v="og-paper-shadow/1",action=record["action"])
    proc=subprocess.run(["node",str(ROOT/"receiver/bridge/paper-v2-shadow.mjs"),"--snapshot",str(NATIVE/"held.sqlite"),
                         "--sha256",DB_PIN,"--read-scope",str(sm)],input=json.dumps(req),text=True,capture_output=True,timeout=15)
    if proc.returncode:return "native_read_unavailable",None,1
    d=json.loads(proc.stdout)
    if d.get("status")!="observed":return "no_matching_observed_local_record_at_this_cut",None,1
    p=d["provenance"]; state=d["current_disposition"]; event=d["original_economic_event"]
    if not (d["mode"]=="shadow_read_only" and d["request_id"]==req["client_order_id"]
            and d["new_effect"] is False and d["grants_authority"] is False and d["original_delivery"] is None
            and p["physical_sha256"]==DB_PIN and state["current_native_head"]==p["head"]
            and p["head"]["seq"]>=event["seq"] and event["order_id"]==state["order_id"]):
        return "unverified_native_response",None,1
    return "matching_paper_record_at_pinned_cut",{"native_status":state["native_status"],"current_native_head":p["head"],
            "original_economic_event":event,"order_residual_reserved_cents":state["order_residual_reserved_cents"],
            "physical_sha256":DB_PIN,"caused_by_this_capture":"not_established"},1


def restart(path,cfg):
    read=read_original(path,cfg)
    out={"schema":"og.paper-caller-restart-read/1","caller":read,"native_read_count":0,"source_read":"not_attempted",
         "local_record":None,"may_resend":False,"original_ack":None,"venue_outcome":None,"remaining_working_units":None}
    if read["status"]!="original_anchor_observed":return out
    try: out["source_read"],out["local_record"],out["native_read_count"]=lookup(read["anchor"])
    except (OSError,KeyError,ValueError,TypeError,subprocess.SubprocessError):
        out["source_read"]="native_evidence_unavailable"
        out["native_read_count"]=None  # exception may precede or follow process creation
    return out


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("op",choices=["provision","capture","capture-crash","recover"])
    p.add_argument("database",type=Path);p.add_argument("--enrollment",type=Path)
    p.add_argument("--capture-units",type=int,default=40,help="fixture actual input at the SDK boundary")
    a=p.parse_args()
    if a.op=="provision":
        if a.enrollment or a.capture_units!=40:p.error("provision an unused exact fixture slot; do not pass an enrollment")
        try: out=asdict(provision(a.database,**SCOPE,client_order_id=KEY,action=ACTION))
        except (ValueError,OSError) as e: p.exit(2,"Enrollment refused; use the originally retained configuration and inspect it.\n")
    else:
        try: cfg=Enrollment(**json.loads(a.enrollment.read_bytes())) if a.enrollment else None
        except (OSError,ValueError,TypeError): cfg=None
        if a.op=="recover":
            if a.capture_units!=40:p.error("recovery takes no request terms")
            out=restart(a.database,cfg)
        else:
            if cfg is None:p.exit(2,"No trusted enrollment. No capture or transport.\n")
            class CrashAfterClaim(CaptureOnlyPaperReceiver):
                def propose_once(self,*args,**kwargs):
                    try: return super().propose_once(*args,**kwargs)
                    finally:
                        if self.last_capture=="new_anchor_committed":
                            os._exit(73)  # kill caller before the broker can return/process a result
            ep=(CrashAfterClaim if a.op=="capture-crash" else CaptureOnlyPaperReceiver)(a.database,cfg)
            r=OrderRouter(ReceiverPaperBroker(ep)).route({**ACTION,"quantity":a.capture_units},{"decision":"allow"},KEY)
            out={"sdk_type":type(r).__name__,"sdk_outcome":asdict(r),"caller_capture":ep.last_capture,
                 "transport":"disabled","may_resend":False}
            assert isinstance(r,OutcomeUnconfirmed)
    print(json.dumps(out,sort_keys=True,indent=2))


if __name__=="__main__": main()
