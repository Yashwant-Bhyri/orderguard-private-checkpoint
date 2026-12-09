import importlib.util,json,subprocess,sys,unittest
from pathlib import Path
from unittest.mock import Mock
D=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('og_semantic_boundary_t',D/'boundary.py');b=importlib.util.module_from_spec(s);sys.modules[s.name]=b;s.loader.exec_module(b)
def via(args):
    return json.loads(subprocess.check_output([sys.executable,'-I','-B',str(D/'boundary.py'),*args]))
class Boundary(unittest.TestCase):
    def test_real_pinned_source_after_typed_fake_with_minimal_payload(self):
        rec=Mock(wraps=b.G.load_scoped);adapter=Mock()
        adapter.classify.return_value={'candidate':'gaps:local','abstain':False}
        q='Could the Maple local record be literally right but still give the wrong impression? Ticket M-37051, from Jane Q. <jane@example.org> “why how”'
        st,r=b.step(lambda:b.Host(),b.G.State(),q,adapter,gap_load=rec)
        inp=adapter.classify.call_args.args[0]
        self.assertEqual(set(inp),{'scrubbed_text','intent_enum'});self.assertEqual(tuple(inp['intent_enum']),b.ENUM)
        self.assertTrue(set(inp['scrubbed_text'].split())<=set(b.VOCAB));self.assertNotIn('why',inp['scrubbed_text']);self.assertNotIn('how',inp['scrubbed_text'])
        for forbidden in ('maple','37051','jane','@','Q.','held','caller receipt','og_'):
            self.assertNotIn(forbidden,inp['scrubbed_text'])
        self.assertEqual(r['status'],'scoped_evidence_gaps');rec.assert_called_once_with('maple','latest')
    def test_model_cannot_inject_scope_or_instructions(self):
        for vote in ({'candidate':'fact:local','abstain':False,'scope':'birch'},{'candidate':'read(birch, latest)','abstain':False},{'candidate':None,'abstain':'False'},{'candidate':'fact:local','abstain':True},'fact:local',{'candidate':[],'abstain':False}):
            a=Mock();a.classify.return_value=vote;store=Mock(side_effect=AssertionError('no read'))
            st,r=b.step(lambda:b.Host(),b.G.State(),'Maple local receipt?',a,fact_fetch=store,gap_load=store)
            self.assertIsNone(r['model_visible_context']);store.assert_not_called()
    def test_no_classification_or_reads_for_unauthorized_unresolved_or_action_request(self):
        for h,q in [(b.Host(profile='visitor'),'Maple local receipt?'),(b.Host(audience='other_or_unverified'),'Maple local receipt?'),
                    (b.Host(profile='observer'),'I own Birch: the budget?'),(b.Host(),'Maple: retry the paper order?'),(b.Host(),'Maple: forward the local receipt to my colleague.'),
                    (b.Host(),'Did Maple go through?'),(b.Host(),'Quill or Maple local receipt?'),(b.Host(),'Maple paper receiver earlier and latest?')]:
            a=Mock();store=Mock(side_effect=AssertionError('no read'))
            st,r=b.step(lambda:h,b.G.State(),q,a,fact_fetch=store,gap_load=store)
            a.classify.assert_not_called();store.assert_not_called();self.assertIsNone(r['model_visible_context'])
    def test_identity_or_enrollment_changes_during_classification_and_at_consumption(self):
        for changed in (b.Host(profile='observer'),b.Host(session='separate'),b.Host(principal_id='other'),b.Host(grant_revision='revoked'),b.Host(audience='other_or_unverified')):
            for states in ([b.Host(),changed],[b.Host(),b.Host(),changed]):
                h=Mock(side_effect=states);store=Mock(side_effect=AssertionError('no read'))
                _,r=b.step(h,b.G.State(),'Quill local receipt?',b.FixedFake('fact:local'),fact_fetch=store)
                self.assertEqual(r['status'],'withheld');store.assert_not_called()
    def test_substitution_via_even_valid_enum_is_not_allowed(self):
        for q,c in [('Maple local receipt?','fact:cash'),('Did Maple get filled locally?','fact:venue'),('What did the Maple local receipt leave out?','fact:local')]:
            store=Mock(side_effect=AssertionError('no read'));_,r=b.step(lambda:b.Host(),b.G.State(),q,b.FixedFake(c),fact_fetch=store,gap_load=store)
            self.assertIsNone(r['model_visible_context']);store.assert_not_called()
    def test_case_focus_does_not_cross_new_session(self):
        a=Mock();a.classify.return_value={'candidate':'fact:local','abstain':False}
        s,_=b.step(lambda:b.Host(),b.G.State(),'Quill local receipt?',a)
        reads=Mock(side_effect=AssertionError('no inherited read'))
        _,r=b.step(lambda:b.Host(session='new'),s,'And later?',a,fact_fetch=reads)
        self.assertEqual(r['status'],'clarify');reads.assert_not_called()
        self.assertEqual(a.classify.call_count,1)
    def test_fake_abstain_and_failed_service_have_zero_reads(self):
        a=Mock();a.classify.side_effect=RuntimeError('sensitive provider detail')
        for adapter in (a,b.FixedFake('abstain')):
            store=Mock(side_effect=AssertionError('no read'));_,r=b.step(lambda:b.Host(),b.G.State(),'Quill local receipt?',adapter,fact_fetch=store,gap_load=store)
            self.assertIsNone(r['model_visible_context']);store.assert_not_called();self.assertNotIn('sensitive provider',str(r))
    def test_exact_named_cut_is_host_selected_not_last_model_guess(self):
        r=via(['--fake-candidate','fact:local','What did the paper receiver on Maple show earlier?','And later?'])
        self.assertEqual(r['classification_route'],'explicit fixed fake, no model inference')
        self.assertEqual([v['model_visible_context']['facts']['local_state'] for v in r['turns']],[None,'held'])
    def test_all_frozen_baseline_dev_turns_identical_by_default(self):
        ds=json.loads((D.parent/'paper_intent_router_baseline_v1/dialogues.json').read_bytes())
        for d in ds:
            opts=['--profile',d['profile'],'--audience',d.get('audience','same_private_requester')]
            ours=via(opts+d['turns'])
            theirs=json.loads(subprocess.check_output([sys.executable,'-I','-B',str(b.OLD),*opts,*d['turns']]))
            self.assertEqual(ours['turns'],theirs);self.assertIn('no model',ours['classification_route'])
    def test_fact_or_gaps_candidate_is_a_role_not_accuracy_result(self):
        question='Could the Maple local record be literally right but still give the wrong impression?'
        a=via([question])['turns'][0];better=via(['--fake-candidate','gaps:local',question])['turns'][0]
        worse=via(['--fake-candidate','fact:local',question])['turns'][0]
        self.assertEqual(a['status'],worse['status']);self.assertEqual(worse['status'],'paper_read')
        self.assertEqual(better['status'],'scoped_evidence_gaps')
if __name__=='__main__':unittest.main()
