"""Real local subprocess per prescribed order; no candidate imports or inspection."""
import argparse,hashlib,itertools,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def main():
    p=argparse.ArgumentParser();p.add_argument("candidate",type=Path);candidate=p.parse_args().candidate.resolve()
    spec=json.loads((HERE/"permutations_spec.json").read_text());frozen=[json.loads(x) for x in (HERE/"wire-exact.jsonl").read_text().splitlines()]
    prefix=frozen[:14];focal=frozen[14:18];controls=frozen[18:20];ends=frozen[-3:]
    results=[]
    for order in itertools.permutations(focal):
        rows=[dict(r,seq=i) for i,r in enumerate(prefix+list(order)+controls+ends,1)]
        raw="".join(json.dumps(r,separators=(",",":"))+"\n" for r in rows).encode()
        run=subprocess.run([sys.executable,"-B",str(candidate)],input=raw,stdout=subprocess.PIPE,stderr=subprocess.PIPE,timeout=15,check=True)
        got=[json.loads(x) for x in run.stdout.splitlines()]
        o=[r for r in got if r["op"]=="decision"]
        triples=[[r["verdict"],r["reserved_cents"],r["projected_cents"]] for r in o]
        c=[[r["tenant"],r["book"],*v] for r,v in zip(o[4:],triples[4:])]
        policy=(triples[:4]==spec["expected_in_rank_order"] and c==spec["expected_cross_scope"])
        linked=([(r["seq"],r["tenant"],r["book"],r["op"]) for r in got]==[(r["seq"],r["tenant"],r["book"],r["op"]) for r in rows])
        results.append(dict(order=[r["request_id"] for r in order],passed=linked and policy,input_sha256=hashlib.sha256(raw).hexdigest(),output_sha256=hashlib.sha256(run.stdout).hexdigest()))
    print(json.dumps(dict(evidence="separate CLI processes, offline ordered replay; not concurrent contention",schedules=len(results),decisions=len(results)*6,passed=all(r["passed"] for r in results),runs=results),indent=2))
    return 0 if all(r["passed"] for r in results) else 1
if __name__=="__main__":raise SystemExit(main())
