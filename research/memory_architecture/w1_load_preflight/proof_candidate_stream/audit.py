"""Audit captured CLI responses using only captured artifacts, no candidate/probe imports."""
import base64, hashlib, json, math, sys
from pathlib import Path

def wire(x):
    return json.dumps(x,sort_keys=True,separators=(",",":")).encode()
def h(b):
    return hashlib.sha256(b).hexdigest()
def validate(path):
    plan=json.loads((path/"frozen-plan.json").read_text())
    report=json.loads((path/"report.json").read_text())
    findings=[]
    def ck(v,code):
        if not v: findings.append(code)
    ck(h(wire(plan))==report["plan_sha256_canonical_payload"],"plan-hash")
    for ix,trial in enumerate(report["trials"],1):
        obs=json.loads((path/f"observations-{ix}.json").read_text())
        timed=obs["timed"]
        ck(len(timed)==len(plan["timed"])==100,"count")
        ck(h(wire([x["response"] for x in timed]))==trial["result_sha256"],"response-hash")
        ck(h(wire(obs["reopened"]))==trial["reopen_result_sha256"],"reopen-hash")
        ck([x["expect"] for x in plan["reopen"]]==obs["reopened"],"reopen-gold")
        known={}
        scoped=lambda q:(q["scope"]["tenant"],q["scope"]["book"],q["scope"]["role"],q["occ"],q["revision"])
        head=0
        for x,a in zip(plan["preload"]+plan["timed"],[None]*len(plan["preload"])+timed):
            q=x["q"]; resp=(x["expect"] if a is None else a["response"])
            ck(resp==x["expect"],"mismatch:"+x["id"])
            if a is not None:
                k=int(x["id"].split("/")[1])
                ck(a["id"]==x["id"] and a["op"]==q["op"],"id/order")
                ck(a["due_rel_ns"]==k*25_000_000 and a["response_rel_ns"]>=a["offer_rel_ns"]>=a["due_rel_ns"],"timestamps")
            if q["op"] in ("source","put") and resp["ok"]:
                head+=1
                ck(resp["result"]["commit"]==head,"commit-sequence")
            if q["op"]=="source":
                buf=base64.b64decode(q["body_b64"],validate=True)
                known[scoped(q)]=(head,buf)
                ck(h(buf)==resp["result"]["source_digest"],"source-hash")
            if q["op"]=="read" and resp["ok"]:
                result=resp["result"]; ck(result["cut"]==q["cut"],"wrong-cut")
                for leaf in result["cells"].values():
                    sc=q["scope"]
                    c,buf=known[(sc["tenant"],sc["book"],sc["role"],leaf["occ"],leaf["revision"])]
                    ck(c==leaf["source_commit"] and c<leaf["commit"]<=q["cut"]<=head,"visibility")
                    ck(h(buf)==leaf["source_digest"] and buf[leaf["start"]:leaf["end"]]==base64.b64decode(leaf["value_b64"],validate=True),"field-proof")
        ck(head==trial["final_database_mutations"]==36,"final-head")
    return findings
if __name__=="__main__":
    findings=validate(Path(sys.argv[1]))
    print(json.dumps({"findings":findings,"pass":not findings}))
    raise SystemExit(bool(findings))
