"""Exercise the real public handback against a separately re-read fresh shadow campaign."""
import hashlib,json,subprocess,sys,unittest
from pathlib import Path
D=Path(__file__).resolve().parent
W=D.parents[2]/"order_engine/paper_correction_shadow_observation_v1/witness.json"
def raw(*args):
    return subprocess.check_output([sys.executable,"-I","-B",str(D/"read.py"),*args])
def cli(*args):return json.loads(raw(*args))
class Shadow(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        b=W.read_bytes()
        if hashlib.sha256(b).hexdigest()!="5961d29c62fb9ddc05ac847e25a0b9a7f25666fd2dd5402fb05af0035c1d74e5":raise AssertionError("unknown independent observation")
        cls.w=json.loads(b)
    def test_earlier_knowledge_never_backfilled(self):
        a=cli("shadow-before");b=cli("shadow-later");w=self.w["independent_enrolled_views"]["later"]
        self.assertEqual(a["original_at_cut"],b["original_at_cut"])
        self.assertEqual(a["original_at_cut"]["original_receipt_sha256"],w["replacement"]["precedingOriginal"])
        self.assertEqual(a["original_at_cut"]["original_units"],16)
        self.assertIsNone(a["replacement_at_cut"])
        r=b["replacement_at_cut"]
        self.assertEqual(r["proposed_units"],w["replacement"]["units"])
        self.assertEqual(r["proposed_units"],15)
        self.assertNotEqual(a["original_at_cut"]["original_units"],r["proposed_units"])
        self.assertEqual(r["first_known_to_inbox_at_ms"],w["replacement"]["firstObservedAtMs"])
        self.assertLess(a["review_cut"]["asKnownAtMs"],r["first_known_to_inbox_at_ms"])
        self.assertLess(r["stated_effective_at_ms"],a["review_cut"]["asKnownAtMs"])
        self.assertEqual(a,cli("shadow-before"))
    def test_identical_repeat_one_proposal_not_two(self):
        a=cli("shadow-later")["replacement_at_cut"];b=cli("shadow-repeat")["replacement_at_cut"]
        self.assertEqual(b["duplicate_deliveries_ignored"],1)
        self.assertEqual({k:x for k,x in a.items() if k!="duplicate_deliveries_ignored"},
                         {k:x for k,x in b.items() if k!="duplicate_deliveries_ignored"})
    def test_conflicts_do_not_pick_a_winner(self):
        for case in ("shadow-fork","shadow-same-id-conflict"):
            r=cli(case);self.assertEqual(r["status"],"disputed_shadow_proposals")
            self.assertIsNone(r["replacement_at_cut"]);self.assertNotIn("14 units",r["explanation"])
    def test_boundaries_on_partial_and_other_source(self):
        no=cli("unavailable")
        self.assertIsNotNone(self.w["independent_enrolled_views"]["wrong-scope"]["original"])
        for case in ("shadow-wrong-scope","shadow-bad-predecessor"):
            self.assertEqual(cli(case),no)
        old=cli("prior-original-only")["original_at_cut"]
        self.assertNotEqual(old["source_generation"],cli("shadow-later")["original_at_cut"]["source_generation"])
        self.assertEqual(cli("shadow-later","--expected-scope",old["scope"]),no)
        self.assertEqual(cli("shadow-later","--expected-cut",cli("shadow-before")["review_cut"]["head"]),no)
    def test_consumer_unchanged_and_named_output_only(self):
        rows=self.w["two_unchanged_native_paper_rows"];self.assertEqual(rows[0]["quantity"],16)
        self.assertTrue(self.w["four_direct_native_public_reads"]["A_return_unchanged"])
        for branch in ("before","later","repeat","fork","wrong-scope","same-id-conflict"):
            d=cli("shadow-"+branch)
            self.assertEqual(raw("shadow-"+branch),(D/("shadow-"+branch+".json")).read_bytes())
            self.assertNotIn(rows[1]["order_id"],json.dumps(d))
            for k in ("updated_order_total","position","buying_power","cash_change","reservation_change","venue_state","owner_delivery"):
                self.assertIsNone(d[k])
            self.assertEqual(d["action"],"none")
if __name__=="__main__":unittest.main()
