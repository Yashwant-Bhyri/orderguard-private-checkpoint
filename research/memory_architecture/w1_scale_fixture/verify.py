"""A fixture checker, not OrderGuard's candidate runtime. Never imports the writer."""
import argparse, hashlib, json
from pathlib import Path

HERE=Path(__file__).resolve().parent
class Invalid(Exception): pass

def check(condition,message):
    if not condition: raise Invalid(message)

def scoped(rows,t,b,at,seq=None):
    return [r for r in rows if (r["tenant"],r["book"])==(t,b) and r["commit_at"]<=at and (seq is None or r["fixture_seq"]<=seq)]

def temporal(rows,t,b,valid,cut):
    result=[None,None,None,None,False]
    for r in scoped(rows,t,b,cut):
        d=r["data"];k=r["kind"]
        if k=="reference" and r["source_id"]=="REF-1" and d["effective_from"]<=valid<d["effective_until"]:
            result[:2]=[d["value"],d["revision"]]
        if (k,r["source_id"])==("report_issued","RPT-1"):
            check(d["cited_source"]=="REF-1","bad report source");result[2:4]=[d["observed_value"],d["cited_revision"]]
        if (k,r["source_id"])==("report_delivered","RPT-1"): result[4]=True
    return result

def ledger(events):
    units=None;mark=None;cap=None;left={};state={};seen={};last=None;accepted=None
    for r in events:
        d=r["data"];k=r["kind"]
        if k=="opening":
            check(units is None,"duplicate opening");units,mark,cap=d["units"],d["mark_cents"],d["cap_cents"]
        elif k=="proposal":
            oid=d["order_id"];last=oid
            accepted=(units+sum(left.values())+d["units"])*mark<=cap
            if accepted:
                check(oid not in state,"duplicate proposal");left[oid]=d["units"];state[oid]="reserved"
        elif k=="partial":
            oid=d["order_id"];receipt=r["source_id"];n=d["units"]
            if receipt in seen:
                check(seen[receipt]==(oid,n),"inconsistent duplicate");continue
            check(r["source_role"]=="simulated_receiver" and 0<n<=left[oid],"invalid partial")
            seen[receipt]=(oid,n);units+=n;left[oid]-=n
        elif k=="cancel_request":
            oid=d["order_id"];state[oid]="cancel_pending"
        elif k=="cancel_terminal":
            oid=d["order_id"]
            check(r["source_role"]=="simulated_receiver" and state[oid]=="cancel_pending","terminal without earlier request/receiver")
            state[oid]="canceled";left[oid]=0
    held=units*mark;pending=sum(left.values())*mark
    return [held,pending,held+pending,len(seen),state.get("O2","absent"),last,accepted]

def validate_rows(rows):
    roles={"opening":"paper_ledger","reference":"market_reference","report_issued":"paper_reporter","report_delivered":"paper_dispatch",
           "proposal":"paper_agent","partial":"simulated_receiver","cancel_request":"paper_agent","cancel_terminal":"simulated_receiver","noise":"synthetic_feed"}
    prev=""
    for idx,r in enumerate(rows,1):
        check(r["fixture_seq"]==idx,"nonconsecutive watermark")
        check(prev<=r["commit_at"] and r["published_at"]<=r["observed_at"]<=r["commit_at"],"clock/order violation")
        prev=r["commit_at"]
        check((r["tenant"],r["book"]) in (("T00","A"),("T00","B"),("T01","A")),"unplanned scope")
        check(roles.get(r["kind"])==r["source_role"],"unknown/role-inconsistent fixture row; no silent projection")

def audit(rows,oracle,variant):
    validate_rows(rows);checks=[]
    def compare(key,got,want):
        check(got==want,f"{key}: expected {want!r}; got {got!r}");checks.append(key)
    for t,i in (("T00",0),("T01",1)):
        for name,cut,*expect in oracle["cuts"]:
            compare("ledger/"+name+"/"+t,ledger(scoped(rows,t,"A",cut)),expect[i])
        for name,v,c,*expect in oracle["temporal"]:
            want=oracle["twin_overrides"].get(name+":"+t,expect[i]) if variant=="no-correction" else expect[i]
            compare("temporal/"+name+"/"+t,temporal(rows,t,"A",v,c),want)
        tie=scoped(rows,t,"A",oracle["cuts"][1][1])
        props=[r for r in tie if r["kind"]=="proposal"]
        compare("tie/order/"+t,[r["data"]["order_id"] for r in props],oracle["proposal_tie_pilot"]["order"])
        compare("tie/commit_prefix/"+t,[ledger(scoped(rows,t,"A",r["commit_at"],r["fixture_seq"]))[-1] for r in props],oracle["proposal_tie_pilot"][t])
    for name,t,b,v,c,want in oracle["scope_controls"]:
        compare("scope/"+name,temporal(rows,t,b,v,c),want)
    # State equivalence cannot distinguish a genuinely idempotent retry from no retry at all.
    # Independently require the planted opportunities for failure, not just end-state answers.
    all_partials=[r for r in rows if r["kind"]=="partial"]
    compare("coverage/exact_partial_scopes",sorted((r["tenant"],r["book"]) for r in all_partials),
            [("T00","A"),("T00","A"),("T01","A"),("T01","A")])
    for t in ("T00","T01"):
        deliveries=[r for r in all_partials if (r["tenant"],r["book"])==(t,"A")]
        first,second=deliveries
        compare("coverage/partial_retry/"+t,
            [first["source_id"],second["source_id"],first["data"],second["data"],first["published_at"],
             second["published_at"],first["commit_at"],second["commit_at"],first["fixture_seq"]<second["fixture_seq"]],
            ["FILL-1","FILL-1",{"order_id":"O1","units":40},{"order_id":"O1","units":40},
             "2027-03-20T10:01:00Z","2027-03-20T10:01:00Z","2027-03-20T10:01:00Z","2027-03-20T10:02:30Z",True])
    return checks

def verify(path):
    path=Path(path);m=json.loads((path/"fixture-manifest.json").read_bytes())
    check(m["schema"]=="orderguard.w1.paper_fixture.v1" and m["variant"] in ("correction","no-correction"),"unexpected manifest")
    for name in ("timeline.jsonl","expected.json"):
        check(hashlib.sha256((path/name).read_bytes()).hexdigest()==m["sha256"][name],"digest mismatch: "+name)
    check((HERE/"oracle.json").read_bytes()==(path/"expected.json").read_bytes(),"oracle not the local frozen pilot version")
    rows=[json.loads(line) for line in (path/"timeline.jsonl").read_text().splitlines()]
    check(m["rows"]==len(rows) and m["noise_rows"]==sum(r["kind"]=="noise" for r in rows),"count mismatch")
    checks=audit(rows,json.loads((path/"expected.json").read_text()),m["variant"])
    return {"lane":"fixture-only","rows":len(rows),"assertion_groups":len(checks),"groups":checks,"timeline_sha256":m["sha256"]["timeline.jsonl"],"product_tested":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("out",type=Path);a=p.parse_args()
    print(json.dumps(verify(a.out),sort_keys=True))
