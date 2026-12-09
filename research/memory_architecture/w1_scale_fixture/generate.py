"""Offline synthetic trace writer: no production imports, subprocesses, network or keys."""
import argparse, hashlib, json, platform
from datetime import datetime, timedelta, timezone
from pathlib import Path

HERE = Path(__file__).resolve().parent
SEEDS = tuple("og-memory-cert-v1/" + c for c in "ABC")
EPOCH = datetime(2027, 1, 1, tzinfo=timezone.utc)

def stamp(day, hour=0, minute=0, sec=0):
    return (EPOCH+timedelta(days=day,hours=hour,minutes=minute,seconds=sec)).strftime("%Y-%m-%dT%H:%M:%SZ")

def wire(obj):
    return (json.dumps(obj,sort_keys=True,separators=(",",":"),ensure_ascii=False)+"\n").encode()

def sha(blob): return hashlib.sha256(blob).hexdigest()

def timeline(seed,twin=False,slots=1):
    staged=[]
    def emit(at,t,k,eid,role,**data):
        staged.append(dict(tenant=t,book="A",kind=k,source_role=role,source_id=eid,
                           published_at=at,observed_at=at,commit_at=at,data=data))
    for tenant,start,val,new in (("T00",700,25,15),("T01",100,91,81)):
        emit(stamp(0,9),tenant,"opening","OPEN","paper_ledger",instrument="FICT-A01",units=start,mark_cents=10000,cap_cents=10000000)
        for d in range(79):
            for j in range(slots):
                key=f"{seed}|{tenant}|A|{d}|{j}|content".encode()
                marker=int.from_bytes(hashlib.sha256(key).digest()[:8],"big")%1000003
                emit(stamp(d,sec=1+172*j),tenant,"noise",f"BG-{d:03d}-{j:02d}","synthetic_feed",marker=marker)
        def param(at,revision,value):
            emit(at,tenant,"reference","REF-1","market_reference",revision=revision,value=value,effective_from=stamp(45),effective_until=stamp(60))
        param(stamp(45,8),1,val)
        emit(stamp(48,8),tenant,"report_issued","RPT-1","paper_reporter",observed_value=val,cited_source="REF-1",cited_revision=1)
        emit(stamp(48,9),tenant,"report_delivered","RPT-1","paper_dispatch")
        if not twin or tenant!="T00":
            param(stamp(50,12),2,new)
            staged[-1]["commit_at"]=stamp(50,12,0,1)
        def proposal(at,n):
            emit(at,tenant,"proposal","P-"+n,"paper_agent",order_id=n,units=90,instrument="FICT-A01",actor="agent-"+n[1:])
        for n in ("O1","O2","O3","O4"): proposal(stamp(78,10),n)
        def partial(at):
            emit(at,tenant,"partial","FILL-1","simulated_receiver",order_id="O1",units=40)
        partial(stamp(78,10,1))
        emit(stamp(78,10,2),tenant,"cancel_request","CXL-REQ-2","paper_agent",order_id="O2")
        partial(stamp(78,10,2,30))
        staged[-1]["published_at"]=stamp(78,10,1)
        proposal(stamp(78,10,2,45),"O5")
        emit(stamp(78,10,3),tenant,"cancel_terminal","CXL-2","simulated_receiver",order_id="O2")
        proposal(stamp(78,10,4),"O6")
    # Same upstream bytes in a separate book. Not an agent/account overlap permission.
    emit(stamp(45,8),"T00","reference","REF-1","market_reference",revision=1,value=25,effective_from=stamp(45),effective_until=stamp(60))
    staged[-1]["book"]="B"
    ordered=sorted(staged,key=lambda r:r["commit_at"])
    for n,row in enumerate(ordered,1): row["fixture_seq"]=n
    return ordered

def generate(out,seed,twin=False,slots=1):
    if seed not in SEEDS or not 0<=slots<=16: raise ValueError("A/B/C and 0-16 slots supported")
    out=Path(out);out.mkdir(parents=True,exist_ok=True)
    rows=timeline(seed,twin,slots);stream=b"".join(wire(r) for r in rows);exp=(HERE/"oracle.json").read_bytes()
    (out/"timeline.jsonl").write_bytes(stream);(out/"expected.json").write_bytes(exp)
    manifest={"schema":"orderguard.w1.paper_fixture.v1","lane":"pilot-fixture-only","seed":seed,
              "sampled_slots_per_tenant_day":slots,"sampled_days":79,"variant":"no-correction" if twin else "correction",
              "tenants":["T00","T01"],"books":{"T00":["A","B(single evidence-only)"],"T01":["A"]},
              "instrument":"FICT-A01","rows":len(rows),"noise_rows":sum(r["kind"]=="noise" for r in rows),
              "sha256":{"timeline.jsonl":sha(stream),"expected.json":sha(exp)},"generator_sha256":sha(Path(__file__).read_bytes()),
              "python":platform.python_version(),"noise":"first eight SHA256 bytes of seed|tenant|A|day|slot|content, big-endian integer modulo 1000003",
              "ordering":"UTC commit, then insertion ordinal; fixture_seq is the unique simulated commit watermark.",
              "boundaries":"Synthetic offline facts only; roles are labels, not authentication; no actual Memory, provider, real account, exchange, credentials, keys, or external effects.",
              "replay_start":rows[0]["commit_at"],"replay_end":rows[-1]["commit_at"]}
    (out/"fixture-manifest.json").write_bytes(wire(manifest));return manifest

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("out",type=Path)
    p.add_argument("--seed",choices=SEEDS,default=SEEDS[0]);p.add_argument("--twin",action="store_true");p.add_argument("--slots",type=int,default=1)
    a=p.parse_args();print(json.dumps(generate(a.out,a.seed,a.twin,a.slots),sort_keys=True))
