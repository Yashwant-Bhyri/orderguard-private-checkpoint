"""Preregistered real Memory/MCP equal-realized-publication comparison."""
import argparse
import asyncio
from collections import Counter
import hashlib
import importlib.metadata
import json
import os
from pathlib import Path
import runpy
import sqlite3
import subprocess
import sys
import tempfile
import time

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
DESIGN="0733ef14f9d85f08eb0d406fd90354ababaf8f4e"
BASE="4c2424c9aa6cff437de129aeb440f2b92f64a8e5"
PINS={
    HERE/"DESIGN.md":"e65587c44164cd885fd10fcf29fef22ac5ff58616c18e8b8b96b33a86f966db1",
    HERE.parent/"w1_memory_publish_policy/probe.py":"e0e696aac12c5c8303325a86f9868f69611498571c2b73749c82bf0a12d3df13",
    HERE.parent/"w1_mixed_real_memory/probe.py":"87f203779ffd2cdd09caeb3e67cd102f5053ff72b129298add4b5d8675b28743",
    HERE.parent/"w1_scoped_mcp_reuse/probe.py":"cf059b411d603c1ebdcc14311229ed00b6b388aac159c6a93ece11b319d3477d",
    HERE.parent/"w1_dense_history_mcp/probe.py":"a7f42639a3feb8dadf1ec3203c6282906f893664e72b0ea63af699d42abaea15",
}
NS=1_000_000_000
MS=1_000_000
DEBOUNCE=75*MS
WINDOW=175*MS
FALLBACK_LEAD=8*MS
MODES=("fixed","aware")
PAIRS=((18019,MODES),(54083,MODES[::-1]),(18019,MODES[::-1]),(54083,MODES))
PHASES=("pre_hold","hold","recovery","remaining_steady","burst")
PHASE_RANGES=((0,10),(10,18),(18,20),(20,30),(30,40))
COUNTS={"A":(10,0,2,10,10),"B":(10,8,2,10,10)}


def clk():
    return time.perf_counter_ns()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def wire(value):
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":")).encode()


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT,text=True).strip()


def need(check, note):
    if not check:
        raise ValueError(note)


def store(path, value):
    tmp=path.with_name(path.name+".next")
    tmp.write_bytes(wire(value)+b"\n")
    tmp.replace(path)


def phase(t):
    return next(k for k,(lo,hi) in zip(PHASES,PHASE_RANGES) if lo*NS<=t<hi*NS)


def slots(scope):
    offset=(513 if scope=="A" else 302)*MS
    return [(i,offset+i*NS,phase(offset+i*NS)) for i in range(40)
            if scope=="B" or not 10*NS<=offset+i*NS<18*NS]


def make_rig(mixed, previous, mode, population):
    parent=previous["make_rig"](mixed,mode,population)

    class Rig(parent):
        def __init__(self,*a):
            super().__init__(*a)
            self.timed_slots=[]
            self.active_open=None
            self.active_cutoff=None
            self.first_notice=None
            self.latest_notice=None
            self.notices_outside_slot=0
            self.drain_receipt=None

        def arrived(self, at):
            self.notices+=1
            if self.active_open is None or not self.active_open<=at<=self.active_cutoff:
                self.notices_outside_slot+=1
            else:
                if self.first_notice is None:
                    self.first_notice=at
                else:
                    self.coalesced+=1
                    self.first_notice=min(at,self.first_notice)
                self.latest_notice=at if self.latest_notice is None else max(at,self.latest_notice)
            self.event.set()

        def publish(self):
            """Final trusted catch-up only, called by the unchanged drain path."""
            need(self.run_end is not None and clk()>=self.run_end,"out-of-phase control publication")
            row={"before":clk(),"head_before":self.pubs[-1]["manifest"]["through"]}
            self.drain_receipt=row
            try:
                success=self.capture(row)
                row["outcome"]="verified_switched" if success else "unchanged"
                return success
            except Exception as e:
                row.update(outcome="build_failure",error=f"{type(e).__name__}: {e}")
                raise

        def capture(self,row):
            began=clk()
            row["stock_build_invoked"]=began
            previous_len=len(self.pubs)
            result=mixed["Rig"].publish(self)
            row["stock_build_returned"]=clk()
            if result:
                need(len(self.pubs)==previous_len+1,"no authentic single replacement")
                p=self.pubs[-1]
                m=p["manifest"]
                row.update(through=m["through"],head=m["source_head"],export_sha256=m["export_sha256"],
                           catalog_sha256=m["catalog_sha256"],verified_rows=m["through"],
                           source_sample_ns=p["source_sample_ns"],verify_ns=p["writer_verify_ns"],
                           build_stage_ns=p["build_stage_ns"],switch_fsync_ns=p["switch_fsync_ns"],
                           switch_begin=p["switch_begin"],switched_at=p["switch_end"],
                           staged_bytes=(self.f.root/m["export"]).stat().st_size,
                           manifest_bytes=len(wire(m)),atomic_replacements=1,fixture_fsync_calls=3)
            return result

        def actual_slot(self,row,start,cutoff):
            try:
                n=self.read_head("slot_eligibility")
                now=clk()
                row.update(eligible_at=now,observed_head=n,head_before=self.pubs[-1]["manifest"]["through"])
                if now>cutoff or now>=self.run_end:
                    row["outcome"]="late_unmatched"
                elif n==row["head_before"]:
                    row["outcome"]="no_dirty_head"
                elif (len(self.timed_attempts)>=2 and now-self.timed_attempts[-2]["admitted_at"]<NS):
                    row["outcome"]="rolling_budget_unmatched"
                else:
                    need(self.in_flight==0,"overlapping builds on a single scope")
                    need(now>=start,"admission before reserved slot opened")
                    row["admitted_at"]=now
                    self.timed_attempts.append(row)
                    self.in_flight=1
                    self.max_in_flight=max(self.max_in_flight,self.in_flight)
                    built=self.capture(row)
                    if row["stock_build_invoked"]>cutoff:
                        row["outcome"]="started_after_cutoff"
                    else:
                        row["outcome"]="verified_switched" if built else "unchanged_after_eligibility"
            except Exception as e:
                row.update(outcome="build_failure",error=f"{type(e).__name__}: {e}")
            finally:
                self.in_flight=0

        async def publisher(self,start,end,hold):
            self.run_start,self.run_end,self.force_hold=start,end,hold
            need(end-start==40*NS and (not hold or hold==[start+10*NS,start+18*NS]),
                 "fixed full-duration horizon/hold changed")
            scope="A" if hold else "B"
            for i,offset,partition in slots(scope):
                due=start+offset
                cutoff=due+WINDOW
                self.active_open,self.active_cutoff=due,cutoff
                self.first_notice=self.latest_notice=None
                while clk()<due:
                    await asyncio.sleep(max(0,(due-clk())/NS))
                row={"id":f"{scope}/{i:02}","phase":partition,"due_at":due,"cutoff_at":cutoff,
                     "actual_open_at":clk()}
                if mode=="aware":
                    fallback=cutoff-FALLBACK_LEAD
                    while True:
                        now=clk()
                        chosen=min(fallback,self.first_notice+DEBOUNCE) if self.first_notice is not None else fallback
                        if now>=chosen:
                            break
                        self.event.clear()
                        try:
                            await asyncio.wait_for(self.event.wait(),timeout=max(0,(chosen-clk())/NS))
                        except TimeoutError:
                            pass
                    row.update(target_at=max(due,chosen),first_notice_at=self.first_notice,
                               latest_notice_at=self.latest_notice,
                               trigger="notice" if self.first_notice is not None and self.first_notice+DEBOUNCE<=fallback else "deadline")
                else:
                    row.update(target_at=due,first_notice_at=None,latest_notice_at=None,trigger="fixed_grid")
                self.timed_slots.append(row)
                self.publisher_ticks+=1
                self.active_open=self.active_cutoff=None
                if clk()>cutoff:
                    row["outcome"]="late_unmatched"
                else:
                    await asyncio.to_thread(self.actual_slot,row,due,cutoff)
                self.publisher_noops+=row["outcome"]=="no_dirty_head"

        def policy_receipt(self):
            need(self.run_start is not None,"no publisher start witnessed")
            scope="A" if self.book=="north" else "B"
            relative=("due_at","cutoff_at","actual_open_at","target_at","first_notice_at","latest_notice_at",
                      "eligible_at","admitted_at","stock_build_invoked","stock_build_returned",
                      "switch_begin","switched_at","before")
            audit=[]
            for row in self.timed_slots+([self.drain_receipt] if self.drain_receipt else []):
                r={k:(v-self.run_start if k in relative and v is not None else v) for k,v in row.items()}
                if "through" in r:
                    r["verified_bytes"]=self.prefix_cost.get(r["through"])
                    r["cost_known"]=r["verified_bytes"] is not None
                elif "admitted_at" in r or r.get("outcome")=="build_failure":
                    # A failed stock verification/build makes realized work ineligible. Do not
                    # hide an attempted rescan by reporting an unverified guessed byte count.
                    r["verified_bytes"]=None
                    r["cost_known"]=False
                else:
                    r["cost_known"]=True
                audit.append(r)
            drain=audit[-1] if self.drain_receipt else None
            selected=audit[:-1] if drain else audit
            intended=[f"{scope}/{i:02}" for i,_,_ in slots(scope)]
            attempts=[r for r in selected if "admitted_at" in r]
            admissions=[r["admitted_at"] for r in attempts]
            stats={}
            fields=("verified_rows","verified_bytes","staged_bytes","manifest_bytes","atomic_replacements","fixture_fsync_calls")
            for key in PHASES:
                rows=[r for r in selected if r["phase"]==key]
                total={f:sum(r.get(f,0) or 0 for r in rows) for f in fields}
                unknown=sum(not r["cost_known"] for r in rows)
                stats[key]={"slot_ids":[r["id"] for r in rows],"admitted":sum("admitted_at" in r for r in rows),
                            "verified_switched":sum(r["outcome"]=="verified_switched" for r in rows),
                            "unknown_failure_costs":unknown,"work":total}
            finals_ok=drain is not None and drain["outcome"] in ("verified_switched","unchanged") and drain["cost_known"]
            shape_ok=[r["id"] for r in selected]==intended and tuple(len(stats[p]["slot_ids"]) for p in PHASES)==COUNTS[scope]
            caps_ok=self.max_in_flight<=1 and all(a+NS<=b for a,b in zip(admissions,admissions[2:]))
            stock_timing_ok=all(r["due_at"]<=r["admitted_at"]<=r.get("stock_build_invoked",r["admitted_at"])<=r["cutoff_at"]
                                for r in attempts)
            notice_totals_ok=mode=="fixed" or self.notices==sum("commit" in r for r in self.receipts.values())
            return {"scope":scope,"intended_slots":intended,"timed_slots":selected,"phase":stats,"final":drain,
                    "slot_shape_ok":shape_ok,"all_slots_verified_switched":shape_ok and
                            all(r["outcome"]=="verified_switched" and r["cost_known"] for r in selected),
                    "rolling_and_in_flight_ok":caps_ok,"stock_timing_ok":stock_timing_ok,"final_valid":finals_ok,
                    "timed_attempts":len(attempts),"failure_attempts":[r["id"] for r in attempts
                        if r["outcome"]!="verified_switched"],"work":{f:sum(q["work"][f] for q in stats.values()) for f in fields},
                    "outcomes":dict(Counter(r["outcome"] for r in selected)),"notices":self.notices,
                    "notices_outside_slot":self.notices_outside_slot,"coalesced_notices":self.coalesced,
                    "all_expected_notices_accounted":notice_totals_ok,"head_poll_count":len(self.head_polls)}

    return Rig


def compact_scope(scope, full, policy, old, hold):
    info=old["scope_summary"](scope,full,policy,hold,40*NS)
    data=full["timeline"]
    rows=[dict(zip(data["columns"],r)) for r in data["offer_receipts"]]
    during=[r for r in rows if r["kind"]=="read" and hold[0]<=r["due"]<hold[1]]
    for row in during:
        need(row["status"] is None or row.get("canonical_sha256") is None or row.get("matched_by"),
             "partially reconciled reading")
    info["each_hold_read"]=[{k:r[k] for k in ("id","due","rpc_begin","rpc_return","status","proof_revision",
                                              "canonical_sha256","matched_by")} for r in during]
    info["completed_offer_count"]=sum(r["completed"] is not None for r in rows)
    info["committed_offer_count"]=sum(r["commit"] is not None for r in rows)
    info["post_hold_corrected_ids"]=[r["id"] for r in rows if r["proof_revision"]=="r2" and r["rpc_begin"]>=hold[1]]
    corr=next((r for r in rows if r["id"]=="occ/r2"),None)
    if corr:
        info["correction"]={key:corr[key] for key in ("commit","add_begin","add_end","readback_end")}
    info["actual_switches_during_hold"]=sum(hold[0]<=r["switch_end"]<hold[1] for r in data["publication_receipts"])
    info["all_scheduled_due"]={"count":len(rows),"unique":len({r["id"] for r in rows})}
    # Incomplete gates still retain actual receipts and independent snapshots in the separate raw trace.
    return info


async def perform(root,seed,mode,loaded):
    mixed,policy,fixture=loaded
    population={}
    runner=mixed["run_seed"]
    runner.__globals__["Rig"]=make_rig(mixed,policy,mode,population)
    full=await runner(root,seed,False,fixture)
    keep=("seed","plan_sha256","offer_count","failures","hold_offsets_s","B_during_A_confirmed_hold",
          "actual_child_processes","drain_catchup_and_validation_s")
    result={key:full[key] for key in keep if key in full}
    result["mode"]=mode
    result["scopes"]={}
    for key,scope in full.get("scopes",{}).items():
        try:
            receipt=population[key].policy_receipt()
            scope["full_slot_ledger"]=receipt
            hold=[int(i*NS) for i in full["hold_offsets_s"]]
            report=compact_scope(key,scope,receipt,policy,hold)
            result["scopes"][key]=report
            failures=[k for k in ("slot_shape_ok","all_slots_verified_switched","rolling_and_in_flight_ok",
                        "stock_timing_ok","final_valid","all_expected_notices_accounted") if not receipt[k]]
            if failures:
                result["failures"].append(f"{key} protocol: {', '.join(failures)}")
            if not report.get("validated") or report["validated"]["rejected"]:
                result["failures"].append(f"{key}: independent acceptance or complete admission missing")
            if key=="A":
                typed={"PUBLICATION_LAG","FRONTIER_CHANGED_DURING_READ","PUBLICATION_AHEAD"}
                if not report["each_hold_read"] or not all(r["status"] in typed and not r["proof_revision"] and
                        r["matched_by"]=="compatible_typed_no_proof" for r in report["each_hold_read"]):
                    result["failures"].append("A: not every scheduled hold read was a matched typed no-proof")
        except Exception as e:
            result["failures"].append(f"{key} policy ledger: {type(e).__name__}: {e}")
    return result,full


def byte_delta(x,y):
    return {"fixed":x,"aware":y,"symmetric_fraction":2*abs(x-y)/(x+y) if x+y else 0.0,
            "pass":40*abs(x-y)<=x+y}


def equal_work(fixed,aware):
    by_scope={}
    reasons=[]
    for scope in ("A","B"):
        if scope not in fixed.get("scopes",{}) or scope not in aware.get("scopes",{}):
            reasons.append(f"{scope}: absent paired slot receipts")
            continue
        a,b=[arm["scopes"][scope]["real_policy"] for arm in (fixed,aware)]
        rows={}
        for name in PHASES:
            x,y=a["phase"][name],b["phase"][name]
            expected=COUNTS[scope][PHASES.index(name)]
            paired_members=x["slot_ids"]==y["slot_ids"] and expected==len(x["slot_ids"])
            work=byte_delta(x["work"]["verified_bytes"],y["work"]["verified_bytes"])
            exact_slots=(paired_members and x["admitted"]==y["admitted"]==expected and
                         x["verified_switched"]==y["verified_switched"]==expected and
                         not (x["unknown_failure_costs"] or y["unknown_failure_costs"]))
            passed=exact_slots and work["pass"]
            if not passed:
                reasons.append(f"{scope}/{name}: "+("slot count/membership or unknown failure work" if not exact_slots
                                                      else "verified logical bytes differ >5% symmetrically"))
            rows[name]={"fixed":x,"aware":y,"membership_pass":paired_members,"matched_actual_slots_pass":exact_slots,
                        "logical_verified_bytes":work,"pass":passed}
        finals_match=False
        finals=None
        if a["final_valid"] and b["final_valid"]:
            fa,fb=a["final"],b["final"]
            finals_match=fa["outcome"]==fb["outcome"] and fa.get("through")==fb.get("through") and fa.get("head")==fb.get("head")
            different=byte_delta(fa.get("verified_bytes",0),fb.get("verified_bytes",0))
            finals_match=finals_match and different["pass"]
            finals={"fixed":fa,"aware":fb,"logical_verified_bytes":different,"pass":finals_match}
        if not finals_match:
            reasons.append(f"{scope}: divergent final drain build/work")
        by_scope[scope]={"phases":rows,"final_control_match":finals}
    return {"by_scope":by_scope,"vetoes":reasons,"pass":not reasons}


def comparable(fixed,aware,old):
    work=equal_work(fixed,aware)
    premises=[]
    if fixed.get("failures") or aware.get("failures"):
        premises.append("arm did not pass proof, schedule, or accounting gates")
    if fixed.get("plan_sha256") is None or fixed.get("plan_sha256")!=aware.get("plan_sha256"):
        premises.append("paired offered input hash differs or absent")
    for key in ("A","B"):
        a,b=[arm.get("scopes",{}).get(key,{}) for arm in (fixed,aware)]
        for field in ("scheduled_ids_due_sha256","independently_committed_ids_and_head_sha256"):
            if a.get(field) is None or a.get(field)!=b.get(field):
                premises.append(f"{key}: {field} absent or differs")
    if fixed.get("hold_offsets_s")!=aware.get("hold_offsets_s"):
        premises.append("paired hold differs")
    archived=[]
    for arm in (fixed,aware):
        controls=arm.get("scopes",{}).get("A",{}).get("controls",[])
        record=next((c for c in controls if c.get("label")=="archive"),{})
        bundle=record.get("response",{}).get("later",{})
        archived.append([bundle.get(k) for k in ("snapshot_sha256","catalog_sha256","proofs")])
    if archived[0]!=archived[1] or any(x is None for x in archived[0]):
        premises.append("paired authentic archive pins/proof differ or absent")
    original=None
    if not premises:
        try:
            original=old["paired"](fixed,aware)
            if not original["complete"]:
                premises.append("original paired integrity guard blocked")
        except Exception as e:
            premises.append(f"original paired integrity: {type(e).__name__}: {e}")
    return {"complete":not premises and work["pass"],"custody_or_admission_vetoes":premises,"equal_work":work,
            "original_decision_descriptives_not_scored_until_fit_pass":original}


def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--report",type=Path,required=True)
    p.add_argument("--raw-dir",type=Path)
    p.add_argument("--fit-only",action="store_true")
    p.add_argument("--seed",choices=(18019,54083),type=int,help=argparse.SUPPRESS)
    p.add_argument("--mode",choices=MODES,help=argparse.SUPPRESS)
    p.add_argument("--raw-arm",type=Path,help=argparse.SUPPRESS)
    args=p.parse_args()
    for path,pin in PINS.items():
        need(sha(path.read_bytes())==pin,f"frozen input differs: {path.parent.name}/{path.name}")
    products=("python/orderguard_memory","python/orderguard_mcp")
    need(subprocess.run(["git","diff","--quiet",BASE,"--",*products],cwd=ROOT).returncode==0
         and not git("ls-files","--others","--exclude-standard","--",*products),"stock product changed")
    previous=runpy.run_path(str(HERE.parent/"w1_memory_publish_policy/probe.py"))
    if args.seed is not None:
        started=clk()
        need(args.mode is not None,"mode required")
        try:
            with tempfile.TemporaryDirectory(prefix="og-equal-research-") as scratch:
                root=Path(scratch)
                mixed=runpy.run_path(str(HERE.parent/"w1_mixed_real_memory/probe.py"))
                fixture=runpy.run_path(str(HERE.parent/"w1_scoped_mcp_reuse/probe.py"))
                fence=runpy.run_path(str(HERE.parent/"w1_dense_history_mcp/probe.py"))
                fence["restrict_env"](root)
                isolation=fence["offline"]()
                r,raw=asyncio.run(asyncio.wait_for(perform(root,args.seed,args.mode,(mixed,previous,fixture)),timeout=78))
                r["offline"]=isolation
                if args.raw_arm:
                    raw["mode"]=args.mode
                    raw["offline"]=isolation
                    store(args.raw_arm,raw)
                    r["disposable_raw_sha256"]=sha(args.raw_arm.read_bytes())
        except Exception as e:
            r={"seed":args.seed,"mode":args.mode,"failures":[f"arm rig: {type(e).__name__}: {e}"]}
        r["wall_in_arm_ns"]=clk()-started
        store(args.report,r)
        return int(bool(r["failures"]))
    started=clk()
    result={"schema":"orderguard.path1.memory-publisher-equal-realized-work/v1","design_commit":DESIGN,
            "product_fixture_base":BASE,"source_pins":{str(s.relative_to(ROOT)):pin for s,pin in PINS.items()},
            "product_trees":{t:git("rev-parse",f"{BASE}:{t}") for t in products},
            "environment":{"python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,"mcp":importlib.metadata.version("mcp"),
                           "pydantic":importlib.metadata.version("pydantic"),"host_cpus":os.cpu_count()},
            "fit":None,"measured_pairs":[],"decision":{"verdict":"IN_PROGRESS"},"product_default_changed":False,
            "live_or_provider":False}
    if args.raw_dir:
        args.raw_dir.mkdir(parents=True,exist_ok=True)
    dispatch=[(18019,MODES)]+([] if args.fit_only else list(PAIRS))
    with tempfile.TemporaryDirectory(prefix="og-equal-reports-") as scratch:
        for i,(seed,order) in enumerate(dispatch):
            arms={}
            for mode in order:
                tag=f"{i:02}-{seed}-{mode}.json"
                target=Path(scratch)/tag
                argv=[sys.executable,"-B",__file__,"--report",str(target),"--mode",mode,"--seed",str(seed)]
                if args.raw_dir:
                    argv+=["--raw-arm",str((args.raw_dir/tag).resolve())]
                arm_started=clk()
                remaining=890-(arm_started-started)/NS
                if remaining<=0:
                    report={"seed":seed,"mode":mode,"failures":["whole command watchdog expired"]}
                else:
                    try:
                        proc=subprocess.run(argv,cwd=ROOT,timeout=min(88,remaining),check=False)
                        report=json.loads(target.read_bytes()) if target.exists() else {"seed":seed,"mode":mode,
                                    "failures":[f"no arm receipt: {proc.returncode}"]}
                        report["exit_code"]=proc.returncode
                    except subprocess.TimeoutExpired:
                        report={"seed":seed,"mode":mode,"failures":["arm/global watchdog expired"]}
                report["wall_with_arm_process_ns"]=clk()-arm_started
                arms[mode]=report
                print(f"pair={i} seed={seed} arm={mode} failures={report['failures']} wall_s={report['wall_with_arm_process_ns']/NS:.2f}",flush=True)
            comparison=comparable(arms["fixed"],arms["aware"],previous)
            pair={"seed":seed,"mode_order":order,"arms":arms,"comparison":comparison}
            if i==0:
                result["fit"]=pair
            else:
                result["measured_pairs"].append(pair)
            if not comparison["complete"]:
                result["decision"]={"verdict":"NO_MATCH_KEEP_FIXED","stage":"unscored_fit" if i==0 else "measured",
                                    "valid_prior_measured_pairs":sum(x["comparison"]["complete"] for x in result["measured_pairs"]),
                                    "equal_work_vetoes":comparison["equal_work"]["vetoes"],
                                    "custody_or_admission_vetoes":comparison["custody_or_admission_vetoes"]}
            elif len(result["measured_pairs"])==4:
                exact=[{"comparison":x["comparison"]["original_decision_descriptives_not_scored_until_fit_pass"]}
                       for x in result["measured_pairs"]]
                result["decision"]=previous["decide"](exact)
            elif args.fit_only:
                result["decision"]={"verdict":"FIT_PASS_UNSCORED"}
            result["wall_elapsed_ns"]=clk()-started
            store(args.report,result)
            if not comparison["complete"]:
                return 1
    return 0


if __name__=="__main__":
    raise SystemExit(main())
