"""Independent verifier for these frozen synthetic observations; does not import the reader."""
from pathlib import Path
import hashlib,json,sqlite3
ROOT=Path(__file__).resolve().parent/"observed"
sha=lambda b:hashlib.sha256(b).hexdigest()
def verify():
    obj=json.loads((ROOT/"witness.json").read_text());db=ROOT/"native-memory.sqlite"
    assert sha(db.read_bytes())=="3e8ff4685185d0877fa07789092a7f54de811ec46b990735017e31d67b9297a9"
    con=sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True)
    try:
        catalog=con.execute("SELECT body FROM log WHERE id=?",("manifest/fictional/preview-v1",)).fetchone()[0]
        assert sha(catalog.encode())=="fd2854f5c7d6588186fdf6b2c6a2e1aea947db6964cf0ec55cf2ab8e34c70ff9"
        for name,reason in (("stale_dependency","SUPERSEDED"),("superseded_pin","SUPERSEDED"),("not_yet_known","NOT_YET_KNOWN"),("missing","MISSING_EVIDENCE"),("future_effective","OUTSIDE_VALIDITY"),("coverage_unavailable","COVERAGE_GAP"),("bare_native_no_catalog","NATIVE_BITEMPORAL_CATALOG_NOT_REPRESENTED")):
            r=obj[name];assert (r["status"],r["preview_evidence_ready"],r["proofs"],r["authorizes_action"])==(reason,False,[],False)
        for name,expected,rev in (("legitimate_reopened","450","v2"),("known_before_correction","900","v1")):
            r=obj[name];ps=r["proofs"];assert (r["status"],r["authorizes_action"],r["native_bitemporal_coverage"])==("EVIDENCE_RESOLVED",False,"NOT_REPRESENTED")
            assert [(p["key"],p["revision"]) for p in ps]==[("probe",rev),("brief","b2" if rev=="v2" else "b1")]
            assert ps[0]["quote"]==expected and ps[1]["dependencies"]==[{"key":"probe","revision":rev}]
            for p in ps:
                raw,origin,kind=con.execute("SELECT body,origin,kind FROM log WHERE id=?",(p["source_id"],)).fetchone()
                assert origin==r["scope"] and kind=="memory-evidence-source-v1"
                b=raw.encode();part=b[p["start"]:p["end"]]
                assert part.decode()==p["quote"] and sha(b)==p["source_sha256"] and sha(part)==p["span_sha256"]
                assert p["known_from"]<=r["known_cut"] and p["valid_from"]<=r["valid_at"]<p["valid_until"]
        assert obj["legitimate_reopened"]==json.loads((ROOT/"paper-preview.json").read_text())
    finally:con.close()
    print("2 joined releases, 4 exact spans, 7 fail-closed contrary/gap states and both pinned digests verified.")
if __name__=="__main__":verify()
