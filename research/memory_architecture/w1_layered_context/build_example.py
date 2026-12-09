"""Build retained local examples from literal Memory bytes, native-shadow observations and separate authored scenario sources."""
import json,os,sqlite3,subprocess,sys
from pathlib import Path
from graph import *
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];TK=HERE.parent/"w1_scoped_paper_ticket_review"; REG=TK/"registry"
def exact_read(scope,t,when):
    p=subprocess.run([sys.executable,"-B",str(TK/"ticket.py"),scope,t,"--as-known",when,"--json"],capture_output=True,timeout=10,check=True)
    return parse(p.stdout)
def assemble():
    sources=[];nodes=[];tasks=[]
    for scope,t in [("T/A","OGT-01"),("T/B","OGT-02")]:
        def addsource(sid,body,role):
            r=dict(id=sid,scope=scope,body=body,role=role,sha256=sha(body.encode()));sources.append(r);return r
        def node(key,revision,kind,known,until,deps,**kw):
            n=dict(id=nid(scope,key,revision),scope=scope,key=key,revision=revision,kind=kind,valid_from=0,valid_until=100,known_from=known,known_until=until,deps=deps,**kw);nodes.append(n);return n
        def span(key,rev,s,lo,hi,known=0,until=None):
            b=s["body"].encode()[lo:hi]
            return node(key,rev,"source_span",known,until,[],span={"source":s["id"],"source_sha256":s["sha256"],"lo":lo,"hi":hi,"span_sha256":sha(b)})
        def sourced(key,kind,value,role,deps=(),tags=(),unit=None):
            source=addsource("enrolled/"+t+"/"+key,value,role);sk="span/"+key;span(sk,"base",source,0,len(value.encode()))
            n=node(key,"base",kind,0,None,[sk,*deps],value_from=sk,tags=list(tags))
            if unit:n["unit"]=unit
        observed={}
        for when,cut,kf,ku in [("earlier",10,10,20),("latest",20,20,None)]:
            result=exact_read(scope,t,when);need(result["status"]=="OBSERVED" and result["economic_permission"] is False,"invalid_reader")
            observed=result;finding=result["finding"]
            db=sqlite3.connect((REG/(t+".sqlite")).resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
            try:sid,origin,body=db.execute("select id,origin,body from log where id=?",(finding["source"],)).fetchone()
            finally:db.close()
            need(origin==scope and sha(body.encode())==finding["source_sha256"],"Memory source mismatch")
            raw=body.encode();lo,hi=finding["span_bytes"];full=raw[lo:hi];need(sha(full)==finding["span_sha256"],"Memory span mismatch")
            obj=parse(full);value=obj["finding"];need(value==finding["value"] and obj["ticket"]==t and obj["scope"]==scope and obj["action_sha256"]==finding["native_action_sha256"],"finding binding mismatch")
            needle=b'"finding":"'+value.encode()+b'"';need(full.count(needle)==1,"ambiguous refined exact span")
            start=lo+full.index(needle)+len(b'"finding":"')
            src=addsource(sid,body,"verified_memory_span");src["parent_proof"]={"source_range":[lo,hi],"span_sha256":finding["span_sha256"],"catalog_sha256":finding["catalog_sha256"],"known_cut":cut}
            rev=finding["revision"];span("span/desk-finding",rev,src,start,start+len(value.encode()),kf,ku)
            node("desk-finding",rev,"claim",kf,ku,["span/desk-finding"],value_from="span/desk-finding",tags=["desk","match","ticket"])
        no=observed["native_observation"];src=addsource("native/"+t,wire(no).decode(),"observed_local_native_record")
        x=str(no["amount_cents"]).encode();raw=src["body"].encode();index=raw.index(b'"amount_cents":')+len(b'"amount_cents":');need(raw[index:index+len(x)]==x,"number_mismatch")
        span("span/original-cents","base",src,index,index+len(x))
        node("original-cents","base","number",0,None,["span/original-cents"],value_from="span/original-cents",tags=["ticket","amount"],unit="USD_cents")
        needle=b'"current":"';j=raw.index(needle)+len(needle);st=no["current"].encode();need(raw[j:j+len(st)]==st,"state_mismatch")
        span("span/native-state","base",src,j,j+len(st))
        node("native-state","base","claim",0,None,["span/native-state"],value_from="span/native-state",tags=["paper","ticket"])
        sourced("owner-intent","declaration","Prepare an internal reconciliation recommendation; do not send it.", "fixture_user_declaration")
        sourced("review-duty","obligation","Ask operations if the desk finding is missing or unmatched.","fixture_obligation",["desk-finding","owner-intent"])
        sourced("ledger-assumption","assumption","Native state is from a pinned, closed paper snapshot; not a live balance.","fixture_assumption")
        sourced("review-ticket","proposed_action","Draft a ticket disposition only.","fixture_proposal",["review-duty","native-state","original-cents","ledger-assumption"],["review","ticket"])
        sourced("dashboard-match-hint","tool_trace","Dashboard suggested CLOSED. This is an unverified display hint.","tool_result",tags=["desk","match","ticket","review","dashboard","hint"])
        sourced("last-summary","context_trace","Cached summary mentioned a match; not a receipt.","context_trace",tags=["desk","match","ticket","review","summary"])
        tasks.append({"id":t,"scope":scope,"action":"review-ticket","valid_range":[0,99],"known_range":[10,20],
                      "mandatory":{"claim":["desk-finding","native-state"],"number":["original-cents"],"assumption":["ledger-assumption"],"declaration":["owner-intent"],
                                   "obligation":["review-duty"],"proposed_action":["review-ticket"]}})
    return {"schema":V,"time_semantics":"fixture valid ticks and independently scoped known cuts; native closed-head facts enrolled at fixture cut 0, not native temporal reconstruction",
            "sources":sources,"nodes":nodes,"tasks":tasks}
if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("requires output JSON graph path")
    d=assemble();Graph(d);Path(sys.argv[1]).write_bytes(wire(d)+b"\n")
