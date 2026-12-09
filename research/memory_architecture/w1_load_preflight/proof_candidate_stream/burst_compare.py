"""Replay the frozen plan at the SAME 40/s average, ten simultaneous offers per slot.
Measures client-visible outstanding bytes/requests, *not* internal candidate queue depth.
"""
import argparse, collections, hashlib, json, os, pathlib, sqlite3, subprocess
import sys, tempfile, threading, time
import probe

def burst(candidate,db,phase):
    proc=subprocess.Popen([sys.executable,"-B",str(candidate),str(db)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,bufsize=0)
    watchdog=threading.Timer(12,proc.kill);watchdog.start()
    observations=[]; faults=[]
    def reader():
        try:
            for ln in proc.stdout:
                instant=time.perf_counter_ns()
                observations.append((instant,json.loads(ln)))
        except Exception as e: faults.append(type(e).__name__)
    thread=threading.Thread(target=reader);thread.start()
    sent=[]
    # Pre-encode outside the measured offers. Every ten arrive in the same pipe write.
    batches=[b"".join(probe.canonical(x["q"])+b"\n" for x in phase[i:i+10]) for i in range(0,len(phase),10)]
    epoch=time.perf_counter_ns()+100_000_000
    try:
        for i,b in enumerate(batches):
            due=epoch+i*250_000_000
            wait=(due-time.perf_counter_ns())/1e9
            if wait>0: time.sleep(wait)
            offered=time.perf_counter_ns()
            n=proc.stdin.write(b)
            if n!=len(b):raise RuntimeError("short write")
            returned=time.perf_counter_ns()
            sent.extend([(due,offered,returned)]*10)
        proc.stdin.close();thread.join(8);proc.wait(2)
        if thread.is_alive() or proc.returncode or proc.stderr.read() or faults: raise RuntimeError("candidate failed")
    finally:
        if proc.poll() is None: proc.kill();proc.wait()
        watchdog.cancel();proc.stdout.close();proc.stderr.close()
        if not proc.stdin.closed:proc.stdin.close()
    return epoch,sent,observations

def main():
    ap=argparse.ArgumentParser();ap.add_argument("--out",type=pathlib.Path,required=True);args=ap.parse_args()
    path=probe.HERE/"observed"
    orig=json.loads((path/"report.json").read_text())
    plan=json.loads((path/"frozen-plan.json").read_text())
    assert probe.sha(probe.canonical(plan))==orig["plan_sha256_canonical_payload"]
    assert orig["candidate_sha256"]==probe.sha(probe.DEFAULT_CANDIDATE.read_bytes())
    # Change only arrival grouping for the actual public CLI, no changes to source files.
    old=probe.timed_cli;probe.timed_cli=burst
    try: trials=[probe.trial(probe.DEFAULT_CANDIDATE,plan,36) for _ in range(2)]
    finally:probe.timed_cli=old
    checks={"rate_and_count_held":all(t["offered"]==100 and t["timed_replies"]==100 for t in trials),
            "same_current_and_reopened_semantics_as_uniform":all((t["result_sha256"],t["reopen_result_sha256"])==(orig["trials"][0]["result_sha256"],orig["trials"][0]["reopen_result_sha256"]) and not t["mismatched_ids"] for t in trials),
            "increased_client_outstanding":all(t["max_outstanding_including_process_and_transit"]>=10 and t["max_outstanding_including_process_and_transit"]>max(oldt["max_outstanding_including_process_and_transit"] for oldt in orig["trials"]) for t in trials),
            "all_20_writes_committed":all(t["clock_contiguous_and_in_declared_order"] and t["timed_write_commits"]==20 and t["final_database_mutations"]==36 for t in trials)}
    args.out.mkdir(exist_ok=False)
    for i,t in enumerate(trials):
        traces=t.pop("observations"); reopened=t.pop("reopened")
        t["client_to_reply_by_burst_position_ms"]={str(pos+1):probe.summary_latency([x["response_rel_ns"]-x["offer_rel_ns"] for x in traces[pos::10]]) for pos in (0,4,9)}
        t["max_outstanding_note"]="client bound: ten requests admitted at the same write; not an internal worker queue metric"
        (args.out/f"observations-{i+1}.json").write_bytes(probe.canonical({"timed":traces,"reopened":reopened})+b"\n")
    report={"scope":"paired workload-shape comparison only, not capacity", "rate":"10 offers per common write every 250ms; 100 offers in 2.5s including final nominal interval", "uniform_reference_sha256":probe.sha((path/"report.json").read_bytes()),"checks":checks,"trials":trials,"candidate_sha256":orig["candidate_sha256"],"burst_source_sha256":probe.sha(pathlib.Path(__file__).read_bytes())}
    (args.out/"report.json").write_text(json.dumps(report,sort_keys=True,indent=2)+"\n")
    print(json.dumps(checks));return 0 if all(checks.values()) else 1
if __name__=="__main__":raise SystemExit(main())
