"""Author only provisional fixture files. Does not imitate a native producer run."""
import argparse
from contextlib import closing
from pathlib import Path
import shutil

import accept as gate
from orderguard_memory.current_evidence import HEADER_ID, HEADER_KIND
from orderguard_memory.evidence_bundle import CATALOG
from orderguard_memory.store import Memory

EFFECTIVE = 46
STAMP = "2027-02-16T12:00:00Z"
CAT = "test-catalog"
FROZEN_MANIFEST_SHA = "78f340e77384aa90e9943d2cc8c468c9a61362ccc807bc70dbd6389e044d6025"
MAIN_KEY = "bound-review/frozen-a-and-foreign"
SIBLING_KEY = "bound-review/frozen-c"


def write(path, obj):
    path.write_bytes(gate.wire(obj)+b"\n")


def ref(root,path):
    return {"file":path.relative_to(root).as_posix(),"sha256":gate.sha(path.read_bytes())}


def native(root, role, book, suffix, *, review_id=None):
    order = "paper-held-"+suffix
    action = gate.sha(b"fictional signed paper order fields/" + suffix.encode())
    scope = {"tenant":"T00","book":book,"ledger_generation":"g1"}
    prior = "0"*64
    events = []
    for seq,typ,payload in [(1,"held",{"synthetic":True,"reserved_cents":9000,"action_sha256":action,
                                          "client_order_id":"fixture-client-"+suffix}),(2,"local_note",{"synthetic":True})]:
        body = gate.wire(payload).decode()
        head = gate.sha("|".join((prior,str(seq),typ,order,body)).encode())
        events.append({"seq":seq,"type":typ,"order_id":order,"payload":body,"prev_hash":prior,"hash":head})
        prior = head
    ident = {**scope,"review_id":review_id or "persisted-review-"+suffix,"order_id":order,"client_order_id":"fixture-client-"+suffix,
             "action_sha256":action,"held_seq":1,"held_hash":events[0]["hash"]}
    hold, exposure = {"state":"held","reserved_cents":9000},{"cash_cents":100000,"filled_cents":27000,"reserved_cents":9000}
    head = {"seq":2,"hash":events[-1]["hash"]}
    snapshot = {"schema":"og.provisional.native-held-witness/v1","identity":ident,"native_head":head,"events":events,
                "review":{"scope":scope,**{k:ident[k] for k in ("review_id","order_id","action_sha256","held_seq","held_hash")}},
                "order":{"scope":scope,"order_id":order,"client_order_id":ident["client_order_id"],"action_sha256":action,"state":"held"},
                "hold":hold,"exposure":exposure}
    before, after = (root / f"provisional-{role}-{stage}.json" for stage in ("before","after"))
    for p in (before,after):
        write(p,snapshot)
    return {"identity":ident,"native_head":head,"expected_hold":hold,"expected_exposure":exposure,
            "before":ref(root,before),"after":ref(root,after)}


def prepare_source(root, group, name, identity, key, text, span, revision, prev=None):
    source = root/f"{group}-{name}.utf8"
    source.write_bytes(text.encode())
    sid = f"pinned-review-source/{name}"
    return {"id":sid,"identity":identity,"scope":f"fictional/held-acceptance/T00/{identity['book']}/g1",
            "key":key,"text":text,"start":span[0],"end":span[1],"revision":revision,"previous":prev,
            "source":ref(root,source)}


def writer(path, scope, stream, events, base=None):
    if base is not None:
        shutil.copyfile(base,path)
    with closing(Memory(path).db) as conn:
        mem=Memory(db=conn)
        if base is None:
            mem.add(HEADER_ID,STAMP,HEADER_KIND,scope,"enrollment",gate.wire({"scope":scope,"stream":stream}).decode())
        for event in events:
            mem.add(event["id"],STAMP,"memory-evidence-source-v1",scope,event["key"],event["text"])
        assert mem.verify()
        n,head = conn.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()
    return path,{"sequence":n,"head_sha256":head}


def publisher(root,name,scoped,stream,events,frontier):
    export = root/(name+".sqlite")
    entries = []
    with closing(Memory(export).db) as conn:
        mem=Memory(db=conn)
        for index,event in enumerate(events,2):
            raw = event["text"].encode()
            start,end = event["start"],event["end"]
            mem.add(event["id"],STAMP,"memory-evidence-source-v1",scoped,event["key"],event["text"])
            entries.append({"key":event["key"],"revision":event["revision"],"previous":event["previous"],
                            "known_from":index,"valid_from":45,"valid_until":60,"deps":[],
                            "pointer":{"source_id":event["id"],"source_sha256":gate.sha(raw),
                                       "start":start,"end":end,"span_sha256":gate.sha(raw[start:end])}})
        catalog=gate.wire({"schema":CATALOG,"scope":scoped,"through_cut":frontier["sequence"],"revisions":entries})
        mem.add(CAT,STAMP,"memory-evidence-catalog-v1",scoped,"catalog",catalog.decode())
        assert mem.verify()
    manifest = root/(name+".json")
    write(manifest,{"schema":"orderguard.memory.publication/v1","scope":scoped,"stream":stream,
                    "through":frontier["sequence"],"source_head":frontier["head_sha256"],
                    "export":export.name,"export_sha256":gate.sha(export.read_bytes()),
                    "catalog_id":CAT,"catalog_sha256":gate.sha(catalog)})
    return ref(root,manifest),ref(root,export)


def build(root, canonical):
    root.mkdir(exist_ok=False)
    frozen = gate.decode(gate.pinned(canonical/"fixture-manifest.json",FROZEN_MANIFEST_SHA))
    tl = gate.pinned(canonical/"timeline.jsonl",frozen["sha256"]["timeline.jsonl"])
    src = {o["id"]:o for o in map(gate.decode,tl.splitlines()) if o["kind"]=="source"}
    natives = {role:native(root,role,book,suffix)
               for role,book,suffix in (("target","A","same"),("foreign","B","same"),("sibling","C","unrelated"))}
    # This provisional control changes the persisted review row only. It
    # does not assert that an actual producer permits multiple reviews.
    natives["other_review"] = native(root,"other-review","A","same",review_id="persisted-review-other")
    a,b,other,c=[natives[role]["identity"] for role in ("target","foreign","other_review","sibling")]
    def take(origin,group,name,ident,rev,prev=None):
        row=src[origin]
        return prepare_source(root,group,name,ident,MAIN_KEY,row["text"],row["span"],rev,prev)
    first=take("a/reference/p25","target","original",a,"r1")
    later=take("a/reference/p15","target","corrected",a,"r2","r1")
    # Same proof key, occurrence ID, bytes, revision and query. Only native/Memory
    # scope changes. The consumer must withhold this honest foreign receipt.
    foreign=take("b/reference/p25","foreign","original",b,"r1")
    c_body="核验 C 🔍：Independent sibling remains eligible."
    prefix="核验 C 🔍："
    sibling=prepare_source(root,"sibling","control",c,SIBLING_KEY,c_body,[len(prefix.encode()),len(c_body.encode())],"c1")
    stream="fixture/native-held-acceptance"
    w1,h1=writer(root/"target-writer-1.sqlite",first["scope"],stream,[first])
    w2,h2=writer(root/"target-writer-2.sqlite",first["scope"],stream,[later],base=w1)
    wb,hb=writer(root/"foreign-writer.sqlite",foreign["scope"],stream,[foreign])
    wc,hc=writer(root/"sibling-writer.sqlite",sibling["scope"],stream,[sibling])
    p1,e1=publisher(root,"generation-target-old",first["scope"],stream,[first],h1)
    p2,e2=publisher(root,"generation-target-new",first["scope"],stream,[first,later],h2)
    pb,eb=publisher(root,"generation-foreign",foreign["scope"],stream,[foreign],hb)
    pc,ec=publisher(root,"generation-sibling",sibling["scope"],stream,[sibling],hc)
    def phase(event,w,frontier,pub,export,*,gap=False):
        return {"identity":event["identity"],"scope":event["scope"],"stream":stream,"writer":ref(root,w),
                "publication":pub,"export":export,"expected_frontier":frontier,
                "query":{"claim_key":event["key"],"valid_at":EFFECTIVE},
                "proof":None if gap else {"source":event["source"],"source_id":event["id"],
                    "revision":event["revision"],"known_from":3 if event["previous"] else 2,
                    "start":event["start"],"end":event["end"]}}
    control=phase(sibling,wc,hc,pc,ec)
    phases={"prior":phase(first,w1,h1,p1,e1),"lag":phase(first,w2,h2,p1,e1,gap=True),
            "corrected":phase(later,w2,h2,p2,e2),"foreign_same_id":phase(foreign,wb,hb,pb,eb),
            "same_scope_other_review":phase({**first,"identity":other},w1,h1,p1,e1),
            "sibling_prior":control,"sibling_during_lag":control,"sibling_after":control}
    path=root/"enrollment.json"
    write(path,{"schema":gate.SCHEMA,"adapter":gate.PROVISIONAL,"native":natives,"phases":phases,
                "source_timeline_sha256":frozen["sha256"]["timeline.jsonl"]})
    return path


if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("directory",type=Path)
    p.add_argument("--canonical",type=Path,default=Path(__file__).resolve().parent.parent/"w1_canonical_memory_intake")
    args=p.parse_args()
    print(ref(args.directory,build(args.directory,args.canonical))["sha256"])
