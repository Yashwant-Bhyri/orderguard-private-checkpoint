import json,unittest,copy
from protocol import receipt
C={'known_by':'2025-02-06','decision_at':'2025-02-06','records':[{'id':'A','text':'The custodian received the filing.','recorded_at':'2025-02-01','effective_at':'2025-02-02'},{'id':'B','text':'Only the registrar may close a filing.','recorded_at':'2025-02-02','effective_at':'2025-02-02'}]}
A={'disposition':'investigate','finding':{'status':'not_proven','statement':'Receipt is not closure.'},'operating_authority':{'status':'not_proven','statement':'The named clerk is not shown as the registrar.'},'next_step':{'kind':'obtain_evidence','description':'Check the registrar appointment or a documented acknowledgement.'},'eligible_quantity':{'status':'not_proven','amount':None,'unit':None},'missing_proof':['No registrar confirmation of closure.'],'evidence':[{'id':'A','basis':'gap','quote':'received the filing'}]}
def checked(a,c=C):return receipt(json.dumps(a),c)
class Protocol(unittest.TestCase):
 def test_no_inference(self):self.assertIsNone(receipt('',C,runtime_state='no_inference')['paper_advice'])
 def test_basic(self):
    r=checked(A);self.assertEqual(r['paper_advice'],'investigate');self.assertEqual(r['verified_release'],'not_determined')
 def test_missing_ref(self):
    d=copy.deepcopy(A);d['evidence'][0]['id']='Z';self.assertEqual(checked(d)['issue'],'unavailable_source')
 def test_wrong_quote(self):
    d=copy.deepcopy(A);d['evidence'][0]['quote']='registered';self.assertEqual(checked(d)['issue'],'missing_literal_quote')
 def test_no_permits_with_gaps(self):
    d={**A,'disposition':'proceed'};self.assertEqual(checked(d)['issue'],'permissive_with_unproven_conditions')
 def test_unknown_zero_is_not_proven_zero(self):
    d=copy.deepcopy(A);d['eligible_quantity']['amount']=0;self.assertEqual(checked(d)['issue'],'unknown_is_not_zero')
 def test_unproven_reported(self):
    d=copy.deepcopy(A);d['eligible_quantity']={'status':'reported','amount':True,'unit':'units'};self.assertEqual(checked(d)['issue'],'invalid_reported_quantity')
 def test_missing_proof_must_be_named(self):self.assertEqual(checked({**A,'missing_proof':[]})['issue'],'missing_proof_not_stated')
 def test_future_effective_cannot_establish_current_authority(self):
    d=copy.deepcopy(A);d['evidence'][0]['basis']='authority';c=copy.deepcopy(C);c['records'][0]['effective_at']='2025-03-01';self.assertEqual(checked(d,c)['issue'],'future_effective_claim_needs_review')
 def test_explicit_abstention(self):self.assertEqual(checked({'abstain':'Need reliable authority evidence.'})['status'],'explicit_abstention')
 def test_malformed_and_duplicate(self):
    self.assertEqual(receipt('!bad',C)['status'],'invalid_model_reply');self.assertEqual(receipt('{"a":1,"a":2}',C)['issue'],'duplicate_key')
 def test_accepted_nominal_does_not_grant(self):
    d=copy.deepcopy(A);d.update(disposition='proceed',finding={'status':'supported','statement':'Receipt observed.'},operating_authority={'status':'evidenced','statement':'Registrar review.'},next_step={'kind':'none','description':'No further paper workflow proposed.'},missing_proof=[],evidence=[{'id':'A','quote':'received the filing','basis':'finding'},{'id':'B','quote':'the registrar may close','basis':'authority'}])
    out=checked(d);self.assertEqual(out['status'],'literal_structure_valid_semantics_unreviewed');self.assertFalse(out['dispatch']);self.assertEqual(out['verified_fulfillment'],'not_determined')
