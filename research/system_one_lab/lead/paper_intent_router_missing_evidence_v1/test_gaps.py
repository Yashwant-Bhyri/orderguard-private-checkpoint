import importlib.util,json,subprocess,sys,unittest
from pathlib import Path
from unittest.mock import Mock
D=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('og_gap_test_target',D/'router.py');m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
def cli(*qs,profile='desk',audience='same_private_requester'):
    return json.loads(subprocess.check_output([sys.executable,'-I','-B',str(D/'router.py'),'--profile',profile,'--audience',audience,*qs]))
class MissingEvidence(unittest.TestCase):
    def test_reported_miss_now_returns_three_missing_specifics_without_positive_facts(self):
        r=cli("What did the Maple paper receipt leave out?")[0]
        g=r['model_visible_context']['gaps']
        self.assertEqual([x['topic'] for x in g],['original_reply','venue','working'])
        self.assertTrue(all(x['would_require'] for x in g))
        self.assertNotIn('held',json.dumps(r).lower());self.assertNotIn('400',json.dumps(r))
    def test_latched_gap_mode_respects_named_historical_cut_then_exits(self):
        a,b,c=cli("What did the Maple paper receipt leave out?","And earlier?","The paper receiver rather.")
        self.assertNotIn('local',[x['topic'] for x in a['model_visible_context']['gaps']])
        self.assertIn('local',[x['topic'] for x in b['model_visible_context']['gaps']])
        self.assertEqual(c['status'],'paper_read');self.assertEqual(c['model_visible_context']['facts'],{'local_state':None})
    def test_known_absent_is_not_missing(self):
        a,b=cli("What did the Ash proposal leave out earlier?","And now?")
        self.assertIn('contained no proposal',a['model_visible_context']['supported_boundary'])
        self.assertIn('does contain a source proposal',b['model_visible_context']['supported_boundary'])
        self.assertEqual([g['topic'] for g in a['model_visible_context']['gaps']],['booked'])
        self.assertEqual([g['topic'] for g in b['model_visible_context']['gaps']],['booked'])
    def test_gate_before_evidence_on_invalid_or_ambiguous_question(self):
        store=Mock(side_effect=AssertionError('no read allowed'))
        for prof,who,q in [
            ('visitor','same_private_requester','What is missing from the Maple paper receipt?'),
            ('observer','same_private_requester','What does the Ash proposal leave out?'),
            ('desk','other_or_unverified','What does the Quill local record leave out?'),
            ('desk','same_private_requester','Forward what is missing from the Maple local record.'),
            ('desk','same_private_requester','Maple and Ash: what is missing from the local records?'),
            ('desk','same_private_requester','Maple: what is missing?'),
            ('desk','same_private_requester','What did the Maple record leave out? Retry it.'),
        ]:
            st,r=m.step(prof,m.State(),q,load=store,audience=who);self.assertIsNone(r['model_visible_context'])
        self.assertEqual(store.call_count,0)
    def test_source_failure_refuses_to_guess_fields(self):
        from unittest.mock import Mock
        store=Mock(side_effect=ValueError('sensitive source unavailable'))
        st,r=m.step('desk',m.State(),'What does the Maple local record leave out?',load=store)
        self.assertEqual(store.call_count,1);self.assertEqual(r['status'],'unavailable');self.assertIsNone(r['model_visible_context'])
        self.assertNotIn('sensitive',json.dumps(r))
    def test_quoted_fragment_does_not_reclassify_an_ordinary_question(self):
        r=cli('Quill: the heading says “unverified”; what does the local record say?')[0]
        self.assertEqual(r['status'],'paper_read')
    def test_empty_source_fact_does_not_support_an_unbounded_claim(self):
        x=cli('What is missing from Birch cash?')[0]
        self.assertEqual([z['topic'] for z in x['model_visible_context']['gaps']],['cash'])
        self.assertNotIn('60',json.dumps(x));self.assertIsNone(x['model_visible_context']['supported_boundary'])
    def test_native_dialogue_replay(self):
        b=subprocess.check_output([sys.executable,'-I','-B',str(D/'compare.py')]);self.assertEqual(b,(D/'observed.json').read_bytes())
        d=json.loads(b);self.assertEqual((d['unchanged_prior_turns'],d['prior_total_turns']),(32,32))
        self.assertEqual([t['turn'] for t in d['changes_on_previously_disclosed_residuals']],[3])
if __name__=='__main__':unittest.main()
