import copy,json,subprocess,sys,unittest
import quantity as q
class PurposeQuantity(unittest.TestCase):
    def test_public_sources_and_math(self):
        actual=subprocess.check_output([sys.executable,"-B",str(q.HERE/"quantity.py"),"--arm","compare"])
        self.assertEqual(actual,(q.HERE/"observed.json").read_bytes()); results=json.loads(actual)["cases"]
        for case,result in zip(q.ARMS,results):
            b=subprocess.check_output([sys.executable,"-B",str(q.HERE/"quantity.py"),"--arm",case,"--inputs"]); p=json.loads(b)
            self.assertNotIn("fit_for_stated_lunches",p)
            for f in [*p["facts"].values(),p["purpose_basis"]]:
                raw=(q.HERE/f["source_file"]).read_bytes();l,r=f["byte_span"];self.assertEqual(raw[l:r].decode(),f["quote"]);self.assertEqual(q.h(raw),f["body_sha256"])
            self.assertEqual(result["budget"]["lot_cost_paper_cents"],60*150);self.assertTrue(result["budget"]["within_cap"])
            self.assertEqual(result["observed_consumption_or_waste"],"unknown");self.assertEqual(result["owner_intent_or_assent"],"unknown")
        a,b,c=[r["fit_for_stated_lunches"] for r in results]
        self.assertEqual(a["additional_needed_g"],20*5*120-6000)
        self.assertEqual(b["additional_needed_g"],110*5*120-6000)
        self.assertEqual((a["offered_minus_additional_needed_g"],b["offered_minus_additional_needed_g"]),(54000,0))
        self.assertEqual(c,{"status":"unknown","missing_or_incompatible":["recipe_rate"]})
    def test_missing_issue_routes_to_relevant_source(self):
        next_step=q.missing_next(["usable_stock","days"])
        self.assertIn("storekeeper",next_step);self.assertIn("service days",next_step);self.assertNotIn("cook",next_step)
    def test_matched_intervention_and_no_invented_units(self):
        a,b,c=(q.inputs(x) for x in q.ARMS)
        difference=lambda x,y:[k for k,v in x["facts"].items() if y["facts"][k]!=v]
        self.assertEqual(difference(a,b),["servings_per_day"]);self.assertEqual(difference(a,c),["recipe_rate"])
        fake=copy.deepcopy(c);fake["facts"]["recipe_rate"]["unit"]="g/serving"
        with self.assertRaises(ValueError):q.checked(fake)
if __name__=="__main__":unittest.main()
