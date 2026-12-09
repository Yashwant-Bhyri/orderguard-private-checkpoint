import json,subprocess,sys,unittest
from unittest.mock import patch
import origins as o
class Truth(unittest.TestCase):
 def test_identical_advice_is_not_a_provenance_witness(self):
    x,a=o.observed('fixed');y,b=o.observed('replay');self.assertEqual(x,y);self.assertEqual(a['native_cache_reads'],0);self.assertEqual(a['static_test_callbacks'],1);self.assertEqual(b['native_cache_reads'],1);self.assertEqual(b['cache_sha256_read_by_native_client'],o.PIN);self.assertNotEqual(a['current_response_origin'],b['current_response_origin']);self.assertIsNone(a['recorded_response_declared_model']);self.assertIsNone(a['runner_request_model']);self.assertEqual(b['runner_request_model'],o.MODEL)
 def test_idle_lookup_does_not_prove_historic_backend(self):
    _,r=o.observed('replay');self.assertEqual(r['recorded_response_declared_provider'],'TypeSafe');self.assertEqual(r['recorded_response_declared_model'],'typesafe/jev-1.14-20261014');self.assertIsNone(r['independently_verified_historical_served_revision']);self.assertIsNone(r['attested_backend_this_invocation']);self.assertFalse(r['model_inference_this_invocation'])
 def test_changed_config_same_request(self):
    _,r=o.observed('replay');_,c=o.observed('replay','paper/config-only')
    self.assertEqual(r['matching_typed_request_sha256'],c['matching_typed_request_sha256']);self.assertEqual(c['runner_request_model'],o.MODEL);self.assertEqual(c['legacy_advice_model_string'],'paper/config-only');self.assertNotEqual(c['public_response_sha256'],r['public_response_sha256'])
 def test_miss_no_backend(self):
    _,r=o.observed('miss');self.assertEqual(r['current_response_origin'],'no_answer_replay_miss');self.assertEqual(r['native_failure_reason'],'replay_miss');self.assertIsNone(r['recorded_response_declared_provider']);self.assertEqual(r['external_provider_calls_this_invocation'],0)
 def test_bare_names_do_not_prove_execution(self):
    for x in [{'advice':{'model':'alleged/model','available':True}},None,{'advice':'missing structure'}]:
        r=o.uncertain(x);self.assertIsNone(r['application_configured_model']);self.assertIsNone(r['model_inference_this_invocation']);self.assertIsNone(r['external_provider_calls_this_invocation']);self.assertIsNone(r['independently_verified_historical_served_revision'])
 def test_bytes_and_request_must_match_independent_pin(self):
    with patch.object(o,'PIN','0'*64),self.assertRaises(ValueError):o.observed('replay')
 def test_cli_reproduction(self):
    p=subprocess.run([sys.executable,'-B',str(o.D/'origins.py'),'--case','compare'],capture_output=True,timeout=10,check=True);self.assertEqual(p.stdout,(o.D/'observed.json').read_bytes())
if __name__=='__main__':unittest.main()
