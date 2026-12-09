import copy,json,unittest,sys
from project import *
class ReadOnly(unittest.TestCase):
 def setUp(self):
    self.rows=json.loads((D/'captured.json').read_bytes());self.a=self.rows[0]
 def show(self,e):return view(e,trusted_row_sha256=h(canon(e)),registered_command=e['call_binding'])
 def test_real_mapper_categories(self):
    self.assertEqual([x['status'] for x in all_views()],['unconfirmed','refused','held','filled']);u,r,z,f=list(all_views())
    self.assertFalse(u['placement_proved']);self.assertFalse(u['nonplacement_proved']);self.assertIsNone(u['checked_vs_advisory']['checked']['values']['native_submitted'])
    self.assertTrue(r['nonplacement_proved']);self.assertTrue(z['nonplacement_proved']);self.assertTrue(f['checked_vs_advisory']['checked']['values']['simulated_fill_receipt'])
 def test_no_network_or_reconciliation(self):
    for e,view in zip(self.rows,list(all_views())):
        self.assertEqual(e['capture']['readback_calls'],0);self.assertFalse(view['external_lookup_performed']);self.assertFalse(view['retry_performed']);self.assertFalse(view['permission']);self.assertEqual(view['cash_release'],'not_determined')
    self.assertNotIn('orderguard_mcp.core',sys.modules)
 def test_tampered_tri_state(self):
    e=copy.deepcopy(self.a);del e['native_result']['submitted'];self.assertEqual(self.show(e)['status'],'unavailable')
    for bad in (False,True,0,[]):
        e['native_result']['submitted']=bad;self.assertEqual(self.show(e)['status'],'unavailable')
 def test_wrong_original_or_fingerprint(self):
    for k in ['reconcile_client_order_id','request_fingerprint']:
        e=copy.deepcopy(self.a);e['native_result'][k]='wrong-original';self.assertEqual(self.show(e)['status'],'unavailable')
    b={**self.a['call_binding'],'scope':'foreign'};self.assertEqual(view(self.a,trusted_row_sha256=h(canon(self.a)),registered_command=b)['status'],'unavailable')
 def test_fake_source_or_ignored_unknown_outcome(self):
    e=copy.deepcopy(self.a);e['mode']='live';self.assertEqual(self.show(e)['status'],'unavailable')
    e=copy.deepcopy(self.a);e['native_result']['status']='rejected';self.assertEqual(self.show(e)['status'],'unavailable')
 def test_not_sent_needs_no_transport(self):
    e=copy.deepcopy(self.rows[1]);e['capture']['fixture_original_posts']=1;self.assertEqual(self.show(e)['status'],'unavailable')
 def test_no_automatic_retry_after_unknown(self):
    u=self.show(self.a);self.assertIn(self.a['call_binding']['original_client_order_id'],u['next']);self.assertIn('Do not retry',u['next']);self.assertEqual(u['checked_vs_advisory']['advisory']['status'],'not_run')
if __name__=='__main__':unittest.main()
