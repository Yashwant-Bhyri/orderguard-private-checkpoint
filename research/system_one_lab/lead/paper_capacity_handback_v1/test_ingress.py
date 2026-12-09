import hashlib,importlib.util,unittest
from pathlib import Path
sp=importlib.util.spec_from_file_location("og_paper_capacity_handback_ingress",Path(__file__).with_name("ingress.py"))
p=importlib.util.module_from_spec(sp);sp.loader.exec_module(p)
class Ingress(unittest.TestCase):
    def test_pins_shapes_duplicate_and_invalid_float(self):
        for b,pin in ((b'{}',None),(b'{"resolved":true}',"0"*64),(b'{"a":1,"a":2}',"self"),(b'["x"]',"self"),(b'{"x":NaN}',"self")):
            with self.subTest(b=b):
                with self.assertRaises(ValueError):p.read_bytes(b,hashlib.sha256(b).hexdigest() if pin=="self" else pin)
    def test_external_nested_or_resubmission_fields_cannot_enter_owner_view(self):
        u=p.unavailable();self.assertEqual(p.owner_fact(u),u)
        for bad in ({**u,"pool_members":["foreign"]},{**u,"may_retry":True},
                    {**u,"local_amount_charged_at_cut":{"minor_units":1,"currency":"USD","other_member":"blocked"}}):
            with self.assertRaises(ValueError):p.owner_fact(bad)
    def test_failure_has_no_order_scope_or_other_participant(self):
        r=p.unavailable()
        self.assertIsNone(r["local_amount_charged_at_cut"]);self.assertIsNone(r["observed_final_reply"])
        self.assertIsNone(r["venue_outcome"]);self.assertIsNone(r["available_cash"]);self.assertFalse(r["permission"])
        self.assertFalse(r["may_retry"]);self.assertEqual(r["actions"],[])
        self.assertNotIn("scope",r);self.assertNotIn("other",r);self.assertNotIn("original",r)

if __name__=="__main__":unittest.main()
