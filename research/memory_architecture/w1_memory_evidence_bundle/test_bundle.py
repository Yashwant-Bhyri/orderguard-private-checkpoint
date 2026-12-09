import copy,dataclasses,hashlib,json,pathlib,sys,tempfile,unittest
from fixture import make,SCOPE
from orderguard_memory.evidence_bundle import read_evidence_bundle as read,ClaimRequest,CatalogPin,MAX_CLAIMS
class BundleTests(unittest.TestCase):
    def setUp(self):
        self.temp=tempfile.TemporaryDirectory();self.path=pathlib.Path(self.temp.name)/"db";self.raw,self.pin=make(self.path)
    def tearDown(self):self.temp.cleanup()
    def get(self,*req,valid=50,cut=20,raw=None,pin=None):
        return read(self.raw if raw is None else raw,pin or self.pin,tuple(ClaimRequest(*r) if isinstance(r,tuple) else ClaimRequest(r) for r in req),valid_at=valid,known_cut=cut)
    def blocked(self,r,why):
        self.assertEqual(r["status"],why,r);self.assertFalse(r["preview_evidence_ready"]);self.assertFalse(r["authorizes_action"]);self.assertEqual(r["proofs"],[])
    def mutated(self,mutate=None,**kw):
        return make(pathlib.Path(self.temp.name)/"other.db",mutate_catalog=mutate,**kw)
    def test_reopened_positive(self):
        r=self.get("brief");self.assertTrue(r["preview_evidence_ready"],r);self.assertFalse(r["authorizes_action"]);self.assertEqual([x["key"] for x in r["proofs"]],["probe","brief"])
        span=r["proofs"][0];self.assertEqual((span["revision"],span["quote"]),("v2","450"));self.assertEqual(span["start"],len("更正：旧值 900；核定 [".encode()))
        self.assertEqual(self.path.read_bytes(),self.raw);self.assertEqual(list(pathlib.Path(self.temp.name).iterdir()),[self.path])
    def test_before_and_after_correction(self):
        old=self.get("brief",cut=14);self.assertEqual(old["proofs"][0]["quote"],"900")
        self.assertFalse("450" in json.dumps(old))
        self.blocked(self.get(("probe","v1")),"SUPERSEDED")
        self.blocked(self.get(("probe","v2"),cut=14),"NOT_YET_KNOWN")
    def test_stale_dependency_does_not_become_current(self):
        self.blocked(self.get("brief",cut=15),"SUPERSEDED")
        self.assertEqual(self.get("brief",cut=15)["unresolved_key"],"probe")
    def test_future_vs_unknown_vs_missing(self):
        self.blocked(self.get("future",cut=8),"NOT_YET_KNOWN")
        self.blocked(self.get("future",cut=10),"OUTSIDE_VALIDITY")
        self.assertEqual(self.get("future",valid=80,cut=10)["proofs"][0]["quote"],"启用")
        self.blocked(self.get("not-in-catalog"),"MISSING_EVIDENCE")
        self.blocked(self.get("brief",valid=100),"OUTSIDE_VALIDITY")
    def test_missing_source_is_not_zero_or_partial(self):
        blob,p=self.mutated(unavailable=True);self.blocked(self.get("brief",raw=blob,pin=p),"MISSING_EVIDENCE")
    def test_wrong_source_scope(self):
        blob,p=self.mutated(wrong_source_origin=True);self.blocked(self.get("brief",raw=blob,pin=p),"SOURCE_BINDING_MISMATCH")
    def test_digest_mismatch(self):
        blob,p=self.mutated(lambda c:c["revisions"][3]["pointer"].update(source_sha256="0"*64))
        self.blocked(self.get("brief",raw=blob,pin=p),"PROOF_MISMATCH")
    def test_span_mismatch(self):
        blob,p=self.mutated(lambda c:c["revisions"][3]["pointer"].update(start=0,end=3))
        self.blocked(self.get("brief",raw=blob,pin=p),"PROOF_MISMATCH")
    def test_ambiguous_no_last_write_wins(self):
        blob,p=self.mutated(lambda c:c["revisions"][3].update(previous=None))
        self.blocked(self.get("probe",raw=blob,pin=p),"AMBIGUOUS_EVIDENCE")
    def test_cycle(self):
        blob,p=self.mutated(lambda c:c["revisions"][3].update(deps=[{"key":"brief","revision":"b2"}]))
        self.blocked(self.get("brief",raw=blob,pin=p),"DEPENDENCY_CYCLE")
    def test_native_gap(self):
        blob,p=self.mutated(with_catalog=False);self.blocked(self.get("brief",raw=blob,pin=p),"NATIVE_BITEMPORAL_CATALOG_NOT_REPRESENTED")
    def test_scope_snapshot_and_catalog_pins(self):
        self.blocked(self.get("brief",pin=dataclasses.replace(self.pin,scope="other")),"SOURCE_BINDING_MISMATCH")
        self.blocked(self.get("brief",pin=dataclasses.replace(self.pin,snapshot_sha256="0"*64)),"SNAPSHOT_DIGEST_MISMATCH")
        self.blocked(self.get("brief",pin=dataclasses.replace(self.pin,catalog_sha256="f"*64)),"CATALOG_DIGEST_MISMATCH")
    def test_bounds_no_partial(self):
        self.blocked(self.get("brief",cut=21),"COVERAGE_GAP")
        self.blocked(self.get("brief","future",cut=20),"OUTSIDE_VALIDITY")
        for bad in ((),("brief","brief"),tuple(f"q{i}" for i in range(MAX_CLAIMS+1))):self.blocked(self.get(*bad),"INVALID_REQUEST")
        self.blocked(self.get("brief",cut=True),"INVALID_REQUEST")
    def test_bad_links(self):
        blob,p=self.mutated(lambda c:c["revisions"][3].update(previous="not-present"))
        self.blocked(self.get("brief",raw=blob,pin=p),"INVALID_CORRECTION_LINK")
    def test_input_immutable_format(self):
        # Even a caller-supplied matching digest cannot turn a WAL-mode image
        # into an independently complete single-file snapshot.
        alt=self.raw[:18]+b"\x02\x02"+self.raw[20:]
        self.blocked(self.get("brief",raw=alt,pin=dataclasses.replace(self.pin,snapshot_sha256=hashlib.sha256(alt).hexdigest())),"UNSUPPORTED_SNAPSHOT")
if __name__=="__main__":unittest.main()
