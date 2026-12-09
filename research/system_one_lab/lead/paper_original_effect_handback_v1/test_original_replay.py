"""Compare the public CLI to an evaluator's independent physical witness, not an authored fill."""
import hashlib,json,subprocess,sys,unittest
from pathlib import Path
D=Path(__file__).resolve().parent
W=D.parents[2]/"order_engine/paper_original_effect_acceptance_v1/witness.json"
def cli(*a):return json.loads(subprocess.check_output([sys.executable,"-I","-B",str(D/"read.py"),*a]))
class Original(unittest.TestCase):
    def setUp(self):
        raw=W.read_bytes()
        self.assertEqual(hashlib.sha256(raw).hexdigest(),"42faff52d75fe69a1abce0b2803beccb17b069154662d76fd9af7e7fcb1d3535")
        self.w=json.loads(raw)
    def test_same_original_at_two_exact_heads(self):
        before=cli("before-approval");after=cli("after-approval")
        r1,r2=before["read_evidence"],after["read_evidence"]
        for k in ["scope","original","native_order_id","action_hash","ledger_incarnation"]:
            self.assertEqual(r1[k],r2[k])
        self.assertEqual(r1["exact_journal_cut"],self.w["preapproval"]["cut"])
        self.assertEqual(self.w["preapproval"]["read"],"no_original_observed")
        self.assertIsNone(before["paper_original"]);self.assertIn("does not establish",before["draft"])
        self.assertEqual(r2["exact_journal_cut"],self.w["exact_final_head"])
        self.assertEqual(after["paper_original"]["local_occurrence_id"], self.w["after_approval_original"]["occurrence_id"])
        self.assertEqual(after["paper_original"]["units_of_this_occurrence"],60)
        self.assertEqual(after["paper_original"]["local_event_seq"],3)
    def test_direct_original_is_not_approval_or_an_earlier_head(self):
        v=cli("direct-original");w=self.w["direct_original"];c=v["paper_original"]
        self.assertEqual(c["local_occurrence_id"],w["occurrence_id"])
        self.assertEqual(c["local_event_seq"],1);self.assertEqual(v["read_evidence"]["exact_journal_cut"]["seq"],3)
        self.assertEqual(c["units_of_this_occurrence"],40)
        self.assertNotEqual(c["local_occurrence_id"],self.w["after_approval_original"]["occurrence_id"])
        self.assertIsNone(v["corrected_or_cumulative_units"])
    def test_wrong_head_or_original_withholds_all(self):
        for arg,val in (("--expected-cut",self.w["preapproval"]["cut"]["hash"]),("--expected-scope","foreign-book"),("--expected-original","paper-sim-original")):
            v=cli("after-approval",arg,val)
            self.assertEqual(v,cli("unknown"))
            self.assertIsNone(v["read_evidence"])
    def test_no_effect_or_disclosure_from_view(self):
        direct=self.w["direct_original"];other=self.w["after_approval_original"]
        for name in ("before-approval","after-approval","direct-original"):
            v=cli(name);f=other if name=="direct-original" else direct
            self.assertNotIn(f["order"],json.dumps(v));self.assertNotIn(f["occurrence_id"],json.dumps(v))
            for k in ("replacement","settlement","owner_delivery","venue_execution","available_cash",
                      "corrected_or_cumulative_units"):
                self.assertIsNone(v[k])
            self.assertEqual(v["action"],"none")
if __name__=="__main__":unittest.main()
