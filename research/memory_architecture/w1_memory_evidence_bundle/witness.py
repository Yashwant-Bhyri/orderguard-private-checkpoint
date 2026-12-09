"""Build new generated fixture, then capture every machine-readable preview in fresh processes."""
import argparse,dataclasses,hashlib,json,pathlib,subprocess,sys
from fixture import make,SCOPE,CATID
from orderguard_memory.evidence_bundle import CatalogPin,ClaimRequest,read_evidence_bundle,MAX_SNAPSHOT
def write(path,obj):path.write_text(json.dumps(obj,ensure_ascii=False,sort_keys=True,indent=2)+"\n")
def main():
    a=argparse.ArgumentParser();sub=a.add_subparsers(dest="op",required=True)
    b=sub.add_parser("generate");b.add_argument("out",type=pathlib.Path)
    b=sub.add_parser("inspect");b.add_argument("db",type=pathlib.Path);b.add_argument("--scope",required=True);b.add_argument("--snapshot-pin",required=True);b.add_argument("--catalog-id");b.add_argument("--catalog-pin");b.add_argument("--key",required=True);b.add_argument("--expected-revision");b.add_argument("--valid",type=int,required=True);b.add_argument("--known",type=int,required=True)
    args=a.parse_args()
    if args.op=="inspect":
        with args.db.open("rb") as f:raw=f.read(MAX_SNAPSHOT+1)
        out=read_evidence_bundle(raw,CatalogPin(args.snapshot_pin,args.scope,args.catalog_id,args.catalog_pin),
                                 (ClaimRequest(args.key,args.expected_revision),),valid_at=args.valid,known_cut=args.known)
        print(json.dumps(out,ensure_ascii=False,sort_keys=True))
        return
    args.out.mkdir(exist_ok=False);db=args.out/"native-memory.sqlite";raw,pin=make(db);write(args.out/"fixture-pins.json",dataclasses.asdict(pin))
    results={}
    for label,key,rev,valid,known,catalog in [
        ("legitimate_reopened","brief",None,50,20,True),("known_before_correction","brief",None,50,14,True),
        ("stale_dependency","brief",None,50,15,True),("superseded_pin","probe","v1",50,20,True),
        ("not_yet_known","probe","v2",50,14,True),("missing","not-in-catalog",None,50,20,True),
        ("future_effective","future",None,50,20,True),("coverage_unavailable","brief",None,50,21,True),
        ("bare_native_no_catalog","brief",None,50,20,False)]:
        cmd=[sys.executable,"-B",str(pathlib.Path(__file__).resolve()),"inspect",str(db),"--scope",SCOPE,"--snapshot-pin",pin.snapshot_sha256,"--key",key,"--valid",str(valid),"--known",str(known)]
        if catalog:cmd.extend(["--catalog-id",CATID,"--catalog-pin",pin.catalog_sha256])
        if rev:cmd.extend(["--expected-revision",rev])
        results[label]=json.loads(subprocess.run(cmd,check=True,capture_output=True,timeout=8).stdout)
    expected=["EVIDENCE_RESOLVED","EVIDENCE_RESOLVED","SUPERSEDED","SUPERSEDED","NOT_YET_KNOWN","MISSING_EVIDENCE","OUTSIDE_VALIDITY","COVERAGE_GAP","NATIVE_BITEMPORAL_CATALOG_NOT_REPRESENTED"]
    assert [x["status"] for x in results.values()]==expected
    assert [x["quote"] for x in results["legitimate_reopened"]["proofs"]]==["450","用更正读数"]
    assert results["known_before_correction"]["proofs"][0]["quote"]=="900"
    assert all(v["authorizes_action"] is False and (v["preview_evidence_ready"] or not v["proofs"]) for v in results.values())
    assert db.read_bytes()==raw
    write(args.out/"paper-preview.json",results["legitimate_reopened"])
    write(args.out/"witness.json",results)
    print("9 independent persisted-snapshot reads matched expected outcomes; snapshot unchanged.")
if __name__=="__main__":main()
