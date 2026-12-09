"""Offline single-writer open-loop load instrumentation; not a product adapter."""
import argparse
from collections import Counter, defaultdict
import datetime
import hashlib
import json
import math
import os
from pathlib import Path
import platform
import queue
import sqlite3
import sys
import tempfile
import threading
import time

SCALE = 1_000_000_000
RATES = {"background": 50, "proposal": 10, "read": 5}
MIX = ("market",) * 14 + ("document",) * 3 + ("receipt",) * 2 + ("control",)
SEED = "og-load-preflight-dev-1"   # Not a held-out or certification seed.

def digest(data):
    return hashlib.sha256(json.dumps(data, separators=(",", ":"), sort_keys=True).encode()).hexdigest()

def scope(i):
    # Overlapping names. Half the offers hot on T00; rest spread across 31 scopes.
    return "T00" if i % 2 == 0 else f"T{1 + ((i // 2) % 31):02d}"

def schedule(seconds):
    out = []
    for priority, (op, rate) in enumerate(RATES.items()):
        for i in range(seconds * rate):
            out.append((i * SCALE // rate, priority, i, op))
    out.sort()
    return [(offset, op, i, scope(i)) for offset, _, i, op in out]

def initial_rows(n):
    return [(f"P{i:08d}", scope(i), "seed", f"{SEED}/P/{i}") for i in range(n)]

def oracle(preload, plan):
    counts = Counter(t for _, t, _, _ in initial_rows(preload))
    out = {}
    for _, op, i, t in plan:
        if op == "background":
            counts[t] += 1
            res = ("committed", str(counts[t]))
        elif op == "read":
            res = ("read", str(counts[t]))
        else:
            # Synthetic policy facts supplied by a fake proposer, no orders.
            res = ("held" if i % 3 == 0 else "refused" if i % 3 == 1 else "accepted", "")
        out[f"{op}/{i}"] = res
    return out

def connect(db):
    conn = sqlite3.connect(db, isolation_level=None)
    conn.execute("PRAGMA synchronous=FULL")
    return conn

def write_one(conn, op, i, tenant):
    oid = f"{op}/{i}"
    if op == "background":
        conn.execute("INSERT INTO facts VALUES(?,?,?,?)", (oid, tenant, MIX[i%20], f"{SEED}/B/{i}"))
        v = conn.execute("SELECT count(*) FROM facts WHERE tenant=?", (tenant,)).fetchone()[0]
        return ("committed", str(v))
    if op == "read":
        v = conn.execute("SELECT count(*) FROM facts WHERE tenant=?", (tenant,)).fetchone()[0]
        return ("read", str(v))
    # Proposal inputs model missing proof, over-limit, and within-limit. NO product code.
    proof = (i % 3 != 0)
    amount = (201 if i % 3 == 1 else 199)
    return ("held" if not proof else "refused" if amount > 200 else "accepted", "")

def quantiles(values):
    if not values: return {}
    xs = sorted(values)
    return {k: round(xs[math.ceil(p*len(xs))-1]/1_000_000, 3) for k, p in (("p50", .5), ("p95", .95), ("p99", .99), ("max", 1))}

def run(preload, seconds, stall_ms=0, corrupt=False):
    if not (1 <= preload <= 10000 and 1 <= seconds <= 30 and 0 <= stall_ms <= 3000):
        raise ValueError("this small smoke has fixed safe bounds")
    plan = schedule(seconds)
    expected = oracle(preload, plan)
    with tempfile.TemporaryDirectory() as temp:
        db = os.path.join(temp, "fixture.sqlite")
        c = connect(db)
        actual_journal = c.execute("PRAGMA journal_mode=WAL").fetchone()[0]
        actual_sync = c.execute("PRAGMA synchronous").fetchone()[0]
        c.executescript("CREATE TABLE facts(id TEXT PRIMARY KEY, tenant TEXT, kind TEXT, value TEXT); CREATE INDEX by_tenant ON facts(tenant); CREATE TABLE results(id TEXT PRIMARY KEY, op TEXT, outcome TEXT, value TEXT);")
        c.execute("BEGIN")
        rows = initial_rows(preload)
        c.executemany("INSERT INTO facts VALUES(?,?,?,?)", rows)
        c.execute("COMMIT")
        assert c.execute("SELECT count(*) FROM facts").fetchone()[0] == preload
        c.close()
        q = queue.Queue()
        responses, errors, offers = [], [], []
        ready = threading.Event()
        poison = object()
        def consumer():
            try:
                conn = connect(db)
                try:
                    ready.set()
                    first = True
                    while True:
                        job = q.get()
                        if job is poison: break
                        op, i, tenant, due, enqueue = job
                        start = time.perf_counter_ns()
                        if first and stall_ms: time.sleep(stall_ms/1000)
                        first = False
                        conn.execute("BEGIN")
                        result, value = write_one(conn, op, i, tenant)
                        conn.execute("INSERT INTO results VALUES(?,?,?,?)", (f"{op}/{i}", op, result, value))
                        # Intentional broken ACK for the independent negative test only.
                        lose = corrupt and op == "read" and i == 0
                        conn.execute("ROLLBACK" if lose else "COMMIT")
                        ack = time.perf_counter_ns()
                        responses.append((op, i, result, value, due, enqueue, start, ack))
                finally: conn.close()
            except BaseException as exc:
                errors.append(repr(exc))
                ready.set()
        worker = threading.Thread(target=consumer)
        worker.start()
        ready.wait()
        epoch = time.perf_counter_ns() + 20_000_000
        for offset, op, i, tenant in plan:
            due = epoch + offset
            remaining = (due - time.perf_counter_ns())/SCALE
            if remaining > 0: time.sleep(remaining)
            enqueue = time.perf_counter_ns()
            offers.append((op,i,enqueue,due))
            q.put_nowait((op,i,tenant,due,enqueue))
        end_window = epoch + seconds * SCALE
        q.put_nowait(poison)
        worker.join()
        # queue/backlog from timestamps; no racy qsize() samples.
        def interval_peak(starts, ends):
            deltas = sorted([(x, 1) for x in starts]+[(x, -1) for x in ends])
            cur = top = 0
            for _, d in deltas:
                cur += d
                top = max(top, cur)
            return top
        ack_map = {f"{a}/{i}": (v,x) for a,i,v,x,*_ in responses}
        conn=connect(db)
        stored={oid:(v,x) for oid,v,x in conn.execute("SELECT id,outcome,value FROM results")}
        fact_rows=conn.execute("SELECT id,tenant,kind,value FROM facts ORDER BY id").fetchall()
        conn.close()
        expected_facts = sorted(rows + [(f"background/{i}", t, MIX[i%20], f"{SEED}/B/{i}") for _,op,i,t in plan if op=="background"])
        timings = defaultdict(lambda: defaultdict(list))
        for op,i,res,val,due,enq,start,ack in responses:
            for group in (op, op+"/"+res):
                for metric,delay in (("scheduler_lateness", enq-due), ("queue_wait", start-enq), ("service_including_commit", ack-start), ("offer_to_ack", ack-enq), ("scheduled_to_ack", ack-due)):
                    timings[group][metric].append(delay)
        expected_ids = [f"{op}/{i}" for _,op,i,_ in plan]
        offered_ids = [f"{op}/{i}" for op,i,*_ in offers]
        ack_ids = [f"{op}/{i}" for op,i,*_ in responses]
        checks = {
            "no_worker_errors": not errors,
            "all_plan_ids_offered_in_order": expected_ids == offered_ids,
            "each_offer_acknowledged_once_in_order": offered_ids == ack_ids,
            "oracle_matches_emitted_results": expected == ack_map,
            "every_ack_matches_reopened_store": ack_map == stored,
            "all_initial_and_background_records_exact_after_reopen": fact_rows == expected_facts,
        }
        count = lambda xs: dict(sorted(Counter(xs).items()))
        enqs = [e[2] for e in offers]; starts = [r[6] for r in responses]; acks = [r[7] for r in responses]
        return {
            "preload_records_excluded_from_offers":preload, "offered_window_s":seconds,
            "injected_first_service_stall_ms":stall_ms, "injected_lost_result_before_ack":corrupt,
            "planned":count(op for _,op,_,_ in plan), "offered":count(op for op,*_ in offers),
            "acknowledged":count(op for op,*_ in responses), "acknowledged_dispositions":count(r[2] for r in responses),
            "persisted_results_after_reopen":len(stored), "events_in_store_after_reopen":len(fact_rows),
            "missing_or_changed_ack_after_reopen":sorted(k for k,v in ack_map.items() if stored.get(k)!=v),
            "unacknowledged_ids":sorted(set(offered_ids)-set(ack_ids)), "errors":errors, "checks":checks,
            "invariants_pass":all(checks.values()), "plan_sha256":digest(plan), "preload_sha256":digest(rows),
            "oracle_sha256":digest(expected), "emitted_sha256":digest(ack_map), "reopened_results_sha256":digest(stored),
            "peak_waiting_excludes_in_service":interval_peak(enqs,starts), "peak_outstanding_includes_in_service":interval_peak(enqs,acks),
            "scheduled_through_window_end":len(plan), "offered_through_window_end":sum(t<=end_window for t in enqs),
            "acks_through_window_end":sum(t<=end_window for t in acks),
            "outstanding_at_window_end":sum(t<=end_window for t in enqs)-sum(t<=end_window for t in acks),
            "last_ack_after_window_end_ms":round(max(0,max(acks,default=end_window)-end_window)/1e6,3),
            "elapsed_first_due_to_last_ack_ms":round((max(acks,default=epoch)-epoch)/1e6,3),
            "latency_ms_nearest_rank":{g:{k:quantiles(v) for k,v in z.items()} for g,z in timings.items()},
            "effective_journal_mode":actual_journal, "effective_synchronous_numeric":actual_sync,
        }

def main():
    ap=argparse.ArgumentParser()
    ap.add_argument("--preload", type=int,default=2048)
    ap.add_argument("--seconds",type=int,default=2)
    ap.add_argument("--output",type=Path)
    args=ap.parse_args()
    runs={label:run(args.preload,args.seconds,stall,broken) for label,stall,broken in (("baseline",0,False),("baseline_repeat",0,False),("stall_control",600,False),("broken_ack_control",0,True))}
    a,b,c,d = runs.values()
    # A severely loaded host can legitimately make the stall comparison inconclusive.
    comparison={"valid_runs_pass":all(r["invariants_pass"] for r in (a,b,c)),
                "same_inputs_and_correct_outputs":len({(r["plan_sha256"],r["preload_sha256"],r["reopened_results_sha256"]) for r in (a,b,c)})==1,
                "stall_builds_queue":c["peak_waiting_excludes_in_service"]>=10 and c["peak_waiting_excludes_in_service"]>max(r["peak_waiting_excludes_in_service"] for r in (a,b)),
                "lost_read_ack_detected":not d["invariants_pass"] and d["missing_or_changed_ack_after_reopen"]==["read/0"] and not d["checks"]["every_ack_matches_reopened_store"]}
    output={"schema":"w1-load-preflight-v1","scope":"synthetic instrumentation only; real Memory, RMS and Stage 2 NOT tested","generated_at_utc":datetime.datetime.now(datetime.timezone.utc).isoformat(),
            "environment":{"python":platform.python_version(),"platform":platform.system(),"machine":platform.machine(),"sqlite":sqlite3.sqlite_version,"storage":"temporary local SQLite WAL; FULL; single writer thread; no cache flush"},"seed":SEED,"rates_per_s":RATES,"source_sha256":hashlib.sha256(Path(__file__).read_bytes()).hexdigest(),"runs":runs,"comparison":comparison}
    rendered = json.dumps(output, indent=2,sort_keys=True)+"\n"
    if args.output: args.output.write_text(rendered)
    else: sys.stdout.write(rendered)
    return 0 if all(comparison.values()) else 1
if __name__=="__main__":
    raise SystemExit(main())
