"""Stream all rows through two independent SHA states and the raw oracle; never materialize the 181-day tape."""
import hashlib,itertools,json,sys
from collections import Counter
from audit import checks
from campaign import SEEDS,codec,stream

def run(seed):
    stats={}
    def measured(variant):
        h=hashlib.sha256();counts=Counter();size=0
        for row in stream(seed,variant,181,500):
            blob=codec(row);h.update(blob);size+=len(blob);counts[row["kind"]]+=1
            yield row
        stats[variant]=dict(sha256=h.hexdigest(),bytes=size,kinds=dict(sorted(counts.items())),rows=sum(counts.values()))
    diffs=[]
    def zipper():
        for i,(a,b) in enumerate(itertools.zip_longest(measured("correction"),measured("control")),1):
            if not a or not b:raise ValueError("variant length mismatch")
            if a!=b:diffs.append([i,a["source_id"],b["source_id"]])
            yield a,b
    # Retain only independently pruned, relevant raw rows for historical expectations.
    tiny=[[],[]]
    for pair in zipper():
        for idx,r in enumerate(pair):
            if not r["source_id"].startswith("bg-"):tiny[idx].append(dict(r,fixture_seq=len(tiny[idx])+1))
    sig=list(zip(("correction","control"),tiny))
    for variant,lst in sig:
        a=checks(lst,variant);stats[variant]["independent_script_read_count"]=len(a["checks"])
        stats[variant]["independent_script_reads_passed"]=a["passed"]
    success=(len(diffs)==1 and diffs[0][1:]==["ticket-50","ticket-50"] and all(st["rows"]==90544 and st["independent_script_reads_passed"] for st in stats.values()))
    return dict(seed=seed,variants=stats,unequal_rows=diffs,passed=success,scope="full generator/identical background and script-read oracle; candidate throughput not measured")
if __name__=="__main__":
    r=[run(seed) for seed in SEEDS];print(json.dumps(r,indent=2,sort_keys=True));sys.exit(0 if all(x["passed"] for x in r) else 1)
