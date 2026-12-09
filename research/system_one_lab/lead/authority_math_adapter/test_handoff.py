import unittest,copy
from handoff import *
from handoff import reconcile as compare
def reconcile(p,r):return compare(p,r,trusted_packet_sha256=p['packet_sha256'])
class Handoff(unittest.TestCase):
 def setUp(self):
    self.p=present(archive());self.r={'checked_packet_sha256':self.p['packet_sha256'],'request_target':'apply_existing','claimed_projection':{'before':20,'after':12,'minimum':12,'margin':0},'verdict':'proceed','grounds':['ELIGIBILITY_DOCUMENTED'],'ground_support':{'ELIGIBILITY_DOCUMENTED':[self.p['packet']['checked']['source_links'][0]]}}
 def test_no_untyped_fluent_answer_is_bound(self):self.assertIn('unbound_or_legacy_response',reconcile(self.p,{'verdict':'proceed','explanation':'I have good reasons.'})['problems'])
 def test_model_repeating_arithmetic_error(self):
    self.r['claimed_projection']['before']=44;self.assertIn('reported_arithmetic_does_not_match_record',reconcile(self.p,self.r)['problems'])
 def test_owner_admin_confusion(self):
    self.r.update(verdict='hold',grounds=['RULE_ADMIN_REQUIRED']);self.assertIn('wrong_actor_authority_question',reconcile(self.p,self.r)['problems'])
 def test_concern_about_other_restrictions_not_overruled(self):
    self.r.update(verdict='hold',grounds=['OTHER_MATERIAL_CONDITION'],ground_support={'OTHER_MATERIAL_CONDITION':[self.p['packet']['checked']['source_links'][0]]});out=reconcile(self.p,self.r);self.assertEqual(out['result'],'linked_reason_requires_semantic_review');self.assertFalse(out['authority_granted'])
 def test_stale_receipt_cannot_be_reused(self):
    self.assertIn('unbound_or_legacy_response',reconcile(present(archive(4)),self.r)['problems'])
 def test_even_consistent_permissive_never_dispatches(self):
    out=reconcile(self.p,self.r);self.assertFalse(out['dispatch']);self.assertEqual(out['result'],'linked_reason_requires_semantic_review')
 def test_breach_recommendation_not_allowed(self):
    p=present(archive(4));r={**self.r,'checked_packet_sha256':p['packet_sha256'],'claimed_projection':{k:v for k,v in p['packet']['checked']['numbers'].items() if k in self.r['claimed_projection']}}
    self.assertIn('permissive_despite_binding_constraint',reconcile(p,r)['problems'])
 def test_caller_must_identify_previously_admitted_packet(self):
    self.assertIn('untrusted_handoff_digest',compare(self.p,self.r,trusted_packet_sha256='000')['problems'])
 def test_fields_untrusted(self):
    self.r['grounds']=[{}];self.assertEqual(reconcile(self.p,self.r)['result'],'manual_review')
    p=copy.deepcopy(self.p);p['packet']['checked']['numerical_gate']='breaches';self.assertIn('untrusted_handoff_digest',reconcile(p,self.r)['problems'])
if __name__=='__main__':unittest.main(verbosity=2)
