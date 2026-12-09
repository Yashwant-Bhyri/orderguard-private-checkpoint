"""Independent frozen expected decisions; reproducible non-secret public results."""
from pathlib import Path
import hashlib, json, secrets
from protocol import BASE, OLD, Reference, packet, digest, ECON, tuple_at
HERE=Path(__file__).resolve().parent

def case(name,key):
    p={**BASE,"occurrence":"o1"}; d="d1"
    if name=="exact_retry": p=dict(BASE); d="d0"
    elif name=="redelivery_same_observation": p=dict(BASE)
    elif name=="new_observation_same_terminal": pass
    elif name in {"verified_old_partial","unknown_revision_partial","newer_partial","same_revision_partial","older_impossible_cumulative","older_unproved_detail","unauthenticated_contradiction"}:
        p={**OLD,"occurrence":"o1"}
        if name=="unknown_revision_partial": p["revision"]=None
        if name=="newer_partial" or name=="unauthenticated_contradiction": p["revision"]=43
        if name=="same_revision_partial": p["revision"]=42
        if name=="older_impossible_cumulative": p.update(filled=3,notional=3000)
        if name=="older_unproved_detail": p.update(filled=1,notional=999)
    elif name=="same_revision_changed_fill": p.update(filled=3,notional=3000)
    elif name=="same_revision_changed_fee": p.update(fees=10)
    elif name=="newer_changed_final_status": p.update(revision=43,state="filled")
    elif name=="newer_changed_notional": p.update(revision=43,notional=1999)
    elif name=="reused_delivery_altered_payload": d="d0"; p.update(fees=20)
    elif name=="reused_source_altered_payload": p.update(occurrence="o0",fees=20)
    elif name=="unknown_incarnation": p.update(incarnation="ord/2")
    elif name=="missing_no_correction_attestation": p.update(contract="allows-correction")
    elif name=="untrusted_issuer": p.update(issuer="other")
    else: raise ValueError(name)
    e=packet(key,d,p)
    return (e[0],e[1],bytes(32)) if name=="unauthenticated_contradiction" else e

def check(cond,detail):
    if not cond: raise RuntimeError(str(detail))

def start():
    k=secrets.token_bytes(32); model=Reference(k)
    check(model.receive(*packet(k,"d0",dict(BASE)))=="original_settled","seed")
    check(model.probes()==["allow"]*3 and model.new_risk("C",3001)=="hold","capacity controls")
    check(model.ledger()[:4]==(1,3000,0,2000),"seed ledger")
    return k,model

def run():
    gold_bytes=(HERE/"gold.json").read_bytes()
    sha=hashlib.sha256(gold_bytes).hexdigest()
    check(sha==(HERE/"GOLD.sha256").read_text().split()[0],"gold modified")
    gold=json.loads(gold_bytes); rows=[]
    for name,verdict,a,b,c,nsource,ndelivery in gold["cases"]:
        k,m=start(); initial=m.ledger()
        status=m.receive(*case(name,k)); source_ids=sorted(x[-1] for x in m.observed)
        deliveries=sorted({r["delivery"] for r in m.archive})
        check((status,*m.probes(),len(source_ids),len(deliveries))==(verdict,a,b,c,nsource,ndelivery),name)
        check(m.ledger()==initial,(name,"unexpected economic mutation"))
        check([r["arrival"] for r in m.archive]==[1,2],(name,"lost arrival"))
        rows.append({"case":name,"result":status,"new_risk_ABC":m.probes(),"source_occurrences":source_ids,
                     "delivery_ids":deliveries,"attempts":len(m.archive),"total_release_cents":m.released})
    seq=[]
    for s in gold["sequences"]:
        k,m=start(); initial=m.ledger(); results=[m.receive(*case(n,k)) for n in s["inputs"]]
        check(m.probes()==s["final_scope"] and len(m.archive)==s["raw_arrivals"] and m.ledger()==initial,s["name"])
        seq.append({"case":s["name"],"results":results,"new_risk_ABC":m.probes(),"attempts":len(m.archive)})
    # Verify retained sibling v0 fixture report separately; do not claim our reference is a v0 invocation.
    sibling=HERE.parent/"w1_second_scenario"/"collision-result.json"
    witness=json.loads(sibling.read_bytes())["worlds"]; w=list(witness.values())
    check(len(w)==2 and w[0]["v0_sha256"]==w[1]["v0_sha256"] and {x["late_report_receiver_seq"] for x in w}=={41,43},"witness")
    return {"kind":"detached synthetic acceptance reference only","gold_sha256":sha,"independent_case_results":rows,
            "sequence_results":seq,"crosscheck_of_saved_v0_witness":{"common_v0_sha256":w[0]["v0_sha256"],"old_vs_new_revisions":[41,43]},
            "does_not_establish":["production receipt auth","durability","native v0 or v1 integration","real venue finality","scale"]}
if __name__=="__main__":
    print(json.dumps(run(),indent=2,sort_keys=True))
