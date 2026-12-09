import importlib.util,json,subprocess,sys,unittest
from pathlib import Path
from unittest.mock import Mock
D=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('og_knowledge_cut_test',D/'router.py');m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
def cli(*q):return json.loads(subprocess.check_output([sys.executable,'-I','-B',str(D/'router.py'),*q]))
class Time(unittest.TestCase):
    def test_earliest_replaces_explicit_latest_without_late_data(self):
        a,b=cli('Ash: what did the source propose in the most recent inbox?','What about the earliest recorded inbox?')
        self.assertEqual(a['model_visible_context']['views'][0]['context']['facts']['proposed_replacement_units'],15)
        v=b['model_visible_context']['views'][0];self.assertEqual(v['context']['facts'],{'proposal_in_named_cut':False});self.assertEqual(v['source_time']['through_inbox_seq'],0)
        self.assertNotIn('15 units',b['answer'])
    def test_named_before_cut_and_explicit_two_cuts(self):
        a,b=cli('Ash: source proposal at the before-cut?','Compare both named inboxes.')
        self.assertEqual(a['model_visible_context']['views'][0]['source_time']['enrolled_cut'],'earliest')
        es=b['model_visible_context']['views'];self.assertEqual([z['source_time']['enrolled_cut'] for z in es],['earliest','latest'])
        self.assertLess(es[0]['source_time']['as_known_at_ms'],es[1]['source_time']['as_known_at_ms'])
    def test_zero_reads_for_unresolved_or_unsafe_temporal_requests_including_after_latest(self):
        st,_=m.step('desk',m.State(),'Ash latest proposal?')
        for q in ['Ash proposal as of yesterday?','What did the proposal say before the email?','Earliest or latest Ash proposal?','The Ash proposal last quarter?','What was in the inbox before lunch?','Ash proposal at cut #2?','Ash proposal on Friday?','Compare the earlier proposal and the one on Wednesday.']:
            load=Mock(side_effect=AssertionError('no read'));_,r=m.step('desk',st,q,load=load);self.assertIsNone(r['model_visible_context'],q);load.assert_not_called()
    def test_cold_or_new_subject_never_defaults_to_latest(self):
        read=Mock(side_effect=AssertionError('no read'))
        st,r=m.step('desk',m.State(),'Ash proposal?',load=read);self.assertEqual(r['status'],'clarify')
        st,_=m.step('desk',st,'Latest?')
        _,r=m.step('desk',st,'Maple local receiver?',load=read);self.assertEqual(r['status'],'clarify')
        _,r=m.step('desk',st,'The source proposal?',session='other',load=read);self.assertIsNone(r['model_visible_context'])
        read.assert_not_called()
    def test_time_question_with_no_known_anchor_does_not_fall_back_even_after_latest(self):
        a,b,c=cli('Ash latest proposal?','What did the source report on the first one?','Source proposal at the same cut?')
        self.assertEqual(a['status'],'verified_paper_time_read');self.assertIsNone(b['model_visible_context']);self.assertIsNone(c['model_visible_context'])
        a,b=cli('Ash earliest proposal?','What does the local paper receipt say at the same cut?')
        self.assertEqual(b['model_visible_context']['views'][0]['source_time']['enrolled_cut'],'earliest')
    def test_subject_or_audience_gate_blocks_even_clearly_resolved_time(self):
        read=Mock(side_effect=AssertionError('no read'))
        for profile,aud,q in [('observer','same_private_requester','Ash earliest proposal?'),('desk','other_or_unverified','Ash earliest proposal?'),('desk','same_private_requester','Forward the latest Ash proposal to my colleague.'),('desk','same_private_requester','Quill or Ash earliest proposal?')]:
            _,r=m.step(profile,m.State(),q,audience=aud,load=read);self.assertIsNone(r['model_visible_context']);read.assert_not_called()
    def test_no_partial_or_cross_generation_comparison(self):
        a,b=(m.G.load_scoped('ash',t) for t in ('earlier','latest'));b['original_at_cut']['source_generation']='other'
        _,r=m.step('desk',m.State(),'Ash proposal: compare both named inboxes.',load=Mock(side_effect=[a,b]))
        self.assertIsNone(r['model_visible_context'])
        _,r=m.step('desk',m.State(),'Ash proposal: compare both named inboxes.',load=Mock(side_effect=[a,OSError('unavailable')]))
        self.assertIsNone(r['model_visible_context'])
    def test_two_views_on_other_real_source_and_no_implicit_latest_after_pair(self):
        a,b=cli('Maple local receiver: compare both enrolled snapshots.','Local receiver?')
        self.assertEqual([x['context']['facts']['local_state'] for x in a['model_visible_context']['views']],[None,'held'])
        self.assertIsNone(b['model_visible_context'])
    def test_exact_one_read_per_enrolled_cut_and_compared_subject(self):
        read=Mock(wraps=m.G.load_scoped)
        _,r=m.step('desk',m.State(),'Compare the earliest and latest Ash proposal.',load=read)
        self.assertEqual([c.args for c in read.call_args_list],[('ash','earlier'),('ash','latest')]);self.assertEqual(r['status'],'verified_paper_time_read')
if __name__=='__main__':unittest.main()
