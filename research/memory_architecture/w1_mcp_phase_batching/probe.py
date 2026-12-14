"""Predeclared phase-batched fresh versus capped retained real local MCP."""

import argparse
import asyncio
from contextlib import AsyncExitStack
import importlib.metadata
import json
import math
import os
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
DESIGN = "b16adaba1a7838621cdfe7a888976c9fb3b21f66"
BASE = "1b4dac652a65702fbbe8c8deb0be805538a04744"
OLD = HERE.parent/"w1_scoped_mcp_reuse"/"probe.py"
DENSE = HERE.parent/"w1_dense_history_mcp"/"probe.py"
PINS = {HERE/"DESIGN.md":"1e16be283d3f6734e4586d0c3fa466187baf2a494adf41ed9eaeb51c19fd684b",
        OLD:"cf059b411d603c1ebdcc14311229ed00b6b388aac159c6a93ece11b319d3477d",
        DENSE:"a7f42639a3feb8dadf1ec3203c6282906f893664e72b0ea63af699d42abaea15"}
ARMS=("phase_fresh","capped")
SECOND=1_000_000_000
PRESS=3*SECOND
REAP=7*SECOND
CAP_RPC=8
MAX_RSS_KIB=128*1024
MAX_FDS=64
# Separate fixture transport cap: existing full quote-bundle cap + 8 KiB
# closed JSON metadata/framing room, without relaxing individual proof caps.
MAX_TEXT=32768+8192
WARM_LABELS={"initial_foreign","lag_before_history","corrected_history","corrected_foreign"}
FIRST=("initial_current","lag_after_current")


def require(ok,note):
    if not ok:
        raise ValueError(note)


def clk():
    return time.perf_counter_ns()


def git(*args):
    return subprocess.check_output(["git",*args],cwd=ROOT).decode().strip()


def scoped_bounds(data,wire,bounds):
    views=[data.get("evidence")] if "evidence" in data else [data["earlier"],data["later"]]
    for view in (v for v in views if v is not None):
        quotes=[p["quote"].encode("utf-8") for p in view["proofs"]]
        require(len(quotes)<=bounds.MAX_CLAIMS and all(len(q)<=bounds.MAX_SPAN for q in quotes)
                and sum(map(len,quotes))<=bounds.MAX_BUNDLE,"existing source proof caps exceeded")
    require(len(wire(data))<=MAX_TEXT,"structured response cap exceeded")


def check_sample(iden):
    require(0<iden["rss_kib"]<=MAX_RSS_KIB and 0<iden["fd_count"]<=MAX_FDS,
            "unavailable or excessive MCP resource sample")


class Child:
    def __init__(self,old,env,role,phase,capped):
        self.old,self.env,self.role,self.phase,self.capped = old,env,role,phase,capped
        self.stack=AsyncExitStack()
        self.live=False

    async def open(self):
        self.started=clk()
        async with asyncio.timeout(REAP/SECOND):
            self.client,self.stats=await self.stack.enter_async_context(self.old["actual_session"](self.env))
        self.ready=clk()
        self.expires=self.ready+PRESS
        self.stats.update(role=self.role,phase=self.phase,capped=self.capped,ready_epoch_ns=self.ready)
        self.live=True
        self.sample("ready_sample")
        return self

    def sample(self,key):
        ident=self.old["process_identity"](self.stats["identity"]["pid"])
        require(self.old["same_proc"](ident,self.stats["identity"]),"MCP PID/start identity changed")
        check_sample(ident)
        self.stats[key]=ident

    def same_child_alive(self):
        pid=self.stats["identity"]["pid"]
        try:
            ticks=int(Path(f"/proc/{pid}/stat").read_text().rsplit(") ",1)[1].split()[19])
        except FileNotFoundError:
            return False
        return ticks==self.stats["identity"]["start_ticks"]

    async def close(self,reason):
        require(self.live,"no open child to reap")
        # Admission expires at the original ready+3s. Closing/reaping has its own budget.
        self.stats["close_reason"]=reason
        self.sample("close_sample")
        at=clk()
        self.stats["close_requested_from_ready_ns"]=at-self.ready
        if reason=="cap_expired":
            require(at>=self.expires,"capped reader closed before intended expiry")
        remaining=(self.started+REAP-at)/SECOND
        require(remaining>0,"spawn-to-reap budget exhausted before close")
        # AnyIO cancellation contexts in the pinned stdio tool are entered and
        # exited in this task, not handed to a separate asyncio Task.
        async with asyncio.timeout(remaining):
            await self.stack.aclose()
        self.live=False
        self.stats["spawn_to_reap_ns"]=clk()-self.started
        self.stats["reaped_identity_absent"]=not self.same_child_alive()
        require(self.stats["exit_code"]==0 and self.stats["reaped_identity_absent"] and
                self.stats["spawn_to_reap_ns"]<=REAP,"child not cleanly reaped within frozen budget")

    async def read(self,label,proof_fn,bounds,requested=None):
        rpc_name={"lag_before_current":"lag_current","lag_after_current":"lag_current",
                  "lag_before_history":"lag_history"}.get(label,label)
        began=clk()
        if self.capped:
            require(began<self.expires and len(self.stats["requests"])<CAP_RPC,"expired/exhausted child attempted RPC")
        until=min(self.expires if self.capped else self.started+REAP,self.started+REAP)
        async with asyncio.timeout(max(0,(until-began)/SECOND)):
            response=await self.old["rpc"](self.client,self.stats,rpc_name)
            status=proof_fn(rpc_name,response)
            scoped_bounds(response,self.old["wire"],bounds)
            data=self.stats["requests"][-1]
            check_sample(data)
            require(data["text_payload_bytes"]<=MAX_TEXT,"visible text response cap exceeded")
            if status in {"PUBLICATION_LAG","MISSING_EVIDENCE"}:
                serialized=self.old["wire"](response).decode()
                needles=[self.old["WORDS"][r] for r in ("r1","r2","s1")]+["occ/r1","occ/r2","occ/s1"]
                require(response["evidence"] is None and not any(x in serialized for x in needles),
                        "gap exposed stale, partial or foreign source metadata")
        validated=clk()
        if self.capped:
            require(validated<self.expires,"capped RPC completed after admission expired")
        self.stats["requests"][-1].update(label=label,semantic_status=status,
                                         ready_to_validated_rpc_ns=validated-began,
                                         request_to_validated_ns=validated-(began if requested is None else requested),
                                         validated_at_relative_ready_ns=validated-self.ready)
        return response,status


async def benchmark_arm(root,mode,old,bounds):
    setup=clk()
    root.mkdir()
    t=old["Fixture"](root/"target","north")
    c=old["Fixture"](root/"control","south")
    live=[]
    stats=[]
    try:
        frontier=old["writer_frontier"]
        old_cut=frontier(t.writer_path,t.scope)
        control_cut=frontier(c.writer_path,c.scope)
        require(old_cut["sequence"]==control_cut["sequence"]==2,"initial fixture cuts changed")
        t.verify_publication(t.initial)
        c.verify_publication(c.initial)
        env,control_env=t.env(),c.env()
        old_pointer=t.pointer.read_bytes()
        old_bytes=(t.root/t.initial["export"]).read_bytes()
        control_pointer=c.pointer.read_bytes()
        new_cut=None
        excludes={}
        outputs={}
        statuses={}
        scope_events={}
        max_live=0
        setup_ns=clk()-setup

        async def opened(config,role,phase):
            nonlocal max_live
            require(not any(x.live and x.role==role for x in live),"overlapping child for one enrollment")
            child=Child(old,config,role,phase,mode=="capped")
            try:
                await child.open()
            except BaseException:
                await child.stack.aclose()
                raise
            live.append(child)
            stats.append(child.stats)
            max_live=max(max_live,sum(x.live for x in live))
            require(max_live<=2,"too many simultaneous MCP children")
            return child

        async def call(child,fixture,label,first=None):
            if fixture is t:
                def proof_fn(r,reply):
                    return old["validate"](r,reply,t.scope,t.stream,old_cut,new_cut,t.initial)
            else:
                def proof_fn(r,reply):
                    return old["validate"](r,reply,c.scope,c.stream,control_cut,None,c.initial)
            outputs[label],statuses[label]=await child.read(label,proof_fn,bounds,first)

        async def control(phase):
            start=clk()
            h=await opened(control_env,"control",phase)
            await call(h,c,"control_"+phase)
            require(frontier(c.writer_path,c.scope)==control_cut and c.pointer.read_bytes()==control_pointer,
                    "independent control scope changed")
            await h.close("control_phase_done")
            excludes["control_"+phase]=clk()-start

        async def wait_for_release(at,name):
            start=clk()
            if start<at:
                await asyncio.sleep((at-start)/SECOND)
            now=clk()
            require(now>=at,"clock returned before common fixture release")
            # Only actual wait until the common release is excluded; scheduler lateness
            # remains user-visible and counts toward end-to-end and first-after-expiry.
            excludes[name]=max(0,at-start)
            return now

        start=clk()
        await control("initial")
        first_arrival=clk()
        child=await opened(env,"target","original")
        epoch=child.ready
        await call(child,t,"initial_current",first_arrival)
        await call(child,t,"initial_foreign")
        if mode=="phase_fresh":
            await child.close("original_phase_done")
        at=clk()
        new_cut=t.append("r2")
        require(new_cut["sequence"]==3 and new_cut["head_sha256"]!=old_cut["head_sha256"] and
                t.pointer.read_bytes()==old_pointer and t.writer_path.with_name("writer.sqlite-wal").is_file(),
                "real independently observed committed correction or old manifest missing")
        excludes["source_commit_verify"]=clk()-at
        await control("lag")
        pre_release=epoch+2*SECOND
        cut=epoch+PRESS
        scope_events["common_pre_lag_release_from_first_ready_ns"]=pre_release-epoch
        scope_events["common_post_lag_release_from_first_ready_ns"]=cut-epoch
        await wait_for_release(pre_release,"common_wait_before_pre_lag")
        if mode=="phase_fresh":
            child=await opened(env,"target","writer_ahead")
        require(t.pointer.read_bytes()==old_pointer,"publication advanced before pre-expiry lag")
        await call(child,t,"lag_before_current",pre_release)
        await call(child,t,"lag_before_history")
        scope_events["pre_lag_observed_from_first_ready_ns"]=clk()-epoch
        require(clk()<cut,"the usable pre-expiry window was missed")
        await wait_for_release(cut,"common_wait_before_post_lag")
        require(t.pointer.read_bytes()==old_pointer,"old manifest did not persist across cutoff")
        if mode=="capped":
            original=child
            await original.close("cap_expired")
            scope_events["expiry_reaped_before_replacement"]=not original.same_child_alive()
            child=await opened(env,"target","post_expiry_same_enrollment")
            require(not old["same_proc"](original.stats["identity"],child.stats["identity"]),
                    "expiry did not replace actual kernel child")
        else:
            scope_events["baseline_post_read_same_writer_ahead_child"]=True
        await call(child,t,"lag_after_current",cut)
        scope_events["post_lag_observed_from_first_ready_ns"]=clk()-epoch
        require(t.pointer.read_bytes()==old_pointer,"publication advanced before the second real lag observation")
        if mode=="phase_fresh":
            await child.close("writer_ahead_phase_done")
        a=clk()
        pub=t.publish("corrected")
        t.verify_publication(pub)
        require((pub["through"],pub["source_head"])==(new_cut["sequence"],new_cut["head_sha256"]) and
                pub["export_sha256"]!=t.initial["export_sha256"],"corrected publication not pinned")
        excludes["corrected_publication_verify"]=clk()-a
        if mode=="phase_fresh":
            child=await opened(env,"target","corrected")
        for label in ("corrected_current","corrected_history","corrected_foreign"):
            await call(child,t,label)
        await child.close("episode_done")
        await control("corrected")
        wall=clk()-start
        target=[s for s in stats if s["role"]=="target"]
        ctl=[s for s in stats if s["role"]=="control"]
        expected_groups=([["initial_current","initial_foreign"],["lag_before_current","lag_before_history",
                          "lag_after_current"],["corrected_current","corrected_history","corrected_foreign"]]
                         if mode=="phase_fresh" else
                         [["initial_current","initial_foreign","lag_before_current","lag_before_history"],
                          ["lag_after_current","corrected_current","corrected_history","corrected_foreign"]])
        require([[r["label"] for r in s["requests"]] for s in target]==expected_groups and len(ctl)==3 and
                all(len(s["requests"])==1 for s in ctl),"wrong observed per-phase/capped request/process topology")
        identities={(s["identity"]["pid"],s["identity"]["start_ticks"]) for s in stats}
        require(len(identities)==len(stats) and all(not x.live and not x.same_child_alive() for x in live),
                "child identity overlapped or failed to terminate")
        require(outputs["lag_before_history"]==outputs["corrected_history"] and
                outputs["control_initial"]==outputs["control_lag"]==outputs["control_corrected"] and
                (t.root/t.initial["export"]).read_bytes()==old_bytes and t.env()==env and c.env()==control_env,
                "archive/control proof or static host enrollment changed")
        useful=wall-sum(excludes.values())
        require(useful>0,"invalid timing exclusion ledger")
        return {"mode":mode,"target_children":target,"control_children":ctl,"max_live_children":max_live,
                "statuses":statuses,"proof_payload_sha256":{k:old["sha"](old["wire"](v)) for k,v in outputs.items()},
                "proof_inputs":{"old_frontier":old_cut,"corrected_frontier":new_cut,"control_frontier":control_cut,
                                "initial_export":t.initial["export_sha256"],"corrected_export":pub["export_sha256"],
                                "unaffected_export":c.initial["export_sha256"]},
                "fixture_setup_ns":setup_ns,"target_wall_ns":wall,"excluded_ns":excludes,"useful_session_ns":useful,
                "phase_events":scope_events}
    finally:
        for child in reversed(live):
            if child.live:
                await child.stack.aclose()
        t.writer.db.close()
        c.writer.db.close()


def stats(series):
    s=sorted(series)
    require(bool(s),"empty sample")
    return {"n":len(s),"median_ns":statistics.median(s),"p90_ns":s[math.ceil(.90*len(s))-1],
            "p95_ns":s[math.ceil(.95*len(s))-1],"max_ns":s[-1]}


def summarize(pairs):
    timing={}
    gains=[]
    for mode in ARMS:
        arms=[p["arms"][mode] for p in pairs]
        targets=[s for a in arms for s in a["target_children"]]
        children=targets+[s for a in arms for s in a["control_children"]]
        requests=[r for s in targets for r in s["requests"]]
        sizes=[r["text_payload_bytes"] for s in children for r in s["requests"]]
        samples=[x for s in children for x in [s["ready_sample"],s["close_sample"],*s["requests"]]]
        timing[mode]={
            "first_segments":{label:{key:stats(r[key] for r in requests if r["label"]==label)
                            for key in ("request_to_validated_ns","ready_to_validated_rpc_ns")} for label in FIRST},
            "within_phase_warm_rpc":stats(r["ready_to_validated_rpc_ns"] for r in requests if r["label"] in WARM_LABELS),
            "whole_useful_session":stats(a["useful_session_ns"] for a in arms),
            "child_spawn_to_reap":stats(s["spawn_to_reap_ns"] for s in targets),
            "first_startup":stats(a["target_children"][0]["spawn_to_ready_ns"] for a in arms),
            "resources":{"max_sampled_rss_kib_per_child":max(x["rss_kib"] for x in samples),
                         "max_sampled_fds_per_child":max(x["fd_count"] for x in samples),
                         "max_concurrent_observed_children":max(a["max_live_children"] for a in arms),
                         "target_children_spawned_reaped":len(targets),"control_children_spawned_reaped":len(children)-len(targets),
                         "request_bytes":{"n":len(sizes),"min":min(sizes),"max":max(sizes)}}}
    for p in pairs:
        f,c=(p["arms"][m]["useful_session_ns"] for m in ARMS)
        gains.append((f-c)/f)
    veto=[]
    guards={}
    for label in FIRST:
        f,c=(timing[m]["first_segments"][label] for m in ARMS)
        fr,cr=(z["request_to_validated_ns"] for z in (f,c))
        p90=cr["p90_ns"]-fr["p90_ns"]
        pct=p90/fr["p90_ns"]
        max_end=cr["max_ns"]-fr["max_ns"]
        max_rpc=c["ready_to_validated_rpc_ns"]["max_ns"]-f["ready_to_validated_rpc_ns"]["max_ns"]
        passes=pct<=.10 and p90<=50_000_000 and max_end<=100_000_000 and max_rpc<=30_000_000
        guards[label]={"p90_regression_fraction":pct,"p90_regression_ns":p90,
                       "end_to_end_max_regression_ns":max_end,"post_readiness_rpc_max_regression_ns":max_rpc,"pass":passes}
        if not passes:
            veto.append(label)
    win=sum(x>0 for x in gains)
    median=statistics.median(gains)
    success=not veto and median>=.15 and win>=12
    return {"timings":timing,"pair_gain_fractions":gains,"paired_median_gain_fraction":median,
            "capped_faster_pair_count":win,"fresh_faster_pair_count":sum(x<0 for x in gains),
            "first_response_guards":guards,"vetoes":veto,"optional_retention_research_qualified":success,
            "default_recommendation":"NO_CHANGE_RESEARCH_ONLY" if success else "KEEP_FRESH_PER_PHASE"}


async def collect(root,smoke,old,bounds,progress):
    stable=None
    for i in range(1 if smoke else 18):
        order=ARMS if i%2==0 else ARMS[::-1]
        pair={"i":i,"phase":"warmup" if i<2 else "measured","order":list(order),"arms":{}}
        pair_root=root/f"pair-{i:02}"
        pair_root.mkdir()
        for mode in order:
            progress["current"]={"pair":i,"arm":mode}
            value=await benchmark_arm(pair_root/mode,mode,old,bounds)
            pair["arms"][mode]=value
        freeze=lambda arm:{k:arm[k] for k in ("statuses","proof_payload_sha256","proof_inputs")}
        seen=freeze(pair["arms"]["phase_fresh"])
        require(seen==freeze(pair["arms"]["capped"]),"arm exact correctness output divergence")
        stable=seen if stable is None else stable
        require(seen==stable,"prepared proof/inputs changed across fixed trials")
        progress["stable_receipts"]=stable
        progress["completed_pairs"].append(pair)
        print(f"{pair['phase']} pair {i+1} complete",flush=True)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report",type=Path,required=True)
    parser.add_argument("--smoke",action="store_true")
    args=parser.parse_args()
    start=clk()
    progress={"completed_pairs":[]}
    result={"schema":"og.path1.mcp-phase-batching/v1","design":DESIGN,"base":BASE,"status":"BLOCKED",
            "default_recommendation":"KEEP_FRESH_PER_PHASE"}
    try:
        product=("python/orderguard_memory","python/orderguard_mcp")
        require(subprocess.run(["git","diff","--quiet",BASE,"--",*product],cwd=ROOT).returncode==0
                and not git("ls-files","--others","--exclude-standard","--",*product),"pinned product files differ")
        with tempfile.TemporaryDirectory(prefix="og-mcp-phase-batching-") as tmp:
            root=Path(tmp)
            for path,pin in PINS.items():
                require(__import__("hashlib").sha256(path.read_bytes()).hexdigest()==pin,"pinned design/primitive changed")
            fence=runpy.run_path(str(DENSE))
            fence["restrict_env"](root)
            result["offline"]=fence["offline"]()
            old=runpy.run_path(str(OLD))
            from orderguard_memory import evidence_bundle
            asyncio.run(asyncio.wait_for(collect(root,args.smoke,old,evidence_bundle,progress),timeout=285))
        measured=[p for p in progress["completed_pairs"] if p["phase"]=="measured"]
        if not args.smoke:
            require(len(measured)==16 and [sum(tuple(p["order"])==o for p in measured)
                                          for o in (ARMS,ARMS[::-1])]==[8,8],"fixed measured pair count not met")
            result["summary"]=summarize(measured)
            result["default_recommendation"]=result["summary"]["default_recommendation"]
        result.update(status="SMOKE_PASS" if args.smoke else "PASS",
                      checkout=git("rev-parse","HEAD"),product_trees={p:git("rev-parse",f"{BASE}:{p}") for p in product},
                      runtime={"python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,
                               "mcp":importlib.metadata.version("mcp"),"cpus_observed":os.cpu_count()},
                      timing={"time_unit":"monotonic_ns","percentiles":"nearest rank",
                              "sample_limit_seconds":300,"cap_seconds_ready":3,"rpc_cap":CAP_RPC,"spawn_to_reap_seconds":7,
                              "rss_cap_kib":MAX_RSS_KIB,"fd_cap":MAX_FDS,"text_payload_cap_bytes":MAX_TEXT},
                      matched_status_and_proof_failures=0,
                      checked_pins={p.relative_to(ROOT).as_posix():h for p,h in PINS.items()})
    except (ValueError,OSError,TimeoutError,ExceptionGroup) as exc:
        result["blocked_reason"]={"type":type(exc).__name__,"detail":repr(exc)}
        print(f"BLOCKED: {result['blocked_reason']}",file=sys.stderr)
    result["command_elapsed_ns"]=clk()-start
    result["evidence"]=progress
    args.report.write_text(json.dumps(result,ensure_ascii=False,sort_keys=True,separators=(",",":"))+"\n",encoding="utf-8")
    print(result["status"])
    return 0 if result["status"] in {"SMOKE_PASS","PASS"} else 2


if __name__=="__main__":
    raise SystemExit(main())
