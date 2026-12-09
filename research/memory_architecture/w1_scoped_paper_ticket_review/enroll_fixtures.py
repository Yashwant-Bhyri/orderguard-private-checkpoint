"""Build fixture Memory sources/catalog + static registry into a NEW directory. Never opens native ledgers for writing."""
import hashlib,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];BASE=HERE.parent/"w1_g1_vertical_slice/artifacts-run2"
sys.path.insert(0,str(ROOT/"python"))
from orderguard_memory import Memory
from orderguard_memory.evidence_bundle import CATALOG
canon=lambda o:json.dumps(o,sort_keys=True,separators=(",",":"),ensure_ascii=False)
sha=lambda b:hashlib.sha256(b).hexdigest()
decls=[
 dict(ticket="OGT-01",book="A",alias="release-check",short="O1",native_db="paper.sqlite",qty=6,
      native_pin="d9a7d2bb9931837bd6a5838c0c91d72ed44293fcc3ca402e65238961c1deb7ac",order="og_30daf82873a0a64d",
      action="5f992f4c7aea8e472f68cf2ffcaaf5df873869ef4f5b115f60c62d389d57391e",kind="held",current="cancelled",
      event="8745b545daac6d3b62a9b5c4673fbb11b6d15296275a1e430d086ca040c7995c",head="27f321a8b27d684d6fda597862dd71a5fa780f152725e731fe206268f4254cc1",
      obs=[("UNMATCHED","CXL-11","The partial register did not identify the cancellation entry."),
           ("MATCHED","CXL-14","Operations matched the local cancellation to corrected desk reference CXL-14.")]),
 dict(ticket="OGT-02",book="B",alias="fill-check",short="O2",native_db="paper-b.sqlite",qty=4,
      native_pin="bcdb70c1e170c5a387f191af9ea74b9c847364a80941383ac3f7dd2a2046a20b",order="og_53c1441d2d43df55",
      action="6673633bd376f98cc90181245e22af67db485f0db4791e7cd05313443e523850",kind="filled",current="filled",
      event="2d2cd11558d5b287e1b6cb1874710f6321c60c0b836f831bfec9ce9a8a365c78",head="2d2cd11558d5b287e1b6cb1874710f6321c60c0b836f831bfec9ce9a8a365c78",
      obs=[("UNMATCHED","BK-10","The paper fill is present, but the booking slip has not been matched."),
           ("UNMATCHED","BK-19","Correction: use booking reference BK-19, not BK-10. Operations still cannot match the slip.")])]
def build(out):
    out.mkdir(parents=True,exist_ok=False)
    entries=[]
    for d in decls:
        t=d["ticket"];b=d["book"];scope=f"T/{b}"
        assert sha((BASE/d["native_db"]).read_bytes())==d["native_pin"]
        binding={"scope":scope,"ticket":t,"mandate":f"g1a-synthetic-{b}","client_order_id":"O1","native_order_id":d["order"],"action_sha256":d["action"],"creation_event_sha256":d["event"],"observed_head_sha256":d["head"]}
        refs=[]
        file=out/(t+".sqlite");mem=Memory(file);refs=[]
        for ix,(status,ref,comment) in enumerate(d["obs"],1):
            revision="r"+str(ix);cut=10*ix;sid=t+"/ops/"+revision
            finding={"schema":"og.fixture.ops-finding/1",**binding,"finding":status,"desk_reference":ref}
            lit=canon(finding)
            text=f"{comment}\nDesk finding (synthetic): {lit}\nSupersedes any earlier desk finding for this ticket."
            raw=text.encode();lo=raw.index(lit.encode());hi=lo+len(lit.encode());mem.add(sid,f"2027-01-{cut:02d}","memory-evidence-source-v1",scope,"Fixture desk reconciliation",text)
            refs.append({"key":"ops-finding","revision":revision,"previous":"r1" if ix==2 else None,"known_from":cut,"valid_from":0,"valid_until":100,"deps":[],"pointer":{"source_id":sid,"source_sha256":sha(raw),"start":lo,"end":hi,"span_sha256":sha(raw[lo:hi])}})
        cat=canon({"schema":CATALOG,"scope":scope,"through_cut":20,"revisions":refs});catid=t+"/ops/catalog"
        mem.add(catid,"2027-01-20","memory-evidence-catalog-v1",scope,"Authored, fixture-only catalog",cat);assert mem.verify();mem.db.close()
        readscope={"v":"og-shadow-read-scope/1","tenant":"T","book":b,"mandate_id":binding["mandate"],"snapshot_sha256":d["native_pin"]}
        (out/(t+".scope.json")).write_text(canon(readscope)+"\n")
        entries.append({"binding":binding,"aliases":[t,d["alias"],d["short"]],"native_artifact":"native-"+b,"snapshot_pin":d["native_pin"],"native_action":{"symbol":"SYN","side":"buy","quantity":d["qty"],"limit_price":100},
                        "required_native_creation":d["kind"],"required_native_current":d["current"],"memory_pin":sha(file.read_bytes()),"catalog_id":catid,"catalog_pin":sha(cat.encode())})
    (out/"registry.json").write_text(json.dumps({"format":"og.local-ticket-registry/1","entries":entries},indent=2,sort_keys=True)+"\n")
    print(sha((out/"registry.json").read_bytes()))
if __name__=="__main__":
    if len(sys.argv)!=2: raise SystemExit("pass a NEW output directory")
    build(Path(sys.argv[1]))
