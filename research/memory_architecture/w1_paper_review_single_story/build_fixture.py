"""Offline builder for this authored case only. Existing native ledger is never written."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT/"python"))
from orderguard_memory import Memory
from orderguard_memory.evidence_bundle import CATALOG
sha=lambda b:hashlib.sha256(b).hexdigest()
canon=lambda v:json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(",",":"))
PAPER_SHA="d9a7d2bb9931837bd6a5838c0c91d72ed44293fcc3ca402e65238961c1deb7ac"
HELD_SHA="8745b545daac6d3b62a9b5c4673fbb11b6d15296275a1e430d086ca040c7995c"
HEAD_SHA="27f321a8b27d684d6fda597862dd71a5fa780f152725e731fe206268f4254cc1"
ACTION_SHA="5f992f4c7aea8e472f68cf2ffcaaf5df873869ef4f5b115f60c62d389d57391e"
SCOPE="T/A";CAT="review/O1/catalog";KEY="operations-match";VA=50
REQ={"v":"og-paper-shadow/1","tenant":"T","book":"A","mandate_id":"g1a-synthetic-A","client_order_id":"O1",
     "action":{"symbol":"SYN","side":"buy","quantity":6,"limit_price":100}}
REF={"scope":SCOPE,"tenant":"T","book":"A","mandate":REQ["mandate_id"],"request_id":"O1","native_order_id":"og_30daf82873a0a64d",
     "action_sha256":ACTION_SHA,"native_creation_event_sha256":HELD_SHA,"native_closed_head_sha256":HEAD_SHA}
OLD="Operations has not matched O1 to the local cancellation entry."
NEW="Operations matched O1 to the local cancellation entry."
def make(dir):
    dir.mkdir(parents=True,exist_ok=False)
    fcap={"native_snapshot_sha256":PAPER_SHA,"native_request":REQ,"native_read_scope":{"v":"og-shadow-read-scope/1","tenant":"T","book":"A",
              "mandate_id":REQ["mandate_id"],"snapshot_sha256":PAPER_SHA},"case_binding":REF,
              "case_binding_sha256":sha(canon(REF).encode()),"catalog_id":CAT,"valid_at":VA,"requested_key":KEY}
    # This mapping is explicitly authored, not broker attribution or a common authority clock.
    sources=[];versions=[]
    for rev,known,prev,sid,message,preface in [("r1",10,None,"review/O1/first","The desk checked a partial register. "+OLD,"Preliminary ticket review."),
                                             ("r2",20,"r1","review/O1/correction","Correction to the same review cutoff. "+NEW,"Full register cross-check.")]:
        quote=OLD if rev=="r1" else NEW
        text=f"{preface}\n{message}\nCase binding: {canon(REF)}\nEnd of synthetic operations note."
        raw=text.encode();j=raw.index(quote.encode())
        sources.append((sid,known,text));versions.append({"key":KEY,"revision":rev,"previous":prev,"known_from":known,"valid_from":0,"valid_until":100,"deps":[],
                "pointer":{"source_id":sid,"source_sha256":sha(raw),"start":j,"end":j+len(quote.encode()),"span_sha256":sha(quote.encode())}})
    catalog=canon({"schema":CATALOG,"scope":SCOPE,"through_cut":20,"revisions":versions})
    fcap["catalog_sha256"]=sha(catalog.encode())
    fcap["authored_notes"]={rev["revision"]:{"source_sha256":rev["pointer"]["source_sha256"],"quote":OLD if i==0 else NEW,
                                        "binding_sha256":fcap["case_binding_sha256"]} for i,rev in enumerate(versions)}
    for name in ["complete","corrected_source_missing"]:
        path=dir/(name+".sqlite");m=Memory(path)
        for sid,cut,text in sources:
            if name=="corrected_source_missing" and cut==20:continue
            m.add(sid,f"2027-01-{cut:02d}","memory-evidence-source-v1",SCOPE,"Fictional operations reconciliation note",text)
        m.add(CAT,"2027-01-20","memory-evidence-catalog-v1",SCOPE,"Signed neither by owner nor venue; authored fixture catalog",catalog)
        assert m.verify();m.db.close();fcap[name+"_sha256"]=sha(path.read_bytes())
    (dir/"read-scope.json").write_text(json.dumps(fcap["native_read_scope"],indent=2)+"\n")
    (dir/"case.json").write_text(json.dumps(fcap,sort_keys=True,indent=2,ensure_ascii=False)+"\n")
    print("case.json sha256="+sha((dir/"case.json").read_bytes()))
if __name__=="__main__":
    if len(sys.argv)!=2:raise SystemExit("Require NEW output fixture directory; refuses existing output.")
    make(Path(sys.argv[1]))
