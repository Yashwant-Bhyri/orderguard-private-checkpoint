"""Offline manufactured calibration correction, read using the real persisted Memory API."""
import argparse,copy,hashlib,json,pathlib,sys,tempfile
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/"python"))
from orderguard_memory import Memory
from orderguard_memory.evidence_bundle import CatalogPin
from orderguard_memory.effective_catalog_v2 import SCHEMA,spec_sha256,resolve_effective_claim
SCOPE="fictional/warehouse-Q";KEY="meter.calibration-window";CAT="catalog/warehouse-Q/cal-v2"
sha=lambda b:hashlib.sha256(b).hexdigest()
def emit(path,data):
    path.write_text(json.dumps(data,sort_keys=True,indent=2,ensure_ascii=False)+"\n")
def build(db,mutation=None):
    mem=Memory(db);hist=[];prev=None
    for rev,known,start,sid in (("original",5,10,"certificate/original"),("corrected",12,20,"certificate/reissued")):
        literal=f"valid ticks [{start},40)"
        txt=f"库房 Q: packaging label 10, review stamp 20. Meter Q: {literal}. Retain this fictional certificate."
        raw=txt.encode();lo=raw.index(literal.encode())
        if not (mutation=="missing_source" and rev=="original"):
            mem.add(sid,f"2027-03-{known:02d}","memory-effective-source-v2",SCOPE,"Calibration certificate",txt)
        link=None if prev is None else {"id":prev["id"],"whole_interval":prev["valid"],"spec_sha256":spec_sha256(prev)}
        row={"id":rev,"known_from":known,"valid":[start,40],"dependencies":[],"supersedes":link,
             "source":{"id":sid,"field":"body","body_sha256":sha(raw),"start":lo,"end":lo+len(literal.encode()),"span_sha256":sha(literal.encode())}}
        hist.append(row);prev=row
    if mutation=="missing_predecessor":hist.pop(0)
    if mutation=="ambiguous_fork":
        row=copy.deepcopy(hist[-1]);row.update(id="other-branch",known_from=13)
        hist.append(row)
    if mutation=="partial_prior_interval":hist[-1]["supersedes"]["whole_interval"]=[10,20]
    cat={"schema":SCHEMA,"scope":SCOPE,"key":KEY,"semantics":"sole_atomic_claim_replace_whole_interval","complete":True,
         "known_from":0,"known_through":20,"history_count":len(hist),"head":{"id":hist[-1]["id"],"spec_sha256":spec_sha256(hist[-1])},"history":hist}
    body=json.dumps(cat,ensure_ascii=False,sort_keys=True,separators=(",",":"))
    mem.add(CAT,"2027-03-20","memory-effective-catalog-v2",SCOPE,"Explicit interval replacement",body)
    assert mem.verify();mem.db.close()
    return CatalogPin(sha(db.read_bytes()),SCOPE,CAT,sha(body.encode()))
def call(db,pin,valid,known):
    return resolve_effective_claim(db.read_bytes(),pin,KEY,valid_at=valid,known_cut=known)
def main():
    p=argparse.ArgumentParser();p.add_argument("--out",type=pathlib.Path,required=True);a=p.parse_args(); a.out.mkdir(exist_ok=False)
    db=a.out/"closed-memory.sqlite";pin=build(db);out={}
    for label,valid,known,expected in [
        ("historical_before_correction",15,11,"EVIDENCE_RESOLVED"),("corrected_before_new_start",15,12,"NO_APPLICABLE_EVIDENCE"),
        ("corrected_at_new_start",20,12,"EVIDENCE_RESOLVED"),("corrected_inside",30,14,"EVIDENCE_RESOLVED"),
        ("exclusive_end",40,20,"NO_APPLICABLE_EVIDENCE"),("beyond_issuer_watermark",15,21,"COVERAGE_GAP")]:
        r=call(db,pin,valid,known);assert r["status"]==expected,(label,r)
        if r["proof"]:
            exp="original" if known<12 else "corrected"
            assert r["proof"]["revision"]==exp and r["proof"]["quote"]==("valid ticks [10,40)" if exp=="original" else "valid ticks [20,40)")
        else:assert r["proof"] is None
        out[label]=r
    with tempfile.TemporaryDirectory() as td:
        for kind,expected in (("missing_predecessor","LINEAGE_INCOMPLETE"),("ambiguous_fork","AMBIGUOUS_LINEAGE"),
                              ("partial_prior_interval","SUPERSESSION_MISMATCH"),("missing_source","SOURCE_MISSING")):
            f=pathlib.Path(td)/(kind+".sqlite");p2=build(f,kind)
            r=call(f,p2,15,14)
            assert r["status"]==expected and r["proof"] is None and r["coverage_basis"]=="unverified",(kind,r)
            out[kind]=r
    assert all(r["authorizes_action"] is False and r["native_bitemporal_coverage"]=="NOT_REPRESENTED" for r in out.values())
    assert sha(db.read_bytes())==pin.snapshot_sha256
    emit(a.out/"pins.json",vars(pin));emit(a.out/"results.json",out)
    print(json.dumps({k:v["status"] for k,v in out.items()},indent=2))
if __name__=="__main__":main()
