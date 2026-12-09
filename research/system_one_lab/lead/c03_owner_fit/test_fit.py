import copy,json,socket,subprocess,sys,unittest
from unittest.mock import patch
import assess as a
class T(unittest.TestCase):
 def test_native_real_function_not_real_model(self):
    with patch.object(socket,'socket',side_effect=AssertionError('no network allowed')): r=a.contrast()
    self.assertFalse(r['owner_metadata_changes_native_state']);self.assertEqual(r['first']['native_scope_result']['suggested_action'],'none');self.assertEqual(r['unavailable_control']['suggested_action'],'none');self.assertIsNone(r['unavailable_control']['match_probability']);self.assertEqual(r['first']['provider_calls'],0)
    self.assertEqual(set(r['first']['input_at_injected_callback']),{'mandate','order','trusted_price','agent_stated_intent'})
 def test_price_constant_not_purpose(self):
    x,y=[a.planning(z)['sidecar'] for z in ['arm-a','arm-b']]
    self.assertEqual(x['proposal_ref'],y['proposal_ref']);self.assertEqual(x['affordability'],y['affordability']);self.assertTrue(x['affordability']['within_cap']);self.assertNotEqual(x['source_packet_sha256'],y['source_packet_sha256'])
    self.assertEqual(x['documented_task_fit']['actual_checked_result']['additional_needed_g'],6000);self.assertEqual(y['documented_task_fit']['actual_checked_result']['additional_needed_g'],60000)
    for o in (x,y):
        self.assertEqual(o['owner_purpose_fit']['status'],'not_established');self.assertFalse(o['dispatch']);self.assertEqual(o['stated_purpose']['issuer'],'paper service planner')
 def test_unknown_unit(self):
    o=a.planning('arm-c')['sidecar'];self.assertTrue(o['affordability']['within_cap']);self.assertEqual(o['documented_task_fit']['status'],'cannot_assess_quantity_missing_unit_or_source');self.assertNotIn('additional_needed_g',o['documented_task_fit']['actual_checked_result']);self.assertEqual(o['decisive_inputs']['recipe_rate']['unit'],None)
 def test_domain_or_provenance_cannot_be_patched_in(self):
    p=a.quantity.inputs('arm-a');ref=a.planning('arm-a')['sidecar']['proposal_ref']
    self.assertEqual(a.native(sidecar=p)['owner_purpose_fit']['status'],'not_established')
    q=copy.deepcopy(p);q['purpose_basis']['issuer']='owner'
    self.assertEqual(a.evidence_view('museum-weekly-service',ref,'arm-a',q)['status'],'not_established')
    self.assertEqual(a.evidence_view('museum-weekly-service',ref,'arm-b',p)['status'],'not_established')
    self.assertEqual(a.evidence_view('museum-weekly-service','0'*64,'arm-a',p)['status'],'not_established')
 def test_kitchen_never_to_trading_advisor(self):
    with patch('orderguard_review.scope_check',side_effect=AssertionError('wrong domain')):
        self.assertEqual(a.planning('arm-a')['agent_intent_advice']['status'],'not_applicable')
 def test_native_none_is_not_authority(self):
    pos=a.native(reply=0.99);neg=a.native(reply=0.01);missing=a.native(reply=None)
    self.assertEqual(pos['agent_intent_advice']['native_scope_result']['suggested_action'],'none')
    self.assertEqual(neg['agent_intent_advice']['native_scope_result']['suggested_action'],'hold')
    self.assertEqual(pos['owner_purpose_fit'],neg['owner_purpose_fit']);self.assertEqual(pos['owner_purpose_fit'],missing['owner_purpose_fit'])
 def test_replay(self):
    r=subprocess.run([sys.executable,'-B',str(a.D/'assess.py'),'--case','compare'],capture_output=True,check=True)
    self.assertEqual(r.stdout,(a.D/'observed.json').read_bytes())
if __name__=='__main__':unittest.main()
