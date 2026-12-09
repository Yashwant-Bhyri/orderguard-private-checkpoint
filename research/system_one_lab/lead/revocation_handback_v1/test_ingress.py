"""Test generic rejection and privacy rules only. Real positive evidence requires the source."""
import hashlib
import importlib.util
from pathlib import Path
import unittest
p=Path(__file__).with_name("presentation.py")
spec=importlib.util.spec_from_file_location("og_s1_revocation_presentation",p); presentation=importlib.util.module_from_spec(spec);spec.loader.exec_module(presentation)

class Ingress(unittest.TestCase):
    def test_source_identity_and_ambiguous_or_nonobject_data(self):
        for b,pin in ((b'{}','0'*64),(b'{"x":1,"x":2}',None),(b'[]',None)):
            with self.assertRaises(ValueError):presentation.parse_registered(b,pin or hashlib.sha256(b).hexdigest())
    def test_unknown_never_mints_an_order_or_discloses_other_scope(self):
        r=presentation.unknown("not_enrolled")
        self.assertIsNone(r['receiver_final_status']);self.assertIsNone(r['reservation_from_request'])
        self.assertIsNone(r['disjoint_operator_control']);self.assertFalse(r['permission']);self.assertFalse(r['draft_sent'])
        self.assertFalse(r['may_resend']);self.assertEqual(r['side_effects'],[])

if __name__=="__main__":unittest.main()
