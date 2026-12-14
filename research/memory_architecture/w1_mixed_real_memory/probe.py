"""Mixed real Memory calibration. Offline synthetic organization only."""
import argparse
import asyncio
from collections import Counter
from contextlib import AsyncExitStack, closing
import hashlib
from itertools import chain
import json
import math
import os
from pathlib import Path
import random
import runpy
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import threading
import time
import importlib.metadata

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
DESIGN = "1d209765cfdf62f1b1997340e19449743c5e088d"
BASE = "d9b6e00d0415602baa6e41167b84cc59177b4d08"
PINS = {
    HERE / "DESIGN.md": "08de00ce1901e63bb11253fdaf72aa28e4da33ae8ae0cac33183261b8ff71ea2",
    HERE.parent / "w1_scoped_mcp_reuse/probe.py": "cf059b411d603c1ebdcc14311229ed00b6b388aac159c6a93ece11b319d3477d",
    HERE.parent / "w1_dense_history_mcp/probe.py": "a7f42639a3feb8dadf1ec3203c6282906f893664e72b0ea63af699d42abaea15",
}
SEEDS = (18019, 54083)
NS = 1_000_000_000
CAP = {"write": 64, "read": 32}
OK = "EVIDENCE_RESOLVED"
TYPED = {"PUBLICATION_LAG", "PUBLICATION_AHEAD", "FRONTIER_CHANGED_DURING_READ"}
FILL = "fictional-nonoperative-telemetry"
PUB_PERIOD = .5
# Frozen independently of selection by rindex in the publisher.
PROOF = {
    "r1": ("stored_count","北库 8 箱",59,71,"51b86e532cb63e8cde0ad73ca87dbded990c4cdf85afd19c185ef2747a5913b6","6cd40ef53ec9c26bbb8c10f1bab1da27c297a78d16dbe86c489bdce922d8188f"),
    "r2": ("stored_count","北库 7 箱",59,71,"7c35263af1b466dee891226433c6ff39ace37f959f9c0e604fb4ca440e6633d8","93634c9ecc2f5453ea819f1ded3f2476f9ee1877fce8be67ef7f5075b169b23f"),
    "s1": ("south_only","南库独立 18 箱",66,85,"74b89d1c939301671c19f015099105b478236b231be580fe8bcc5da8fdd9a960","44c88b6fa90f7bcbf5aee3d9efca70ebd5c64b0e4d74f4fd64828680a117fe1c"),
}


def clk():
    return time.perf_counter_ns()


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def need(ok, reason):
    if not ok:
        raise ValueError(reason)


def git(*args):
    return subprocess.check_output(["git", *args], cwd=ROOT, text=True).strip()


def report(path, data):
    temp = path.with_name(path.name + ".next")
    temp.write_bytes(wire(data) + b"\n")
    temp.replace(path)


def connect(path):
    return sqlite3.connect(path.as_uri() + "?mode=ro", uri=True, isolation_level=None, timeout=.25)


def head(conn):
    n, h = conn.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()
    return [n, h]


def plan(seed, smoke):
    """Due within the fixed interval, FIFO in each queue, independent of completions."""
    rng = random.Random(seed)
    steady, burst = (5, 2) if smoke else (30, 10)
    items = []
    for scope in ("A", "B"):
        for kind in ("write", "read"):
            i = 0
            for sec in range(steady + burst):
                rates = {"A": {"write": (12,24), "read": (6,12)}, "B": {"write": (3,3), "read": (3,3)}}
                rate = rates[scope][kind][sec >= steady]
                for j in range(rate):
                    i += 1
                    due = int(NS * (sec + (j + rng.uniform(.14,.36)) / rate))
                    correction = scope == "A" and kind == "write" and sec == (2 if smoke else 11) and j == 0
                    sid = "occ/r2" if correction else f"fixture/{seed}/{scope}/{kind}/{i:04}"
                    signal = rng.randrange(100000, 999999)
                    items.append({"id": sid, "scope": scope, "kind": kind, "due": due,
                                  "rev": "r2" if correction else None, "signal": signal})
    return sorted(items, key=lambda x: (x["due"], x["id"]))


class Rig:
    """One scoped writer connection, separate read-only observer/publisher connections."""
    def __init__(self, root, book, old):
        self.f = old["Fixture"](root, book)
        self.old = old
        self.initial = self.f.initial
        self.f.verify_publication(self.initial)
        self.pubs = [{"manifest": self.initial, "switch_begin": clk(), "switch_end": clk(), "independent_pin": True}]
        self.queues = {k: asyncio.Queue(cap) for k,cap in CAP.items()}
        self.maxima = {k: 0 for k in CAP}
        self.receipts = {}
        self.samples = []
        self.sample_count = 0
        self.sample_errors = []
        self.max_backlog = 0
        self.stop = threading.Event()
        self.last_tick = None
        self.publisher_ticks = 0
        self.publisher_noops = 0
        self.hold_ticks = 0
        self.worker_errors = []
        self.correction = None

    def writer_payload(self, row):
        if row["rev"]:
            return self.old["REC_KIND"], self.f.key, self.old["body"](row["rev"])
        return FILL, "fictional monitoring event", f"Synthetic sensor {row['signal']} / 測試\r\n"

    def write(self, row):
        kind, title, body = self.writer_payload(row)
        row["add_begin"] = clk()
        self.f.writer.add(row["id"], self.old["STAMP"], kind, self.f.scope, title, body)
        row["add_end"] = clk()
        start = clk()
        with closing(connect(self.f.writer_path)) as conn:
            fields = conn.execute("SELECT n,hash,kind,origin,title,body FROM log WHERE id=?", (row["id"],)).fetchone()
        row["readback_end"] = clk()
        need(fields is not None and fields[2:] == (kind,self.f.scope,title,body), "independent row readback differs")
        row.update(commit=list(fields[:2]), independent_readback_ns=row["readback_end"]-start)
        if row["rev"]:
            self.correction = row

    def watch(self):
        """One independent read-only sampling loop. Repeated unchanged states are compressed."""
        with closing(connect(self.f.writer_path)) as conn:
            while not self.stop.is_set():
                t0 = clk()
                try:
                    sampled = head(conn)
                    active = json.loads(self.f.pointer.read_bytes())
                    again = head(conn)
                    t1 = clk()
                    state = [sampled, [active["through"],active["source_head"],active["export_sha256"]], again]
                    backlog = sampled[0] - active["through"]
                    if sampled == again:
                        self.max_backlog = max(backlog, self.max_backlog)
                    self.sample_count += 1
                    if self.samples and self.samples[-1]["state"] == state:
                        self.samples[-1]["last"] = [t0,t1]
                        self.samples[-1]["count"] += 1
                    else:
                        self.samples.append({"first":[t0,t1], "last":[t0,t1], "count":1, "state":state})
                except (OSError, sqlite3.Error, ValueError) as e:
                    self.sample_errors.append(str(e))
                self.stop.wait(.004)

    def publish(self):
        from orderguard_memory.store import Memory
        started = clk()
        with closing(connect(self.f.writer_path)) as conn:
            conn.execute("PRAGMA query_only=ON")
            conn.execute("BEGIN")
            n, h = head(conn)
            sampled_at = clk()
            if n == self.pubs[-1]["manifest"]["through"]:
                return False
            need(Memory(db=conn).verify(), "stock writer verification failed during publish")
            records = conn.execute("SELECT n,id,title,body FROM log WHERE kind=? ORDER BY n",
                                   (self.old["REC_KIND"],)).fetchall()
        verified = clk()
        need(0 < len(records) <= 12, "material catalog cap")
        export = self.f.root / f"scope-prefix-{n:04}.sqlite"
        need(not export.exists(), "duplicate export generation")
        rows = []
        with closing(Memory(export).db) as db:
            projected = Memory(db=db)
            for seq, sid, key, text in records:
                rev = sid.rsplit("/",1)[-1]
                raw = text.encode()
                fragment = self.old["WORDS"][rev].encode()
                lo = raw.rindex(fragment)
                pointer = {"source_id": sid, "source_sha256": sha(raw), "start": lo, "end": lo+len(fragment),
                           "span_sha256": sha(fragment)}
                rows.append({"key": key, "revision": rev, "known_from": seq, "previous": "r1" if rev=="r2" else None,
                             "valid_from":1,"valid_until":20,"deps":[],"pointer":pointer})
                projected.add(sid,self.old["STAMP"],self.old["SOURCE_KIND"],self.f.scope,key,text)
            cat_id = self.old["CAT"]
            cat = wire({"schema":"orderguard.memory.pinned-catalog/v1","scope":self.f.scope,
                        "through_cut":n,"revisions":rows})
            projected.add(cat_id,self.old["STAMP"],self.old["CAT_KIND"],self.f.scope,"fixture catalog",cat.decode())
            need(projected.verify(), "stock closed export verification failed")
        with export.open("rb") as file:
            os.fsync(file.fileno())
            pin = sha(file.read())
        manifest = {"schema":"orderguard.memory.publication/v1","scope":self.f.scope,"stream":self.f.stream,
                    "through":n,"source_head":h,"export":export.name,"export_sha256":pin,
                    "catalog_id":cat_id,"catalog_sha256":sha(cat)}
        pending = self.f.root / ".active.next"
        with pending.open("wb") as file:
            file.write(wire(manifest))
            file.flush()
            os.fsync(file.fileno())
        staged = clk()
        os.replace(pending, self.f.pointer)
        switched = clk()
        fd = os.open(self.f.root,os.O_RDONLY|os.O_DIRECTORY)
        try:
            os.fsync(fd)
        finally:
            os.close(fd)
        flushed = clk()
        self.f.verify_publication(manifest)
        self.pubs.append({"manifest":manifest,"source_sample_ns":sampled_at-started,"writer_verify_ns":verified-sampled_at,
                          "build_stage_ns":staged-verified,"switch_begin":staged,"switch_end":switched,
                          "switch_fsync_ns":flushed-staged,"independent_pin_verify_ns":clk()-flushed,"independent_pin":True})
        return True

    async def publisher(self, start, end, hold):
        # Anchored cadence; skips missed slots, never spins or catches up by replaying ticks.
        # B samples just before one of its steady read slots, without changing its offer schedule.
        offset = .013 if hold else .302
        loop = asyncio.get_running_loop()
        i = 0
        while True:
            due = start + int((offset+i*PUB_PERIOD)*NS)
            if due >= end:
                return
            await asyncio.sleep(max(0, (due-clk())/NS))
            now = clk()
            if now >= end:
                return
            i += max(1, math.floor((now-due)/(PUB_PERIOD*NS))+1)
            self.publisher_ticks += 1
            if hold and hold[0] <= now < hold[1]:
                self.hold_ticks += 1
                continue
            if not await loop.run_in_executor(None, self.publish):
                self.publisher_noops += 1

    async def rpc(self, client, row, tool=None, key=None):
        row["rpc_begin"] = clk()
        args = {"claim_key": key or self.f.key, "valid_at": self.old["TICK"]}
        if tool == self.old["ARCHIVE"]:
            args.update(earlier_known_cut=1,later_known_cut=2)
        reply = await client.call_tool(tool or self.old["TOOL"],args)
        row["rpc_return"] = clk()
        need(not reply.isError and len(reply.content)==1 and reply.content[0].type=="text", "actual MCP error")
        raw = reply.content[0].text.encode()
        payload = json.loads(raw)
        need(payload == reply.structuredContent,"stdio text/structured mismatch")
        row.update(status=payload["status"] if "status" in payload else "ARCHIVE_COMPARISON",
                   response=payload, wire_sha256=sha(raw), wire_bytes=len(raw))

    async def worker(self, kind, client):
        q = self.queues[kind]
        while True:
            row = await q.get()
            try:
                row["started"] = clk()
                if kind=="write":
                    await asyncio.to_thread(self.write,row)
                else:
                    await self.rpc(client,row)
            except Exception as e:
                row["error"] = f"{type(e).__name__}: {e}"
                self.worker_errors.append([row["id"],row["error"]])
            finally:
                row["completed"] = clk()
                q.task_done()

    def enqueue(self, row):
        row["offered"] = clk()
        self.receipts[row["id"]] = row
        q = self.queues[row["kind"]]
        try:
            q.put_nowait(row)
        except asyncio.QueueFull:
            row["rejected"] = "queue_full"
        else:
            row["admitted"] = clk()
            self.maxima[row["kind"]] = max(self.maxima[row["kind"]], q.qsize())

    def final_native(self):
        with closing(connect(self.f.writer_path)) as conn:
            need(conn.execute("PRAGMA journal_mode").fetchone()==("wal",),"writer is not WAL")
            native=conn.execute("SELECT id,n,seen_at,kind,origin,title,body,hash FROM log ORDER BY n").fetchall()
        prev = ""
        result = {}
        for index,(ident,n,at,kind,scope,title,text,hash_) in enumerate(native,1):
            prev = sha(json.dumps((prev,n,ident,at,kind,scope,title,text),ensure_ascii=False).encode())
            need(index==n and scope==self.f.scope and prev==hash_,"independent real WAL hash chain mismatch")
            result[ident]=(n,hash_,kind,title,text)
        return result


def timing(samples):
    s = sorted(samples)
    if not s:
        return {"n": 0}
    return {"n":len(s),"median_ms":round(statistics.median(s)/1e6,4),
            "p95_ms":round(s[math.ceil(.95*len(s))-1]/1e6,4),"max_ms":round(s[-1]/1e6,4)}


def account(items, got, native, payload):
    """Reconcile due-time IDs and payloads against receipts and independent committed rows."""
    expected = {i["id"]:i for i in items}
    need(len(expected)==len(items) and set(expected)==set(got),"missing, extra or duplicate offer ID")
    admitted = set()
    for key, scheduled in expected.items():
        row = got[key]
        need(all(row.get(k)==v for k,v in scheduled.items()) and "offered" in row and
             row["offered"]>=scheduled["due"],"wrong offer identity/input/timing")
        if "rejected" in row:
            need(row["rejected"]=="queue_full" and not ({"admitted","started","completed","commit","response"} & row.keys()),
                 "impossible rejected receipt")
            continue
        admitted.add(key)
        need(row["offered"]<=row["admitted"]<=row["started"]<=row["completed"],"unreconciled stage order")
        if scheduled["kind"]=="write":
            committed = native[key]
            need(row["started"]<=row["add_begin"]<=row["add_end"]<=row["readback_end"]<=row["completed"] and
                 row["commit"]==list(committed[:2]) and payload(scheduled)==committed[2:],
                 "false WAL receipt")
        else:
            need(row["started"]<=row["rpc_begin"]<=row["rpc_return"]<=row["completed"] and
                 "response" in row and "wire_sha256" in row,"missing real MCP receipt")
    need(set(native)=={i for i in admitted if expected[i]["kind"]=="write"} | {"orderguard/writer-enrollment/v1"}
         | ({"occ/r1"} if items[0]["scope"]=="A" else {"occ/s1"}),"unexpected native rows")
    return len(admitted)


def expected_proof(rev, native):
    key,quote,lo,hi,h,span = PROOF[rev]
    sid = "occ/"+rev
    seq,_,_,title,text = native[sid]
    raw = text.encode()
    need(title==key and sha(raw)==h and sha(raw[lo:hi])==span and raw[lo:hi]==quote.encode() and
         raw.find(quote.encode())==0 and raw.rfind(quote.encode())==lo,"independent UTF-8 oracle mismatch")
    return {"key":key,"revision":rev,"known_from":seq,"valid_from":1,"valid_until":20,"dependencies":[],
            "source_field":"body","encoding":"UTF-8","source_id":sid,"source_sha256":h,
            "start":lo,"end":hi,"span_sha256":span,"quote":quote}


def expect_bundle(bundle, scope, n, rev, native):
    need(bundle["scope"]==scope and bundle["known_cut"]==n and bundle["valid_at"]==19 and
         bundle["status"]==OK and bundle["authorizes_action"] is False and
         bundle["proofs"]==[expected_proof(rev,native)],"altered exact proof or compatible cut")


def intersects(start, end, *windows):
    return max(start,*(w[0] for w in windows)) <= min(end,*(w[1] for w in windows))


def validate_scope(rig, items, controls, hold, start, end):
    native = rig.final_native()
    admitted = account(items, rig.receipts, native, rig.writer_payload)
    bad = dict(rig.receipts)
    bad.pop(items[0]["id"])
    try:
        account(items,bad,native,rig.writer_payload)
    except ValueError as e:
        need(str(e)=="missing, extra or duplicate offer ID","wrong negative failed")
    else:
        raise ValueError("independent checker accepted a missing receipt")
    need(not rig.sample_errors and not rig.worker_errors, f"native/observer fault: {rig.worker_errors or rig.sample_errors}")
    by_num = {v[0]:v[1] for v in native.values()}
    pubs = {x["manifest"]["through"]:x for x in rig.pubs}
    need(all(p["manifest"]["source_head"]==by_num[n] and p["independent_pin"] for n,p in pubs.items())
         and list(pubs)==sorted(pubs) and next(reversed(pubs))==len(native),"projector not caught up to verified closed prefix")
    need(rig.sample_count and sum(s["count"] for s in rig.samples)==rig.sample_count,"missing sampled timeline")
    sampled_exports = {x["state"][1][0] for x in rig.samples}
    for sample in rig.samples:
        w,p,w2 = sample["state"]
        need(by_num[w[0]]==w[1] and by_num[w2[0]]==w2[1] and w[0]<=w2[0] and p[0]<=w2[0]
             and pubs[p[0]]["manifest"]["source_head"]==p[1] and pubs[p[0]]["manifest"]["export_sha256"]==p[2],
             "independent observation did not reconcile to a committed/closed state")
    commits = {r["commit"][0]:(r["add_begin"],r["add_end"]) for r in rig.receipts.values() if "commit" in r}
    infinity = 2**63-1
    w_bounds = {n: (commits.get(n,(0,0))[1],commits.get(n+1,(infinity,infinity))[0]) for n in range(2,len(native)+1)}
    w_maybe = {n: (commits.get(n,(0,0))[0],commits.get(n+1,(infinity,infinity))[1]) for n in w_bounds}
    pub_list = list(pubs)
    pub_transitions = [(p["switch_begin"],p["switch_end"]) for p in pubs.values()]
    p_bounds = {n:(pub_transitions[i][1], pub_transitions[i+1][0] if i+1<len(pub_list) else infinity)
                for i,n in enumerate(pub_list)}
    p_maybe = {n:(pub_transitions[i][0],pub_transitions[i+1][1] if i+1<len(pub_list) else infinity)
               for i,n in enumerate(pub_list)}
    checked = []
    correction_cut = native["occ/r2"][0] if "occ/r2" in native else None
    if hold:
        need(correction_cut is not None and hold[0] <= rig.correction["add_begin"] <= rig.correction["add_end"] < hold[1]
             and all(not intersects(*hold,tr) for tr in pub_transitions[1:]),"not a bracketed real A publication hold")
        held_samples = [s for s in rig.samples if rig.correction["add_end"]<=s["first"][0]
                        and s["last"][1]<hold[1] and s["state"][0]==s["state"][2]]
        need(held_samples and len({tuple(s["state"][1]) for s in held_samples})==1 and
             all(s["state"][0][0]>=correction_cut>s["state"][1][0] for s in held_samples),
             "independent sampling did not witness old manifest and advanced committed head during hold")
    else:
        held_samples = []
    foreign_rev = "s1" if hold else "r1"
    foreign_word = rig.old["WORDS"][foreign_rev]

    for row in chain((r for r in rig.receipts.values() if "response" in r), controls):
        response = row["response"]
        digest = sha(wire(response))
        row["canonical_sha256"] = digest
        lo, hi = row["rpc_begin"], row["rpc_return"]
        label = row.get("label")
        need(response["authorizes_action"] is False,"action authority")
        if label=="archive":
            earlier, later = response["earlier"],response["later"]
            need(earlier["status"]=="NOT_YET_KNOWN" and earlier["proofs"]==[] and later["snapshot_sha256"]==rig.initial["export_sha256"] and
                 later["catalog_sha256"]==rig.initial["catalog_sha256"],"archive input/cut drift")
            expect_bundle(later,rig.f.scope,2,"r1",native)
            row["matched_by"] = "frozen_archived_export"
            continue
        need(response["scope"]==rig.f.scope and response["stream"]==rig.f.stream,"scope or stream leaked")
        n = response["sampled_writer_frontier"]["sequence"]
        need(response["sampled_writer_frontier"]["head_sha256"]==by_num[n] and
             intersects(lo,hi,w_maybe[n]),"reported frontier does not fit committed invocation interval")
        status = response["status"]
        if status in (OK,"MISSING_EVIDENCE"):
            need(n in pubs and intersects(lo,hi,w_bounds[n],p_bounds[n]),
                 "no independently bracketed compatible committed+published pair")
            row["matched_by"] = "compatible_stable_source_and_publication"
            if label=="foreign":
                need(status=="MISSING_EVIDENCE" and response["evidence"] is None,"foreign proof not withheld")
            else:
                need(status==OK,"missing expected current evidence")
                rev = ("r2" if n>=correction_cut else "r1") if correction_cut else "s1"
                bundle = response["evidence"]
                manifest = pubs[n]["manifest"]
                need(bundle["snapshot_sha256"]==manifest["export_sha256"] and bundle["catalog_sha256"]==manifest["catalog_sha256"],
                     "returned proof not bound to witnessed immutable pins")
                expect_bundle(bundle,rig.f.scope,n,rev,native)
                row["proof_revision"] = rev
                row["proof_source_sha256"] = bundle["proofs"][0]["source_sha256"]
        else:
            need(label is None and status in TYPED and response["evidence"] is None,"non-typed gap or stale/partial proof")
            if status=="PUBLICATION_LAG":
                need(any(p<n and intersects(lo,hi,p_maybe[p]) for p in pubs),"no compatible older published state")
            elif status=="PUBLICATION_AHEAD":
                need(any(p>n and intersects(lo,hi,p_maybe[p]) for p in pubs),"no compatible advanced publication race")
            else:
                need(any(intersects(lo,hi,tr) for tr in chain(commits.values(),pub_transitions[1:])),
                     "reported race without a source/pointer transition")
            row["matched_by"] = "compatible_typed_no_proof"
        if status != OK:
            rendered = wire(response)
            need(not any(x.encode() in rendered for x in (foreign_word,PROOF[foreign_rev][4],"occ/"+foreign_rev)) and "proofs" not in response,"unavailable response leaked evidence")
        checked.append(row)
    scheduled_checked = [r for r in checked if not r.get("label")]
    require_control = {c.get("label") for c in controls}
    need({"foreign", "corrected" if hold else "unchanged"} <= require_control,"missing real controls")
    hold_lag = [r for r in scheduled_checked if hold and rig.correction["add_end"] <= r["rpc_begin"] <=
                r["rpc_return"] <= hold[1] and r["status"]=="PUBLICATION_LAG"]
    caught = [r for r in scheduled_checked if hold and r["rpc_begin"]>=hold[1] and r.get("proof_revision")=="r2"]
    phase = {"hold_lag_ids":[r["id"] for r in hold_lag],"post_hold_scheduled_corrected_ids":[r["id"] for r in caught], "held_stable_sample_windows":len(held_samples)}
    if hold:
        need(len(hold_lag)>=3 and sum(c.get("label")=="corrected" and c.get("proof_revision")=="r2" for c in controls)>=3,
             "insufficient A held lag or verified A caught-up reads")
        need(len(caught)>=3,"insufficient corrected proof among scheduled reads after hold")
    return {
        "scheduled":len(items),"admitted":admitted,"rejected":len(items)-admitted,
        "remaining_backlog":{k:q.qsize() for k,q in rig.queues.items()},"max_queue":rig.maxima,
        "native_rows":len(native),"frontier":list(native[next(reversed(native))][:2]),"final_native_minus_published":0,
        "observed_max_native_minus_published":rig.max_backlog,"all_final_hashes_verified":True,
        "samples":rig.sample_count,"sampled_manifest_count":len(sampled_exports),"published_generations":len(pubs),
        "publisher_ticks":rig.publisher_ticks,"publisher_noops":rig.publisher_noops,"held_ticks":rig.hold_ticks,
        "correction_commit":list(native["occ/r2"][:2]) if hold else None,
        "status_counts":dict(Counter(r["status"] for r in scheduled_checked)),
        "negative_checker_rejected_missing_id":items[0]["id"],"phase":phase,
    }


def summarize(rig, start, end):
    bins = {}
    for row in rig.receipts.values():
        kind, complete = row["kind"], row.get("completed")
        stages = {"scheduled":row["due"],"offered":row["offered"],"admitted":row.get("admitted"),
                  "rejected":row["offered"] if row.get("rejected") else None,"started":row.get("started"),
                  "commit_readback":row.get("readback_end"),"actual_mcp_return":row.get("rpc_return"),
                  "completed":complete}
        for stage,t in stages.items():
            if t is not None:
                sec=(t-start)//NS
                label = f"{kind}.{stage}"
                target = bins.setdefault(sec,Counter())
                target[label] += 1
                if stage=="actual_mcp_return":
                    target[f"read.{row.get('status','ERROR')}"] += 1
    performance = {}
    for kind in CAP:
        admitted=[r for r in rig.receipts.values() if r["kind"]==kind and "completed" in r]
        for name,b,a in (("scheduler_lateness","offered","due"),("queue_wait","started","admitted"),
                         ("queue_worker_total","completed","started"),("due_to_completion","completed","due"),
                         ("writer_service","add_end","add_begin"),("commit_readback","independent_readback_ns",None),
                         ("actual_current_rpc","rpc_return","rpc_begin")):
            s = [r[b]-(r[a] if a else 0) for r in admitted if b in r and (a is None or a in r)]
            if s:
                performance[f"{kind}.{name}"]=timing(s)
    for name in ("source_sample_ns","writer_verify_ns","build_stage_ns","switch_fsync_ns","independent_pin_verify_ns"):
        performance[f"publisher.{name}"]=timing([p[name] for p in rig.pubs[1:]])
    performance["independent_sample_pair"]=timing([s["first"][1]-s["first"][0] for s in rig.samples])
    for s in rig.samples:
        w,p,w2=s["state"]
        if w==w2:
            for sec in range((s["first"][0]-start)//NS,(s["last"][1]-start)//NS+1):
                target=bins.setdefault(sec,Counter())
                target["max_observed_native_minus_published"]=max(target["max_observed_native_minus_published"],w[0]-p[0])
    return {"one_second_actual_stage_bins":bins,"timing":performance,"final_drain_bucket_start_s":(end-start)/NS}


def compact(rig, start):
    columns = ("id","kind","due","offered","admitted","rejected","started","add_begin","add_end","readback_end",
               "rpc_begin","rpc_return","completed","commit","status","wire_sha256","wire_bytes","canonical_sha256",
               "proof_revision","proof_source_sha256","matched_by","error")
    clock_fields={"due","offered","admitted","started","add_begin","add_end","readback_end","rpc_begin","rpc_return","completed"}
    rows=[]
    for r in sorted(rig.receipts.values(),key=lambda row:(row["due"],row["id"])):
        fields=[]
        for key in columns:
            value=r.get(key)
            if key in clock_fields and value is not None:
                value-=start
            fields.append(value)
        rows.append(fields)
    seen = [{"first":[x-start for x in s["first"]],"last":[x-start for x in s["last"]],"count":s["count"],
             "state":s["state"]} for s in rig.samples]
    pubs = [p | {k:p[k]-start for k in ("switch_begin","switch_end")} for p in rig.pubs]
    return {"columns":columns,"offer_receipts":rows,"independent_transition_samples":seen,"publication_receipts":pubs}


async def run_seed(root, seed, smoke, old):
    planned = plan(seed,smoke)
    expected_shape = {("A","write"):108,("A","read"):54,("B","write"):21,("B","read"):21} if smoke else {
        ("A","write"):600,("A","read"):300,("B","write"):120,("B","read"):120}
    need(dict(Counter((i["scope"],i["kind"]) for i in planned))==expected_shape and
         len({i["id"] for i in planned})==len(planned),"offered plan shape differs")
    plan_sha = sha(wire(planned))
    scopes = {"A":Rig(root/"north","north",old), "B":Rig(root/"south","south",old)}
    controls = {"A": [],"B":[]}
    output = {"seed":seed,"plan_sha256":plan_sha,"smoke":smoke,"offer_count":len(planned),"scopes":{},"failures":[]}
    async with AsyncExitStack() as stack:
        sessions = {}
        for key,rig in scopes.items():
            client,identity = await stack.enter_async_context(old["actual_session"](rig.f.env()))
            sessions[key]=(client,identity)
        need(len({s[1]["identity"]["pid"] for s in sessions.values()})==2,"not two separate enrolled children")
        start = clk()+int(.1*NS)
        end = start + (7 if smoke else 40)*NS
        hold = [start+int(x*NS) for x in ((1.6,4.5) if smoke else (10,18))]
        for row in planned:
            row["due"]+=start
        scoped_plans={k:[dict(x) for x in planned if x["scope"]==k] for k in scopes}
        watchers = [asyncio.create_task(asyncio.to_thread(r.watch)) for r in scopes.values()]
        workers = [asyncio.create_task(r.worker(kind,sessions[k][0])) for k,r in scopes.items() for kind in CAP]
        publishers = [asyncio.create_task(r.publisher(start,end,hold if k=="A" else None)) for k,r in scopes.items()]
        try:
            for row in planned:
                due = row["due"]
                await asyncio.sleep(max(0,(due-clk())/NS))
                while clk()<due:  # An early timer wake cannot offer before its frozen due.
                    await asyncio.sleep((due-clk())/NS)
                scopes[row["scope"]].enqueue(row)
            await asyncio.sleep(max(0,(end-clk())/NS))
            async with asyncio.timeout(max(.01,(end+12*NS-clk())/NS)):
                await asyncio.gather(*(q.join() for r in scopes.values() for q in r.queues.values()))
                await asyncio.gather(*publishers)
                # One final finite publisher call per scope, after writes are drained.
                await asyncio.gather(*(asyncio.to_thread(r.publish) for r in scopes.values()))

                async def control(key,label,number=0,tool=None,arg=None):
                    row={"label":label,"id":f"control/{key}/{label}/{number}"}
                    controls[key].append(row)
                    await scopes[key].rpc(sessions[key][0],row,tool,arg)

                for i in range(3):
                    await control("A","corrected",i)
                await control("B","unchanged")
                await control("A","archive",tool=old["ARCHIVE"])
                await control("A","foreign",arg=scopes["B"].f.key)
                await control("B","foreign",arg=scopes["A"].f.key)
                need(clk()<=end+12*NS,"drain and control bound exceeded")
        except Exception as e:
            output["failures"].append(f"rig: {type(e).__name__}: {e}")
        finally:
            result_end = clk()
            for r in scopes.values():
                r.stop.set()
            for task in (*workers,*publishers):
                if not task.done():
                    task.cancel()
            await asyncio.gather(*workers,*publishers,*watchers,return_exceptions=True)
        output["drain_and_final_controls_s"]=(result_end-end)/NS
        output["hold_offsets_s"]=[(t-start)/NS for t in hold]
        output["steady_and_burst_seconds"]=[5,2] if smoke else [30,10]
        output["cadence_seconds"]=PUB_PERIOD
        output["actual_child_processes"]={k:s[1] for k,s in sessions.items()}
        try:
            a=scopes["A"]
            b=scopes["B"]
            need(a.correction is not None,"no real correction")
            confirmed_start=a.correction["add_end"]
            confirmed_hold_b=[r for r in b.receipts.values() if r.get("rpc_begin",0)>=confirmed_start and
                              r.get("rpc_return",2**63-1)<=hold[1]]
            b_exact=[r["id"] for r in confirmed_hold_b if r.get("status")==OK]
            output["B_during_A_confirmed_hold"]={"exact_ids":b_exact,"status_counts":{
                k:v for k,v in Counter(r.get("status","ERROR") for r in confirmed_hold_b).items()}}
            need(len(b_exact)>=(1 if smoke else 3),"insufficient independent exact B reads during A confirmed hold")
        except Exception as e:
            output["failures"].append(f"overlap: {type(e).__name__}: {e}")
        for key,rig in scopes.items():
            info=output["scopes"][key]={"run":summarize(rig,start,end),
                                      "controls":controls[key],"worker_errors":rig.worker_errors}
            try:
                info["validation"]=validate_scope(rig,scoped_plans[key],controls[key],hold if key=="A" else None,start,end)
            except Exception as e:
                output["failures"].append(f"validate {key}: {type(e).__name__}: {e}")
            # Capture compact receipts after oracle classification; keep exact raw payloads on failures
            # and a bounded witness of each observed status/edition in successful runs.
            info["timeline"]=compact(rig,start)
            witness={}
            for r in rig.receipts.values():
                if "response" in r:
                    label=r.get("status","error")+"/"+r.get("proof_revision","none")
                    witness.setdefault(label,{"id":r["id"],"raw_canonical":r["response"],"wire_sha256":r["wire_sha256"]})
            info["response_witnesses"]=witness
            if output["failures"]:
                info["unclassified_responses"]={r["id"]:r["response"] for r in rig.receipts.values()
                                                if "response" in r and "matched_by" not in r}
            for r in info["controls"]:
                for k in ("rpc_begin","rpc_return"):
                    if k in r:
                        r[k] -= start
            rig.f.writer.db.close()
        output["drain_catchup_and_validation_s"]=(clk()-end)/NS
        if not 0<=output["drain_catchup_and_validation_s"]<=12:
            output["failures"].append("12-second drain, catch-up and validation bound failed")
    return output


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--report",type=Path,required=True)
    parser.add_argument("--smoke",action="store_true")
    parser.add_argument("--seed",type=int,choices=SEEDS,help=argparse.SUPPRESS)
    args=parser.parse_args()
    for path,digest in PINS.items():
        need(sha(path.read_bytes())==digest,f"frozen input changed: {path.parent.name}/{path.name}")
    product=("python/orderguard_memory","python/orderguard_mcp")
    need(subprocess.run(["git","diff","--quiet",BASE,"--",*product],cwd=ROOT).returncode==0
         and not git("ls-files","--others","--exclude-standard","--",*product),"stock product tree changed")
    if args.seed is not None:
        timer=clk()
        try:
            with tempfile.TemporaryDirectory(prefix=f"og-mixed-{args.seed}-") as tmp:
                root=Path(tmp)
                old=runpy.run_path(str(HERE.parent/"w1_scoped_mcp_reuse/probe.py"))
                fence=runpy.run_path(str(HERE.parent/"w1_dense_history_mcp/probe.py"))
                fence["restrict_env"](root)
                isolation=fence["offline"]()
                result=asyncio.run(asyncio.wait_for(run_seed(root,args.seed,args.smoke,old),timeout=76))
                result["offline"]=isolation
        except Exception as e:
            result={"seed":args.seed,"smoke":args.smoke,"failures":[f"seed rig: {type(e).__name__}: {e}"]}
        result["wall_s_before_report"]=(clk()-timer)/NS
        report(args.report,result)
        return int(bool(result["failures"]))
    result={"schema":"orderguard.path1.mixed-real-memory-calibration/v1","design_commit":DESIGN,
            "product_base":BASE,"checkout":git("rev-parse","HEAD"),"pins":{str(p.relative_to(ROOT)):h for p,h in PINS.items()},
            "product_trees":{p:git("rev-parse",f"{BASE}:{p}") for p in product},"runs":[],
            "environment":{"python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,"mcp":importlib.metadata.version("mcp"),
                           "pydantic":importlib.metadata.version("pydantic"),"cpus":os.cpu_count(),"platform":os.uname().sysname},
            "smoke":args.smoke,"slo_claim":False,"product_defaults_changed":False}
    seeds=SEEDS[:1] if args.smoke else SEEDS
    with tempfile.TemporaryDirectory(prefix="og-mixed-results-") as tmp:
        for seed in seeds:
            target=Path(tmp)/f"{seed}.json"
            cmd=[sys.executable,"-B",__file__,"--report",str(target),"--seed",str(seed)]
            t=clk()
            try:
                proc=subprocess.run(cmd+(["--smoke"] if args.smoke else []),cwd=ROOT,timeout=89,check=False)
                r=json.loads(target.read_bytes()) if target.exists() else {"seed":seed,"failures":[f"no seed receipt: {proc.returncode}"]}
                r["exit_code"]=proc.returncode
            except subprocess.TimeoutExpired:
                r={"seed":seed,"failures":["89-second per-seed hard watchdog"]}
            r["wall_s_including_seed_process"]=(clk()-t)/NS
            result["runs"].append(r)
            print(f"seed={seed} offers={r.get('offer_count')} failures={r['failures']} wall_s={r['wall_s_including_seed_process']:.3f}",flush=True)
            result["status"]=("FAIL" if any(x["failures"] for x in result["runs"]) else
                              "SMOKE_PASS" if args.smoke else "PASS" if len(result["runs"])==len(seeds) else "IN_PROGRESS")
            report(args.report,result)
    return int(result["status"]=="FAIL")


if __name__=="__main__":
    raise SystemExit(main())
