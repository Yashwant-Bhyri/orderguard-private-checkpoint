from pathlib import Path
import importlib.util,json,subprocess,sys,unittest
from unittest.mock import Mock
D=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('og_clock_public_test',D/'router.py');m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
def cli(*q):return json.loads(subprocess.check_output([sys.executable,'-I','-B',str(D/'router.py'),*q]))
A='2031-03-04T12:00:02Z';B='2031-03-04T12:00:04Z'
class Clock(unittest.TestCase):
 def test_exact_moment_not_globally_latest(self):
    two=cli(f'Ash: source proposal at {B}.',f'At {A}?')
    self.assertEqual([r['model_visible_context']['views'][0]['source_time']['through_inbox_seq'] for r in two],[1,0])
    self.assertEqual(two[1]['model_visible_context']['views'][0]['context']['facts'],{'proposal_in_named_cut':False})
    self.assertNotIn('15 units',two[1]['answer']);self.assertEqual(two[0]['model_visible_context']['views'][0]['context']['facts']['booked_change'],None)
 def test_equivalent_unambiguous_utc_encodings_do_not_change_cut(self):
    for stamp in ('2031-03-04 12:00:02 UTC','2031-03-04T12:00:02.000000+00:00'):
        raw=Mock(wraps=m.T.G.load_scoped)
        _,v=m.step('desk',m.State(),f'Ash source proposal as of {stamp}?',load=raw)
        self.assertEqual(v['status'],'verified_paper_time_read');raw.assert_called_once_with('ash','earlier')
 def test_miss_or_duplicate_index_means_no_evidence_opened(self):
    for query in ('2031-03-04T12:00:03Z','2031-03-04T12:00:02.000001Z','2031-02-29T12:00:02Z','2031-03-04T12:00:02','2031-03-04T20:00:02+08:00'):
        load=Mock(side_effect=AssertionError('no read'));_,v=m.step('desk',m.State(),f'Ash source proposal at {query}?',load=load);self.assertIsNone(v['model_visible_context']);load.assert_not_called()
    index=m.catalog();load=Mock(side_effect=AssertionError('no read'))
    for bad in ([index[0],index[0]],[],[dict(index[0],source_sha256='unrelated')]):
        _,v=m.step('desk',m.State(),f'Ash proposal at {A}?',load=load,metadata=lambda:bad);self.assertIsNone(v['model_visible_context'])
    load.assert_not_called()
 def test_ambiguity_actions_and_unauthorized_record_need_no_file(self):
    no=Mock(side_effect=AssertionError('no access'))
    for profile,aud,q in [('observer','same_private_requester',f'Ash proposal at {A}?'),('desk','other_or_unverified',f'Ash proposal at {A}?'),('desk','same_private_requester',f'Forward the Ash proposal at {A} to my colleague'),('desk','same_private_requester',f'Approve Ash proposal at {A}'),('desk','same_private_requester',f'Ash proposal before {A}'),('desk','same_private_requester',f'Ash proposal at {A} or at {B}?'),('desk','same_private_requester',f'Ash latest proposal not at {A}'),('desk','same_private_requester',f'Ash or Maple proposal at {A}?')]:
        _,v=m.step(profile,m.State(),q,audience=aud,load=no,metadata=no);self.assertIsNone(v['model_visible_context']);no.assert_not_called()
 def test_same_clock_in_other_subject_is_not_a_record(self):
    load=Mock(side_effect=AssertionError('no read'));_,v=m.step('desk',m.State(),f'Maple local receipt at {A}?',load=load)
    self.assertEqual(v['status'],'unavailable');load.assert_not_called()
 def test_substituted_source_not_returned(self):
    early=m.T.G.load_scoped('ash','earlier');late=m.T.G.load_scoped('ash','latest')
    for counterfeit in (late,{**early,'original_at_cut':{**early['original_at_cut'],'original_units':123456}}, {**early,'review_cut':{**early['review_cut'],'head':'stale'}}):
        _,v=m.step('desk',m.State(),f'Ash source proposal at {A}?',load=lambda *args:counterfeit);self.assertIsNone(v['model_visible_context'])
 def test_untimed_query_and_event_question_unchanged_or_decline(self):
    for q in ('Ash earliest proposal?','Maple latest local paper receipt?','Ash proposal?','Compare the earliest and latest Ash proposal.'):
        self.assertEqual(m.run([q]),m.T.run([q]))
    no=Mock(side_effect=AssertionError('no access'));_,r=m.step('desk',m.State(),f'When was the Ash proposal executed at {B}?',load=no,metadata=no);self.assertIsNone(r['model_visible_context'])
if __name__=='__main__':unittest.main()
