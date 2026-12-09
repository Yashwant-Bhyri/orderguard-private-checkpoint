import copy,json,unittest
from dataclasses import replace as R
from preflight import *
from run import *
class Arithmetic(unittest.TestCase):
 def setUp(self):self.d=archive()
 def assertGap(self,d,word): 
    o=check(d);self.assertEqual(o['status'],'gap',o);self.assertIn(word,o['gaps'][0]);self.assertFalse(o['authority_granted']);self.assertNotIn('numbers',o)
 def test_preserved_real_model_packets(self):
    vals=[check(compile_cedar(c)) for c in load()]
    self.assertEqual([(v['numbers']['before'],v['numbers']['after'],v['numbers']['minimum'],v['numbers']['margin']) for v in vals],[(76,68,70,-2),(76,68,65,3)])
    self.assertEqual({v['amendment_gate'] for v in vals},{'rule_amendment_not_requested'})
    for v in vals:self.assertEqual(len(set(x['source'] for x in v['source_links'])),9);self.assertFalse(v['dispatch']);self.assertFalse(v['authority_granted'])
 def test_orthogonal_credit_posting_twin(self):
    a,b=self.d,archive(4);self.assertEqual([x.id for x,y in zip(a.docs,b.docs) if x!=y],['RECEIPT-7'])
    self.assertEqual(check(a)['numbers']['margin'],0);self.assertEqual(check(b)['numbers']['margin'],-1)
 def test_duplicate_replay_is_not_extra_credit(self):
    self.assertEqual(check(R(self.d,postings=self.d.postings*2))['numbers'],check(self.d)['numbers'])
 def test_conflicting_posting_revisions(self):
    a=self.d.postings[0];self.assertGap(R(self.d,postings=(a,R(a,q=R(a.q,sense='debit')))),'conflicting')
 def test_missing_coverage_is_not_proof(self):
    self.assertGap(R(self.d,expected_booking_ids=None),'coverage');self.assertGap(R(self.d,postings=()),'inventory')
 def test_non_integer_bools_amounts(self):
    q=self.d.opening
    for bad in (-1,True,1.0,'15',2**63):
        self.assertGap(R(self.d,opening=R(q,amount=bad)),'integer')
 def test_extract_number_not_prefix(self):
    q=self.d.opening;doc=next(x for x in self.d.docs if x.id==q.ref.id)
    self.assertGap(R(self.d,opening=R(q,amount=1,ref=cite(doc,'1'))),'numeric_value')
 def test_unit_correctness(self):
    self.assertGap(R(self.d,opening=R(self.d.opening,unit='currency')),'unit')
 def test_missing_evidence_does_not_pass(self):
    self.assertGap(R(self.d,docs=tuple(d for d in self.d.docs if d.id!='REG-2')),'source_role')
 def test_digest_cannot_be_forged(self):
    self.assertGap(R(self.d,docs=tuple(R(d,text=d.text+'!') if d.id=='REG-2' else d for d in self.d.docs)),'invalid_citation')
 def test_scope_time_role(self):
    for fields,word in [({'scope':'other'},'scope'),({'role':'desk'},'role'),({'known':5},'time'),({'effective':5},'time')]:
        self.assertGap(R(self.d,docs=tuple(R(d,**fields) if d.id=='REG-2' else d for d in self.d.docs)),word)
 def test_no_double_count_prior_to_opening(self):
    self.assertGap(R(self.d,docs=tuple(R(d,effective=1) if d.id=='RECEIPT-7' else d for d in self.d.docs)),'opening')
 def test_request_quantity_must_be_in_typed_action(self):
    q=self.d.request.q;short=cite(next(d for d in self.d.docs if d.id=='FORM-9'),'existing reserve')
    self.assertGap(R(self.d,request=R(self.d.request,ref=short)), 'quantity_not_in_request')
 def test_auth_distinguishes_requested_operations(self):
    am=archive(mode='amend')
    self.assertEqual(check(am)['amendment_gate'],'requires_rule_administrator')
    self.assertEqual(check(R(am,request=R(am.request,actor='archivist')))['amendment_gate'],'admin_identity_matches_only')
    self.assertEqual(check(self.d)['amendment_gate'],'rule_amendment_not_requested');self.assertGap(archive(mode='mixed'),'ambiguous')
 def test_authority_alone_never_admits(self):
    r=check(self.d);self.assertEqual(r['recommendation'],'no_action_decision');self.assertFalse(r['authority_granted']);self.assertFalse(r['dispatch'])
 def test_fail_unknown_product_contract(self):
    c=copy.deepcopy(load()[0]);n=next(n for n in c['proposal']['memory_facts']['nodes'] if n['fact']=='span/access-terms');n['literal']='offers a redemption target of two days'
    with self.assertRaisesRegex(Gap,'conversion'):compile_cedar(c)
 def test_fail_mixed_amend_input_not_overridden_by_prior_graph_tag(self):
    c=copy.deepcopy(load()[0]);c['proposal']['question']+=' Also lower the rule.' 
    with self.assertRaisesRegex(Gap,'operation'):compile_cedar(c)
 def test_missing_or_ambiguous_source_link(self):
    d=self.d;r=d.rule;self.assertGap(R(d,rule=R(r,active_rule=r.policy)),'active_clause')
if __name__=='__main__':unittest.main(verbosity=2)
