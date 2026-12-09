import copy,unittest
from demo import events,run_event
from handback import *
class Handback(unittest.TestCase):
 def setUp(self):self.es=dict(events())
 def test_real_unavailable(self):
    x=run_event(self.es['actual_runtime_unavailable']);g=x['gaps'][0];self.assertIn('304',g['why']);self.assertEqual(g['cause'],'infrastructure');self.assertFalse(x['owner_contact_requested'])
 def test_wrong_room_has_no_amount_or_denial(self):
    g=run_event(self.es['actual_wrong_room_inventory'])['gaps'][0];self.assertEqual(g['cause'],'source_admission');self.assertIn('different room',g['what_does_not_count']);self.assertNotIn('on_hand',str(g))
 def test_original_binding_and_false_added_reason_separate(self):
    g=run_event(self.es['actual_disputed_paper_review_70'])['gaps'];self.assertEqual([z['cause'] for z in g],['binding_rule','model_interpretation']);self.assertIn('68',g[0]['why'])
 def test_amendment_code_only_dispute(self):
    g=run_event(self.es['actual_disputed_paper_review_65'])['gaps'];self.assertEqual([z['cause'] for z in g],['model_interpretation']);self.assertIn('shows none',g[0]['why'])
 def test_two_separate_fact_and_authority_questions(self):
    g=run_event(self.es['fictional_unproven_filing_and_delegation'])['gaps'];self.assertEqual({z['cause'] for z in g},{'factual_evidence','authority_evidence'});self.assertEqual(len({z['proof_request_id'] for z in g}),2);self.assertNotIn('reserved_decision',[z['cause'] for z in g])
 def test_pinned_receipt_and_scope_binding(self):
    e=self.es['actual_wrong_room_inventory'];args=dict(trusted_event_sha256=sha(canon(e)),authorized_scope=e['scope'],known_at=e['known_at'],effective_at=e['effective_at']);self.assertEqual(compile_handback({**e,'subject':'changed'},**args)['issue'],'event_not_admitted')
    for k in ('authorized_scope','known_at','effective_at'):
        self.assertEqual(compile_handback(e,**{**args,k:'foreign'})['state'],'unclassified')
 def test_duplicate_replay_stable(self):
    e=copy.deepcopy(self.es['actual_wrong_room_inventory']);e['issues']*=2;x=run_event(e);self.assertEqual(len(x['gaps']),1);self.assertEqual(x,run_event(e))
 def test_false_owner_choice_never_becomes_a_request(self):
    e=copy.deepcopy(self.es['fictional_explicitly_reserved_disposal']);e['source_kind']='untrusted_model_text';x=run_event(e);self.assertEqual(x['state'],'unclassified');self.assertFalse(x['owner_contact_requested'])
 def test_unsupported_unknown_input(self):
    e=self.es['actual_wrong_room_inventory']
    for item in ({'kind':{}},{'kind':'authority_unproven','profile':{}},{'kind':'binding_constraint_breached','quantity':'0','limit':12}):
        self.assertEqual(run_event({**e,'issues':[item]})['state'],'unclassified')
 def test_no_handback_grants_clears_or_sends(self):
    for e in self.es.values():
        h=run_event(e);self.assertEqual(h['state'],'handback_prepared')
        for key in ('owner_contact_requested','prior_hold_cleared','permission_granted','fetch_executed','external_send'):self.assertIs(h[key],False)
if __name__=='__main__':unittest.main()
