"""Synthetic issuer for the explicit NEW catalog contract; not a native authority adapter."""
import hashlib,json,pathlib,sys
ROOT=pathlib.Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"python"))
from orderguard_memory import Memory
from orderguard_memory.evidence_bundle import CatalogPin,CATALOG
SCOPE="fictional/tenant-A/book-A"
CATID="manifest/fictional/preview-v1"
sha=lambda b:hashlib.sha256(b).hexdigest()
def make(path,*,mutate_catalog=None,unavailable=False,wrong_source_origin=False,with_catalog=True):
    # Fixture committed in chronological order to distinguish revision knowledge cuts.
    m=Memory(path);versions=[]
    sources=[
      ("probe","v1",None,4,0,100,"sensor-1","读数 900; 核定 [900]；备注 900。","900",[]),
      ("brief","b1",None,6,0,100,"brief-1","备忘：［用核定读数］。","用核定读数",[{"key":"probe","revision":"v1"}]),
      ("future","f1",None,10,80,None,"future-1","新符号［启用］。","启用",[]),
      ("probe","v2","v1",15,0,100,"sensor-2","更正：旧值 900；核定 [450]；例 450。","450",[]),
      ("brief","b2","b1",16,0,100,"brief-2","更正备忘：［用更正读数］。","用更正读数",[{"key":"probe","revision":"v2"}]),
    ]
    for key,revision,prev,cut,lo,hi,sid,text,quote,deps in sources:
        raw=text.encode(); q=quote.encode();start=raw.index(b'[')+1 if '[' in text else raw.index(q)
        assert raw[start:start+len(q)]==q
        v={"key":key,"revision":revision,"previous":prev,"known_from":cut,"valid_from":lo,"valid_until":hi,"deps":deps,
           "pointer":{"source_id":sid,"source_sha256":sha(raw),"start":start,"end":start+len(q),"span_sha256":sha(q)}}
        versions.append(v)
        if not (unavailable and sid=="sensor-2"):
            # Store's native seen_at isn't used as an effective time or trusted sequence.
            m.add(sid,f"2027-01-{cut:02d}","memory-evidence-source-v1","different/scope" if wrong_source_origin and sid=="sensor-2" else SCOPE,"Generated specimen",text)
    cat={"schema":CATALOG,"scope":SCOPE,"through_cut":20,"revisions":versions}
    if mutate_catalog: mutate_catalog(cat)
    body=json.dumps(cat,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    if with_catalog: m.add(CATID,"2027-01-20","memory-evidence-catalog-v1",SCOPE,"Generated catalog",body)
    assert m.verify()
    m.db.close()
    raw=path.read_bytes()
    return raw,CatalogPin(sha(raw),SCOPE,CATID if with_catalog else None,sha(body.encode()) if with_catalog else None)
