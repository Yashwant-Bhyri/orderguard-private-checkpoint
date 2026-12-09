import json,subprocess,sys,unittest
from pathlib import Path
from unittest.mock import patch
import sources as s
class CorroborationTest(unittest.TestCase):
    def test_cli_outputs_and_precise_support(self):
        b=subprocess.check_output([sys.executable,"-B",str(s.HERE/"sources.py"),"--case","compare"])
        self.assertEqual(b,(s.HERE/"observed.json").read_bytes())
        a,p,c=json.loads(b)["cards"]
        self.assertEqual((a["distinct_citing_texts"],a["distinct_outlet_count"],a["independent_claim_supporting_root_count"]),(2,2,1))
        self.assertEqual((p["native_evidence_store"]["independent_origins"],p["independent_claim_supporting_root_count"],p["status"]),(1,0,"unknown_ancestry"))
        self.assertEqual(c["independent_claim_supporting_root_count"],2)
        for m in c["supporting_primary_spans"]:
            b=(s.HERE/"source"/(m["id"]+".txt")).read_bytes(); l,r=m["supporting_bytes"]
            self.assertEqual(json.loads(b[l:r]),c["claim"])
    def test_no_future_body_read_and_identity_not_semantic_support(self):
        orig=Path.read_bytes; accessed=[]
        def spy(path): accessed.append(path.name);return orig(path)
        with patch.object(Path,"read_bytes",spy): s.assess("awaiting_original")
        self.assertNotIn("camera.txt",accessed)
        unrelated=s.assess("two_primaries",metric="sterile_trays")
        self.assertEqual((unrelated["verified_enrolled_root_count"],unrelated["independent_claim_supporting_root_count"]),(2,0))
        self.assertTrue(unrelated["native_evidence_store"]["ok"]); self.assertEqual(unrelated["native_claim_flags"],[])
if __name__=="__main__": unittest.main()
