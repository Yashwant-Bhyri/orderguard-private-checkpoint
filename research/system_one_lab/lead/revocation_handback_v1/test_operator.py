import importlib.util,json,subprocess,sys,unittest
from pathlib import Path
from unittest.mock import patch
D=Path(__file__).resolve().parent
sp=importlib.util.spec_from_file_location("og_revocation_handback_operator",D/"project.py")
M=importlib.util.module_from_spec(sp);sp.loader.exec_module(M)
class Checks(unittest.TestCase):
    def test_actual_observed_vs_ledger_only(self):
        rows=[]
        for arm in ("observed","ledger-only"):
            out=subprocess.check_output([sys.executable,"-I","-B",str(D/"project.py"),arm,"--expected-book","A","--expected-original","paper-original"])
            self.assertEqual(out,(D/(arm+".json")).read_bytes());r=json.loads(out);rows.append(r)
            self.assertEqual(r["matching_order_count"],0);self.assertEqual(r["reservation_from_request"]["value"],0)
            self.assertIsNone(r["disjoint_operator_control"]);self.assertFalse(r["draft_sent"]);self.assertFalse(r["permission"])
            self.assertFalse(r["checked_vs_advisory"]["checked"]["values"]["per_order_denial_in_ledger"])
        direct,cut=rows
        self.assertEqual(direct["caller_anchor_sha256"],cut["caller_anchor_sha256"])
        self.assertEqual(direct["reservation_from_request"],cut["reservation_from_request"])
        self.assertEqual(direct["receiver_final_status"],"denied_at_commit")
        self.assertIsNone(cut["receiver_final_status"]);self.assertIsNone(cut["earlier_check"])
        self.assertNotIn("40-unit",cut["draft"]);self.assertNotIn("refused this request",cut["draft"])
    def test_control_never_alters_or_enters_the_owner_draft(self):
        old=M.read("observed");new=M.read("observed",operator_control=True)
        self.assertEqual(old["draft"],new["draft"]);self.assertNotIn("fill",new["draft"])
        self.assertTrue(new["disjoint_operator_control"]["operator_only"])
        self.assertIsNone(old["disjoint_operator_control"])
    def test_mismatched_query_and_source_refuse_without_leaking(self):
        for out in (M.read("observed",expected_book="B"),M.read("observed",expected_original="other")):
            self.assertEqual(out["status"],"not_established");self.assertNotIn("40",out["draft"])
        with patch.object(M,"load",side_effect=ValueError("wrong source")):
            self.assertIsNone(M.read("ledger-only")["reservation_from_request"])
if __name__=="__main__":unittest.main()
