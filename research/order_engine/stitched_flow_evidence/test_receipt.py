"""Structural controls only, NOT evidence of a product/transport run."""
import unittest
from receipt import CONTRACT_PIN, STAGES, normalize

def stub():
    return {"schema":"og.stitched-observer-facts/v1","scope":"single_closed_paper_run","run_binding_sha256":"a"*64,
            "acceptance_contract_sha256":CONTRACT_PIN,"stages":{},"counts":{},"observations":{}}

class Coverage(unittest.TestCase):
    def test_no_observer_means_no_measurements(self):
        r=normalize();self.assertEqual((r["stages_total"],r["stages_measured"]),(7,0))
        self.assertEqual(len(r["counts"]),4);self.assertTrue(all(v is None for v in r["counts"].values()))
        self.assertEqual(r["overall"],"incomplete_evidence")

    def test_missing_link_and_missing_denominator(self):
        s=stub();s["stages"]={"before_handoff":{"status":"pass","evidence":["/observations/absent"]},
            "no_owner_delivery":{"status":"pass","evidence":["/observations/draft_only"]}}
        s["observations"]={"draft_only":True}
        r=normalize(s);self.assertEqual(r["stages_measured"],0)
        self.assertIsNone(r["counts"]["owner_send_attempts"])

    def test_measured_zero_distinct_from_unknown_or_contradiction(self):
        s=stub();s["observations"]={"n":0}
        s["counts"]={"owner_send_attempts":{"bounded_by":"complete_rehearsal","evidence":"/observations/n"}}
        s["stages"]={"no_owner_delivery":{"status":"pass","evidence":["/observations/n"]}}
        r=normalize(s);self.assertEqual(r["counts"]["owner_send_attempts"],0);self.assertEqual(r["stages_measured"],1)
        s["observations"]["n"]=1
        self.assertEqual(normalize(s)["overall"],"observed_failure")
        s["counts"]["owner_send_attempts"]["bounded_by"]="only_during_lookup"
        self.assertEqual(normalize(s)["stages_measured"],0)

    def test_unknown_read_not_positive_recovery(self):
        s=stub();s["observations"]={"paper_read":"unknown"}
        s["stages"]={"disposition":{"status":"pass","evidence":["/observations/paper_read"]}}
        r=normalize(s);self.assertEqual(r["disposition"],"unknown");self.assertEqual(r["by_status"]["pass"],1)
        self.assertEqual(r["overall"],"incomplete_evidence")

if __name__=="__main__":unittest.main()
