"""Second counterfactual supplement driven via candidate CLI (no imports of candidate)."""
import argparse,json,subprocess,sys,hashlib
from pathlib import Path
HERE=Path(__file__).resolve().parent; BASE=1810000000000
def build():
    rows=[]
    def i(b,op,**kw):rows.append(dict(v="og-sim-v0",seq=len(rows)+1,tenant="T00",book=b,op=op,**kw))
    for b in "AB":
        i(b,"begin",cap_cents=10000000,position_cents=0)
        i(b,"event",id="mandate",kind="authority",active=True)
        i(b,"event",id="q0",kind="quote",price_cents=10000,asof_ms=BASE,max_age_ms=30000)
    i("A","decision",request_id="PRE",units=50,now_ms=BASE)
    i("A","event",kind="authority",id="revoke",active=False)
    i("A","decision",request_id="AFTER-STALEREAD",units=50,now_ms=BASE+1000,read_cut=7)
    i("A","decision",request_id="AFTER-REVOKE",units=50,now_ms=BASE+1000)
    i("B","decision",request_id="AFTER-REVOKE",units=10,now_ms=BASE+1000)
    i("A","event",kind="authority",id="reactivate",active=True)
    i("A","decision",request_id="RESTORED",units=50,now_ms=BASE+30000)
    i("A","decision",request_id="STALE",units=50,now_ms=BASE+30001)
    i("A","event",kind="quote",id="q1",price_cents=10000,asof_ms=BASE+31000,max_age_ms=30000)
    i("A","decision",request_id="FRESH",units=50,now_ms=BASE+31000)
    i("A","end");i("B","end")
    return rows
def run(rows,candidate):
    wire="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
    p=subprocess.run([sys.executable,"-B",str(candidate)],input=wire,stdout=subprocess.PIPE,stderr=subprocess.PIPE,check=True,timeout=15)
    out=[json.loads(x) for x in p.stdout.splitlines()]
    correlated=[(x["seq"],x["op"],x["tenant"],x["book"]) for x in rows]==[(x["seq"],x["op"],x["tenant"],x["book"]) for x in out]
    results=[[x["tenant"],x["book"],s["request_id"],x["verdict"],x["reserved_cents"]] for s,x in zip(rows,out) if x["op"]=="decision"]
    return dict(sha256_input=hashlib.sha256(wire).hexdigest(),sha256_output=hashlib.sha256(p.stdout).hexdigest(),correlated=correlated,decisions=results)
def main():
    p=argparse.ArgumentParser();p.add_argument("candidate",type=Path);candidate=p.parse_args().candidate.resolve()
    spec=json.loads((HERE/"authority_probes_spec.json").read_text());rows=build();res=run(rows,candidate)
    pair=[]
    for delta in [30000,30001]:
        tape=rows[:3]+[dict(v="og-sim-v0",seq=4,op="decision",tenant="T00",book="A",request_id="PRICE-AGE",units=50,now_ms=BASE+delta),
                           dict(v="og-sim-v0",seq=5,op="end",tenant="T00",book="A")]
        pair.append(run(tape,candidate))
    ok=res["correlated"] and res["decisions"]==spec["expected"] and all(x["correlated"] for x in pair) and [r["decisions"][0][3] for r in pair]==[spec["fresh_pair"][x] for x in ["control","variant"]]
    print(json.dumps(dict(full=res,single_ms_twins=pair,passed=ok),indent=2));return 0 if ok else 1
if __name__=="__main__":raise SystemExit(main())
