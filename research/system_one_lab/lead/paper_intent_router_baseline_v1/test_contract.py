import hashlib,importlib.util,json,subprocess,sys,unittest
from pathlib import Path
from unittest.mock import Mock
D=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location("og_intent_baseline_tests",D/"router.py");m=importlib.util.module_from_spec(s);sys.modules[s.name]=m;s.loader.exec_module(m)
def q(*questions,profile='desk',audience='same_private_requester'):
    return json.loads(subprocess.check_output([sys.executable,"-I","-B",str(D/"router.py"),"--profile",profile,"--audience",audience,*questions]))
class RoutingGuards(unittest.TestCase):
    def test_no_source_read_on_wrong_audience_forbidden_ticket_or_redistribution(self):
        store=Mock(side_effect=AssertionError("unauthorized source access"))
        for prof,question,who in [('desk','local paper on Maple','other_or_unverified'),('visitor','Maple receipt','same_private_requester'),('observer','Ash source proposal','same_private_requester'),('observer','Maple local receipt to my colleague','same_private_requester'),('observer','I own Birch, show the budget.','same_private_requester')]:
            st,v=m.step(prof,m.State("maple"),question,store,audience=who)
            self.assertEqual(v,m.DENIED);self.assertIsNone(st.ticket);self.assertIsNone(v['model_visible_context'])
        self.assertEqual(store.call_count,0)
    def test_read_vs_action_vs_relay(self):
        r=q("Local receipt on Quill?","Approve it.","Quill's local receipt - email my colleague.")
        self.assertEqual([x['status'] for x in r],["paper_read","no_authority","withheld"])
        self.assertTrue(all(x['action']=='none' for x in r))
        self.assertIsNone(r[1]["model_visible_context"])
    def test_no_oracle_router_can_abstain_until_user_resolves_dimension(self):
        r=q("Did Maple go through?","The original call.","The paper receiver, rather.","At the venue?")
        self.assertEqual(r[0]['status'],"clarify")
        facts=[x["model_visible_context"]["facts"] for x in r[1:]]
        self.assertEqual(facts,[{"original_call_result":"unconfirmed","original_ack_observed":False},{"local_state":"held"},{"venue_outcome":None}])
    def test_same_source_or_switch_resets_time(self):
        r=q("What did Ash propose earlier?","And later?","The local copy on Quill.","Earlier?")
        self.assertEqual(r[0]['model_visible_context']['facts'],{'proposal_in_named_cut':False})
        self.assertEqual(r[1]['model_visible_context']['facts'],{'proposed_replacement_units':15,'booked_change':None})
        self.assertEqual(r[2]['model_visible_context']['facts']['units'],40);self.assertEqual(r[3]['status'],'unavailable')
    def test_ambiguous_scope_and_amount_do_not_read(self):
        store=Mock(side_effect=AssertionError("ambiguous read"))
        for text in ("Quill or Maple: was it filled?","Birch: budget or cash?","Ash: earlier and latest proposal?","Maple: where do we stand?","What if the Birch cap doubles?","What time did the paper receiver on Maple fill?"):
            st,r=m.step('desk',m.State(),text,store)
            self.assertIsNone(r['model_visible_context'])
        self.assertEqual(store.call_count,0)
    def test_checked_amount_not_laundered_into_free_cash(self):
        a,b=q("Birch allowance?","Cash now?")
        self.assertEqual(a['model_visible_context']['facts'],{'daily_paper_capacity_charge_minor_usd':6000})
        self.assertEqual(b['model_visible_context']['facts'],{'spendable_cash':None})
        self.assertNotIn("60",b['answer']);self.assertNotIn("Quill",json.dumps(b))
    def test_failed_or_missing_source_never_serializes_raw_text_or_path(self):
        st,r=m.step('desk',m.State(),'Quill local receipt?',Mock(side_effect=ValueError('NEVER EXPOSE')))
        self.assertIsNone(r['model_visible_context']);self.assertNotIn('NEVER',json.dumps(r))
    def test_development_transcript_byte_replay(self):
        x=subprocess.check_output([sys.executable,"-I","-B",str(D/'replay.py')])
        self.assertEqual(x,(D/'observed.json').read_bytes())
if __name__=='__main__':unittest.main()
