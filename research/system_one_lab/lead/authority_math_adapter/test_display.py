import unittest
from evidence_display import *
H='f'*64;Q={'scope':{'depot':'D','room':'R','sku':'S','unit':'stock units'},'effective_through':'2025-06-20','known_through':'2025-06-24'}
class Evidence(unittest.TestCase):
 def test_receipt_is_not_obligation_fulfillment(self):
    x=availability(subject='synthetic local interface control',scope='A',known=10,effective=10,selected_set_admitted=True,independent_receipt=H)
    self.assertEqual(x['checked']['status'],'observed');self.assertEqual(x['semantic_readiness']['discharge'],'not_determined');self.assertEqual(x['advisory']['status'],'not_run');self.assertFalse(x['charge_or_trade_authority'])
 def test_no_receipt_cannot_display_evidence_as_available(self):
    x=availability(subject='synthetic local interface control',scope='A',known=10,effective=10,selected_set_admitted=False,independent_receipt=None)
    self.assertEqual(x['checked']['status'],'unavailable');self.assertEqual(x['semantic_readiness']['release_authority'],'not_determined')
 def test_foreign_or_missing_does_not_show_signed_balance(self):
    o={'status':'verified_complete','scope':{**Q['scope'],'room':'Other'},'receipt_sha256':H,'effective_through':Q['effective_through'],'known_through':Q['known_through'],'on_hand':999,'net_posted':0,'opening_qty':999}
    x=inventory(Q,H,o);self.assertEqual(x['checked']['scope'],'D/R');self.assertNotIn('on_hand',x['checked'].get('values',{}));self.assertEqual(x['checked']['status'],'unavailable')
