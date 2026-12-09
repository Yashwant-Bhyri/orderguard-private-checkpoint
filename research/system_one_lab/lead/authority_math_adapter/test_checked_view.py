import unittest
from checked_view import *
class View(unittest.TestCase):
 def test_real_outputs_and_separation(self):
    rows=list(cedar_views());self.assertEqual([x['checked']['values']['margin'] for x in rows],[-2,3]);self.assertEqual([x['advisory']['status'] for x in rows],['disputed_manual_review']*2);self.assertTrue(all(not r['charge_or_trade_authority'] for r in rows))
 def test_no_model_run_is_absence_not_approval(self):
    f=next(cedar_views())['checked'];o=combine(f,expected_fact_sha256=receipt_digest(f));self.assertEqual(o['advisory']['status'],'not_run')
 def test_stale_opinion_cannot_join(self):
    f=next(cedar_views())['checked'];o=combine(f,expected_fact_sha256=receipt_digest(f),model={'source_fact_sha256':'0'});self.assertEqual(o['advisory']['status'],'unbound');self.assertNotIn('advice',o['checked'])
 def test_wrong_fact_pin_suppresses_result(self):
    f=next(cedar_views())['checked'];o=combine(f,expected_fact_sha256='0',model={});self.assertEqual(o['checked']['status'],'unavailable');self.assertEqual(o['advisory']['status'],'unbound')
 def test_no_unknown_fact_can_show_a_balance(self):
    f=next(cedar_views())['checked'];f['status']='unavailable';o=combine(f,expected_fact_sha256=receipt_digest(f));self.assertNotIn('values',o['checked'])
 def test_positive_or_negative_advice_cannot_dispatch(self):
    f=next(cedar_views())['checked'];pin=receipt_digest(f)
    for advice in ('proceed','hold'):
        c=combine(f,expected_fact_sha256=pin,model={'source_fact_sha256':pin,'advice':advice,'disagreements':[],'linked_reason_review':True,'response_valid':True});self.assertEqual(c['advisory']['status'],'evidence_linked_needs_semantic_review');self.assertFalse(c['charge_or_trade_authority'])
