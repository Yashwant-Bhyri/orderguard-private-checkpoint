"""Matched offline study of two real Memory fixture publication policies."""
import argparse
import asyncio
from collections import Counter, deque
from contextlib import closing
import hashlib
import importlib.metadata
import json
import math
from pathlib import Path
import runpy
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DESIGN = "252622e1aa2906d5f6035d264c8fe7afc9bce043"
BASE = "312cfadefd2bd299b71e797901e773c1106c0ec7"
PINS = {
    HERE / "DESIGN.md": "37fabfabce4965043b5c5179007b4e51d8b78c212fe0701932be1c78994c0335",
    HERE.parent / "w1_mixed_real_memory/probe.py": "87f203779ffd2cdd09caeb3e67cd102f5053ff72b129298add4b5d8675b28743",
    HERE.parent / "w1_scoped_mcp_reuse/probe.py": "cf059b411d603c1ebdcc14311229ed00b6b388aac159c6a93ece11b319d3477d",
    HERE.parent / "w1_dense_history_mcp/probe.py": "a7f42639a3feb8dadf1ec3203c6282906f893664e72b0ea63af699d42abaea15",
}
NS = 1_000_000_000
HALF = NS//2
DEBOUNCE = NS//10
WATCHDOG = 450 * NS//1000  # margin for ordinary dispatch jitter; frozen max is 500 ms
OK = "EVIDENCE_RESOLVED"
MODES = ("fixed","aware")
PAIRS = ((18019,MODES),(54083,MODES[::-1]),(18019,MODES[::-1]),(54083,MODES))


def clk():
    return time.perf_counter_ns()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def wire(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",",":")).encode()


def need(check, text):
    if not check:
        raise ValueError(text)


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT,text=True).strip()


def store(path, value):
    stage=path.with_name(path.name+".new")
    stage.write_bytes(wire(value)+b"\n")
    stage.replace(path)


def p95(nums):
    seq=sorted(nums)
    return seq[math.ceil(.95*len(seq))-1] if seq else None


def make_rig(mixed, mode, population):
    """Keep the pinned writer, publisher/verifier and RPC. Replace only scheduling."""
    class Rig(mixed["Rig"]):
        def __init__(self, root, book, old):
            super().__init__(root,book,old)
            self.book=book
            self.loop=asyncio.get_running_loop()
            self.event=asyncio.Event()
            self.pending=None
            self.notices=0
            self.coalesced=0
            self.timed_attempts=[]
            self.recent=deque()
            self.audit=[]
            self.head_polls=[]
            self.attempt_failure=[]
            self.prefix_cost={}
            self.run_end=None
            self.run_start=None
            self.force_hold=None
            self.hold_ticks=0
            self.in_flight=0
            self.max_in_flight=0
            population["A" if book=="north" else "B"]=self

        def arrived(self, committed_at):
            self.notices+=1
            if self.pending is None:
                self.pending=committed_at
            else:
                self.coalesced+=1
                self.pending=min(self.pending,committed_at)
            self.event.set()

        def write(self, row):
            super().write(row)
            if mode=="aware":
                # Actual Memory.add already committed, and the independent source row was read back.
                self.loop.call_soon_threadsafe(self.arrived,row["add_end"])

        def read_head(self, label):
            t=clk()
            with closing(mixed["connect"](self.f.writer_path)) as c:
                n,h=mixed["head"](c)
            self.head_polls.append([label,t,clk(),n,h])
            return n

        def attempt(self, origin, due):
            """Used by both policies. No build if a scoped authoritative head hasn't moved."""
            try:
                observed=self.read_head("eligibility")
                now=clk()
                gate="admitted"
                while self.recent and self.recent[0]<=now-NS:
                    self.recent.popleft()
                if now>=self.run_end:
                    gate="late_past_horizon"
                elif self.force_hold and self.force_hold[0]<=now<self.force_hold[1]:
                    gate="hold"
                elif observed==self.pubs[-1]["manifest"]["through"]:
                    gate="unchanged"
                elif len(self.timed_attempts)>=80 or len(self.recent)>=2:
                    gate="budget"
                elif mode=="aware" and self.timed_attempts and now-self.timed_attempts[-1]["admitted"]<HALF:
                    gate="minimum_spacing"
                row={"origin":origin,"due":due,"eligible_at":now,"head_seen":observed,"outcome":gate}
                self.audit.append(row)
                if gate=="hold":
                    self.hold_ticks+=1
                if gate!="admitted":
                    return gate
                self.recent.append(now)
                row["admitted"]=now
                self.timed_attempts.append(row)
                try:
                    self.in_flight+=1
                    self.max_in_flight=max(self.in_flight,self.max_in_flight)
                    need(self.in_flight==1,"two concurrent builds for one scope")
                    need(super().publish(),"regression after real-head eligibility")
                    pub=self.pubs[-1]
                    row.update(through=pub["manifest"]["through"],head=pub["manifest"]["source_head"],
                               export_sha256=pub["manifest"]["export_sha256"],
                               catalog_sha256=pub["manifest"]["catalog_sha256"],
                               staged_bytes=(self.f.root/pub["manifest"]["export"]).stat().st_size,
                               manifest_bytes=len(wire(pub["manifest"])),finished=clk(),
                               source_sample_ns=pub["source_sample_ns"],verify_ns=pub["writer_verify_ns"],
                               build_stage_ns=pub["build_stage_ns"],switch_fsync_ns=pub["switch_fsync_ns"])
                    row["published_at"]=pub["switch_end"]
                finally:
                    self.in_flight-=1
                return gate
            except Exception as e:
                self.attempt_failure.append(f"{origin}: {type(e).__name__}: {e}")
                return "failed"

        async def publisher(self,start,end,hold):
            self.run_start,self.run_end,self.force_hold=start,end,hold
            if mode=="fixed":
                # Exact checked-in comparator grid, plus the same true budget gate as the rival.
                i=0
                offset=.013 if hold else .302
                while (due:=start+int((offset+i*.5)*NS))<end:
                    await asyncio.sleep(max(0,(due-clk())/NS))
                    now=clk()
                    if now>=end:
                        return
                    missed=max(0,(now-due)//HALF)
                    if missed:
                        self.audit.append({"origin":"fixed","due":due,"eligible_at":now,
                                           "outcome":"late_grid_slots_skipped","skipped":missed})
                        due+=missed*HALF
                    i+=missed+1
                    self.publisher_ticks+=1
                    if hold and hold[0]<=now<hold[1]:
                        self.hold_ticks+=1
                        self.audit.append({"origin":"fixed","due":due,"eligible_at":now,"outcome":"hold"})
                    else:
                        gate=await asyncio.to_thread(self.attempt,"fixed",due)
                        self.publisher_noops+=gate=="unchanged"
                return

            watchdog=start+WATCHDOG
            while clk()<end:
                now=clk()
                if now>=watchdog:
                    late=(now-watchdog)//WATCHDOG
                    due=watchdog
                    watchdog+=(late+1)*WATCHDOG
                    if late:
                        self.audit.append({"origin":"watchdog","due":due,"eligible_at":now,
                                           "outcome":"late_grid_slots_skipped","skipped":late})
                    n=await asyncio.to_thread(self.read_head,"watchdog")
                    if n>self.pubs[-1]["manifest"]["through"] and self.pending is None:
                        # Notification is only a wake; the independent poll discovers this pending head.
                        self.pending=due-DEBOUNCE
                        self.audit.append({"origin":"watchdog","due":due,"eligible_at":clk(),
                                           "outcome":"pending_discovered","head_seen":n})
                    now=clk()
                last=self.timed_attempts[-1]["admitted"] if self.timed_attempts else 0
                if self.pending is None:
                    wake=min(watchdog,end)
                else:
                    eligible=max(self.pending+DEBOUNCE,last+HALF)
                    if hold and hold[0]<=now<hold[1]:
                        eligible=max(eligible,hold[1])
                    wake=min(watchdog,end,eligible)
                    if now>=eligible and now<end:
                        notice=self.pending
                        self.pending=None
                        self.publisher_ticks+=1
                        gate=await asyncio.to_thread(self.attempt,"commit-aware",eligible)
                        self.publisher_noops+=gate=="unchanged"
                        if gate in ("budget","minimum_spacing","hold"):
                            if self.pending is not None:
                                notice=min(self.pending,notice)
                            self.pending=notice
                            # Guard race/scheduling boundary; do not continuously attempt against it.
                            await asyncio.sleep(.002)
                        continue
                self.event.clear()
                try:
                    await asyncio.wait_for(self.event.wait(),timeout=max(0,(wake-clk())/NS))
                except TimeoutError:
                    pass

        def final_native(self):
            rows=super().final_native()
            # Canonical hash-input bytes actually walked by stock verify on each admitted prefix.
            # Not physical read I/O or database/WAL file size.
            previous=""
            total=0
            for sid,(n,h,kind,title,body) in rows.items():
                total+=len(json.dumps((previous,n,sid,self.old["STAMP"],kind,self.f.scope,title,body),
                                      ensure_ascii=False).encode())
                self.prefix_cost[n]=total
                previous=h
            return rows

        def policy_receipt(self):
            attempts=self.timed_attempts
            times=[r["admitted"] for r in attempts]
            need(self.run_start is not None,"publisher not started")
            for row in attempts:
                if "through" in row:
                    row["verified_rows"]=row["through"]
                    row["verified_bytes"]=self.prefix_cost.get(row["through"])
            need(not self.attempt_failure and len(times)<=80 and
                 all(ts0+NS<=ts2 for ts0,ts2 in zip(times,times[2:])) and
                 (mode=="fixed" or all(t+HALF<=u for t,u in zip(times,times[1:]))),
                 "trial failed real build or admission cap")
            need(all(r.get("verified_bytes") is not None for r in attempts),"missing actual verified prefix costs")
            want = self.notices if mode=="aware" else len([r for r in self.receipts.values() if "commit" in r])
            actual = len([r for r in self.receipts.values() if "commit" in r])
            need(want==actual,"lost wake/accounting receipt mismatch")
            relative_time_fields={"due","eligible_at","admitted","finished","published_at"}
            audits=[{k:(v-self.run_start if k in relative_time_fields else v) for k,v in r.items()} for r in self.audit]
            building=[r for r in audits if "admitted" in r]
            polls=[[label,lo-self.run_start,hi-self.run_start,n,h] for label,lo,hi,n,h in self.head_polls]
            intervals=[b-a for a,b in zip(times,times[1:])]
            return {"timed_attempts":len(building),"successful_timed_publications":len(building),
                    "initial_publications":1,"final_extra_publications":len(self.pubs)-1-len(building),
                    "max_in_flight":self.max_in_flight,"admitted_sliding_1s_max":(2 if any(i<NS for i in intervals) else min(1,len(times))),
                    "admitted_min_spacing_ns":min(intervals,default=None),"notices":self.notices,
                    "coalesced_notices":self.coalesced,
                    "pending_notice_at_timed_end":self.pending is not None,"poll_count":len(polls),
                    "watchdog_poll_max_interval_ns":max((b[1]-a[1] for a,b in zip(
                         [p for p in polls if p[0]=="watchdog"],[p for p in polls if p[0]=="watchdog"][1:])),default=None),
                    "work":{**{key:sum(r[key] for r in building) for key in
                                ("verified_rows","verified_bytes","staged_bytes","manifest_bytes")},
                            "atomic_replacements":len(building),"fsync_calls":3*len(building)},
                    "outcomes":dict(Counter(r["outcome"] for r in audits)),
                    "opportunities":audits,"head_polls":polls}
    return Rig


def witnessed(samples, windows):
    known=matched=0
    for obs in samples:
        w,p,w2=obs["state"]
        if w!=w2:
            continue
        for lo,hi in windows:
            width=max(0,min(hi,obs["last"][0])-max(lo,obs["first"][1]))
            known+=width
            if w==p[:2]:
                matched+=width
    return {"observed_stable_ns":known,"observed_matched_ns":matched,
            "matched_share_of_witnessed":matched/known if known else None}


def scope_summary(scope, full, policy, hold, duration):
    timeline=full["timeline"]
    rows=[dict(zip(timeline["columns"],r)) for r in timeline["offer_receipts"]]
    reads=[r for r in rows if r["kind"]=="read"]
    writes=[r for r in rows if r["kind"]=="write"]
    classes={
        "all": reads,
        "outside_hold": [r for r in reads if not hold[0]<=r["due"]<hold[1]],
        "hold": [r for r in reads if hold[0]<=r["due"]<hold[1]],
        "recovery_first_2s": [r for r in reads if hold[1]<=r["due"]<hold[1]+2*NS],
    }
    availability={}
    for label,group in classes.items():
        distribution=dict(Counter(r["status"] or "NO_RETURN" for r in group))
        successes=[r for r in group if r["status"]==OK]
        p95_num=p95([r["completed"]-r["due"] for r in group if r["completed"] is not None])
        availability[label]={"scheduled":len(group),"exact":len(successes),"status_counts":distribution,
                             "p95_due_to_parsed_response_ns":p95_num,"p95_exact_only_due_to_parsed_ns":p95(
                                 [r["completed"]-r["due"] for r in successes])}
    restored=[r for r in reads if r["proof_revision"]=="r2" and r["rpc_begin"]>=hold[1]]
    correction=next((r for r in writes if r["id"]=="occ/r2"),None)
    first=min(restored,key=lambda r:r["completed"]) if restored else None
    recovery=None if first is None else {"id":first["id"],"available_at_ns":first["completed"],
                    "from_release_ns":first["completed"]-hold[1],
                    "from_confirmed_correction_ns":first["completed"]-correction["add_end"]}
    # Every actual receipt gets a fixed per-ID canonical SHA-256, indexed in the frozen
    # per-scope due-time ordering. Full timed witness is optional separate disposable JSON.
    receipt_sha="\n".join(sha(wire(r)) for r in timeline["offer_receipts"])
    scheduled_pin=sha(wire([[r["id"],r["kind"],r["due"]] for r in rows]))
    commits_pin=sha(wire([[r["id"],r["commit"]] for r in writes]))
    # Position in the read-only due order, exact scheduled request time and completed time.
    exact=[[i,r["due"],r["completed"],r["proof_revision"],r["canonical_sha256"]]
           for i,r in enumerate(reads) if r["status"]==OK]
    return {"scope":scope,"availability_by_scheduled_due":availability,"catchup":recovery,
            "validated":full.get("validation"),"resource_timing":full["run"]["timing"],
            "scheduled_ids_due_sha256":scheduled_pin,"independently_committed_ids_and_head_sha256":commits_pin,
            "receipt_sha256_by_position_in_frozen_scope_offer_order":receipt_sha,
            "exact_read_witness_rows_position_due_done_revision_digest":exact,
            "read_status_codes_and_legend":{"legend":{"E":OK,"L":"PUBLICATION_LAG","R":"FRONTIER_CHANGED_DURING_READ",
                                                    "A":"PUBLICATION_AHEAD","?":"error_or_missing"},
                "ordered":''.join({OK:"E","PUBLICATION_LAG":"L","FRONTIER_CHANGED_DURING_READ":"R","PUBLICATION_AHEAD":"A"}
                                   .get(r["status"],"?") for r in reads)},
            "controls":full["controls"],"response_witnesses":full["response_witnesses"],
            "sampled_match_outside_hold":witnessed(timeline["independent_transition_samples"],
                                                   ((0,hold[0]),(hold[1],duration))),
            "real_policy":policy,
            "bin_sha256":sha(wire(full["run"]["one_second_actual_stage_bins"])),
            "one_second_actual_stage_bins":full["run"]["one_second_actual_stage_bins"]}


async def perform(root, seed, smoke, mode, old, mixed):
    population={}
    run=mixed["run_seed"]
    run.__globals__["Rig"]=make_rig(mixed,mode,population)
    full=await run(root,seed,smoke,old)
    result={key:full[key] for key in ("seed","plan_sha256","smoke","offer_count","failures",
            "drain_catchup_and_validation_s","hold_offsets_s","B_during_A_confirmed_hold","actual_child_processes") if key in full}
    result["mode"]=mode
    result["scopes"]={}
    for key, info in full.get("scopes",{}).items():
        try:
            policy=population[key].policy_receipt()
            # Compact witness keeps operation counts plus all admitted work/manifest pins;
            # detailed suppressed opportunities and read-only polls are in the raw arm report.
            info["full_policy"]=policy
            light={k:v for k,v in policy.items() if k not in ("head_polls","opportunities")}
            light["attempts"]=[p for p in policy["opportunities"] if p["outcome"]=="admitted"]
            light["opportunity_ledger_sha256"]=sha(wire(policy["opportunities"]))
            light["head_poll_ledger_sha256"]=sha(wire(policy["head_polls"]))
            if mode=="aware" and policy["watchdog_poll_max_interval_ns"] is not None:
                need(policy["watchdog_poll_max_interval_ns"]<=HALF,"watchdog authoritative poll missed 500 ms bound")
            need(info.get("validation",{}).get("rejected")==0,"missing validation or omitted/overflow offer")
            hold=[round(t*NS) for t in full["hold_offsets_s"]]
            result["scopes"][key]=scope_summary(key,info,light,hold,(7 if smoke else 40)*NS)
        except Exception as e:
            result["failures"].append(f"policy {key}: {type(e).__name__}: {e}")
    return result,full


def paired(fixed, aware):
    if fixed["failures"] or aware["failures"]:
        return {"complete":False,"reason":"at least one arm failed barrier, proof, timeout or accounting"}
    need(fixed["plan_sha256"]==aware["plan_sha256"] and fixed["hold_offsets_s"]==aware["hold_offsets_s"],
         "paired offer plan or fault differs")
    by={}
    for scope in ("A","B"):
        a=fixed["scopes"][scope]
        b=aware["scopes"][scope]
        need(a["scheduled_ids_due_sha256"]==b["scheduled_ids_due_sha256"] and
             a["independently_committed_ids_and_head_sha256"]==b["independently_committed_ids_and_head_sha256"] and
             a["validated"]["frontier"]==b["validated"]["frontier"],"paired schedule or independent native commit differs")
        u=a["availability_by_scheduled_due"]["outside_hold"]
        v=b["availability_by_scheduled_due"]["outside_hold"]
        need(u["scheduled"]==v["scheduled"],"paired outside-hold denominators changed")
        delta=(v["exact"]-u["exact"])/u["scheduled"]
        fixed_pub,aware_pub=a["real_policy"],b["real_policy"]
        base_work={"builds":fixed_pub["timed_attempts"],"verified_bytes":fixed_pub["work"]["verified_bytes"]}
        cand_work={"builds":aware_pub["timed_attempts"],"verified_bytes":aware_pub["work"]["verified_bytes"]}
        costs={k:{"fixed":value,"aware":cand_work[k],"ratio":cand_work[k]/value if value else None,
                  "pass":10*cand_work[k]<=11*value} for k,value in base_work.items()}
        costs["realized_attempts_differ"]=base_work["builds"]!=cand_work["builds"]
        costs["same_enforced_ceiling_2_per_sliding_second_80_timed"]=True
        old_p=a["availability_by_scheduled_due"]["all"]["p95_due_to_parsed_response_ns"]
        new_p=b["availability_by_scheduled_due"]["all"]["p95_due_to_parsed_response_ns"]
        tails={"fixed_ns":old_p,"aware_ns":new_p,"delta_ns":new_p-old_p,"allowed_regression_ns":max(old_p*.1,NS*.01),
               "pass":new_p-old_p<=max(old_p*.1,NS*.01)}
        catch=None
        if scope=="A":
            need(a["catchup"] is not None and b["catchup"] is not None,"missing timed corrected catchup")
            old_r=a["catchup"]["from_release_ns"]
            new_r=b["catchup"]["from_release_ns"]
            catch={"fixed_ns":old_r,"aware_ns":new_r,"delta_ns":new_r-old_r,"pass":new_r-old_r<=HALF}
        by[scope]={"outside_hold":{"fixed_exact":u["exact"],"aware_exact":v["exact"],"scheduled_each":u["scheduled"],
                                   "delta_fraction":delta,
                                   "A_gain_5pp" if scope=="A" else "B_loss_no_more_than_2pp":
                                       (20*(v["exact"]-u["exact"])>=u["scheduled"] if scope=="A" else
                                        50*(u["exact"]-v["exact"])<=u["scheduled"])},
                   "timed_cost_and_budget":costs,"all_scheduled_tail_guard":tails,"catchup_guard":catch}
    return {"complete":True,"by_scope":by}


def decide(pairs):
    checks=[p["comparison"] for p in pairs]
    if len(checks)!=4 or not all(c["complete"] for c in checks):
        return {"verdict":"INCOMPLETE_KEEP_FIXED","complete_pairs":sum(c["complete"] for c in checks)}
    scopes=[c["by_scope"] for c in checks]
    winners=sum(c["A"]["outside_hold"]["A_gain_5pp"] for c in scopes)
    gates={"A_gain_5pp_in_3_of_4":winners>=3,"B_loss_guard_all_pairs":all(c["B"]["outside_hold"]["B_loss_no_more_than_2pp"] for c in scopes),
           "budget_cost_guards_all_pairs_scopes":all(row["timed_cost_and_budget"][m]["pass"]
                    for c in scopes for row in c.values() for m in ("builds","verified_bytes")),
           "tail_guard_all_pairs_scopes":all(row["all_scheduled_tail_guard"]["pass"] for c in scopes for row in c.values()),
           "catchup_guard_all_pairs":all(c["A"]["catchup_guard"]["pass"] for c in scopes)}
    return {"verdict":"OPTIONAL_FURTHER_RESEARCH" if all(gates.values()) else "KEEP_FIXED",
            "A_5pp_pairs":winners,"gates":gates,"product_default_changed":False}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report",type=Path,required=True)
    parser.add_argument("--raw-dir",type=Path)
    parser.add_argument("--smoke",action="store_true")
    parser.add_argument("--seed",type=int,choices=(18019,54083),help=argparse.SUPPRESS)
    parser.add_argument("--mode",choices=MODES,help=argparse.SUPPRESS)
    parser.add_argument("--raw-arm",type=Path,help=argparse.SUPPRESS)
    args=parser.parse_args()
    for path,digest in PINS.items():
        need(sha(path.read_bytes())==digest,f"frozen source changed: {path.parent.name}/{path.name}")
    product=("python/orderguard_memory","python/orderguard_mcp")
    need(subprocess.run(["git","diff","--quiet",BASE,"--",*product],cwd=ROOT).returncode==0
         and not git("ls-files","--others","--exclude-standard","--",*product),"stock product differs")
    if args.seed is not None:
        began=clk()
        try:
            with tempfile.TemporaryDirectory(prefix=f"og-memory-policy-{args.mode}-") as scratch:
                root=Path(scratch)
                old=runpy.run_path(str(HERE.parent/"w1_scoped_mcp_reuse/probe.py"))
                dense=runpy.run_path(str(HERE.parent/"w1_dense_history_mcp/probe.py"))
                mixed=runpy.run_path(str(HERE.parent/"w1_mixed_real_memory/probe.py"))
                dense["restrict_env"](root)
                fence=dense["offline"]()
                result,raw=asyncio.run(asyncio.wait_for(perform(root,args.seed,args.smoke,args.mode,old,mixed),timeout=78))
                result["offline"]=fence
                if args.raw_arm:
                    raw["mode"]=args.mode
                    raw["offline"]=fence
                    store(args.raw_arm,raw)
        except Exception as e:
            result={"seed":args.seed,"mode":args.mode,"failures":[f"arm rig: {type(e).__name__}: {e}"]}
        result["wall_in_arm_ns"]=clk()-began
        store(args.report,result)
        return int(bool(result["failures"]))

    whole_start=clk()
    if args.raw_dir:
        args.raw_dir.mkdir(parents=True,exist_ok=True)
    result={"schema":"orderguard.path1.same-budget-mixed-memory-publication/v1","design_commit":DESIGN,
            "product_fixture_base":BASE,"source_pins":{str(p.relative_to(ROOT)):h for p,h in PINS.items()},
            "product_trees":{p:git("rev-parse",f"{BASE}:{p}") for p in product},
            "environment":{"python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,
                           "mcp":importlib.metadata.version("mcp"),"pydantic":importlib.metadata.version("pydantic"),
                           "host_cpus":__import__("os").cpu_count()},
            "functional_pair":None,"measured_pairs":[],"decision":{"verdict":"IN_PROGRESS"},
            "no_product_changes":True,"net_or_provider":False}
    dispatch=[(18019,MODES,True)]
    if not args.smoke:
        dispatch.extend((seed,order,False) for seed,order in PAIRS)
    with tempfile.TemporaryDirectory(prefix="og-policy-compare-") as scratch:
        for i,(seed,order,smoke) in enumerate(dispatch):
            arms={}
            for name in order:
                arm=f"{i:02}-{seed}-{name}"
                target=Path(scratch)/(arm+".json")
                cmd=[sys.executable,"-B",__file__,"--report",str(target),"--mode",name,"--seed",str(seed)]
                if smoke:
                    cmd+=["--smoke"]
                if args.raw_dir:
                    cmd+=["--raw-arm",str((args.raw_dir/(arm+".json")).resolve())]
                t=clk()
                remaining=890-(t-whole_start)/NS
                if remaining<=0:
                    r={"seed":seed,"mode":name,"failures":["whole experiment clock exhausted"]}
                else:
                    try:
                        proc=subprocess.run(cmd,cwd=ROOT,timeout=min(88,remaining),check=False)
                        r=json.loads(target.read_bytes()) if target.exists() else {
                            "seed":seed,"mode":name,"failures":[f"no arm report: {proc.returncode}"]}
                        r["exit_code"]=proc.returncode
                    except subprocess.TimeoutExpired:
                        r={"seed":seed,"mode":name,"failures":["arm/global watchdog expired"]}
                r["wall_with_arm_process_ns"]=clk()-t
                arms[name]=r
                print(f"pair={i} seed={seed} arm={name} smoke={smoke} failures={r['failures']} wall_s={r['wall_with_arm_process_ns']/NS:.2f}",flush=True)
            try:
                comparison=paired(arms["fixed"],arms["aware"])
            except Exception as e:
                comparison={"complete":False,"reason":f"{type(e).__name__}: {e}"}
            pair={"seed":seed,"order":order,"arms":arms,"comparison":comparison}
            if smoke:
                result["functional_pair"]=pair
            else:
                result["measured_pairs"].append(pair)
            if not comparison["complete"]:
                # Freeze the exact failure. No tuning, adaptive rerun or promoting a partial result.
                result["decision"]=decide(result["measured_pairs"])
                result["decision"]["stop_reason"]=comparison["reason"]
            elif args.smoke:
                result["decision"]={"verdict":"FUNCTIONAL_PASS_UNMEASURED"}
            elif len(result["measured_pairs"])==4:
                result["decision"]=decide(result["measured_pairs"])
            result["wall_elapsed_ns"]=clk()-whole_start
            store(args.report,result)
            if not comparison["complete"]:
                return 1
    return 0


if __name__=="__main__":
    raise SystemExit(main())
