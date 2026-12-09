import json,subprocess,sys,unittest
import report as r
class ScopeDenominators(unittest.TestCase):
    def test_real_source_and_operator(self):
        raw=subprocess.check_output([sys.executable,"-B",str(r.HERE/"report.py"),"--run"])
        self.assertEqual(raw,(r.HERE/"observed.json").read_bytes());obs=json.loads(raw); native=obs["native_report_without_rows"]
        self.assertEqual((native["accuracy"],native["hold_rate_on_matching"],native["n"],native["no_advice"]),(1.,0.,24,12))
        m=obs["coverage"]["by_public_class"]["matching"];self.assertEqual((m["submitted"],m["scored"],m["not_scored"]),(12,0,12))
        self.assertIsNone(m["holds_among_scored"]["rate"]);self.assertIsNone(m["warnings_or_holds_among_scored"]["rate"]);self.assertIsNone(m["accuracy_among_scored"])
        self.assertEqual(obs["publisher_witness"]["isolated_original_field_formats"]["scope_false"],"0%")
        self.assertEqual(obs["publisher_witness"]["field_errors"]["scope_auc"],"TypeError")
        self.assertFalse(obs["actual_model_or_provider_called"]);self.assertEqual(obs["native_scope_provenance"][0]["route"],"unverified_caller")
    def test_real_observed_zero_vs_absent_opportunity(self):
        # An actual successful matching response, not no-advice: this fixture projection verifies renderer preserves zero when measurable.
        item=r.LS.SET[0]
        class OneAnswer:
            def ask(self,*_):return {"match":{"noul":.98}}
        out=r.E.scope_check(r.LS.MANDATE,item[3],item[2],decisions=OneAnswer())
        native={"rows":[{"id":item[0],"label":item[1],"mismatch":out["mismatch_probability"],"action":out["suggested_action"]}],
                "n":1,"warn_at":.5,"no_advice":0}
        g=r.coverage(native)["by_public_class"]
        self.assertEqual(g["matching"]["holds_among_scored"],{"numerator":0,"denominator":1,"rate":0.})
        self.assertEqual(g["mismatching"]["holds_among_scored"],{"numerator":0,"denominator":0,"rate":None})
        with self.assertRaises(ValueError):r.coverage(dict(native,no_advice=1))
if __name__=="__main__":unittest.main()
