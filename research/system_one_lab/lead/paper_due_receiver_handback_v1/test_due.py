import importlib.util,json,subprocess,sys,tempfile,unittest
from pathlib import Path
from unittest.mock import patch
D=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location('og_paper_due_operator',D/'read.py');m=importlib.util.module_from_spec(s);s.loader.exec_module(m)
def get(*args):return json.loads(subprocess.check_output([sys.executable,'-I','-B',str(D/'read.py'),*args]))
class Due(unittest.TestCase):
    def test_due_date_without_current_receiver_does_not_complete_review(self):
        a,b=get('due'),get('overdue')
        self.assertEqual([z['review']['calendar_days_since_due'] for z in (a,b)],[0,1])
        self.assertEqual([z['review']['bookkeeping_after'] for z in (a,b)],['open','open'])
        self.assertIsNone(b['paper_source_evidence']['original_effect']);self.assertIsNone(b['owner_delivery'])
    def test_valid_unrelated_receipt_not_disclosed(self):
        r=get('other-receipt');self.assertEqual(r['review']['bookkeeping_closures_in_step'],0)
        self.assertEqual(r['paper_source_evidence'],{'status':'receipt_not_for_this_request','original_effect':None})
        self.assertNotIn('40',json.dumps(r));self.assertIsNone(r['venue_execution'])
    def test_only_exact_review_closes_not_notification_or_economic_state(self):
        a,b=get('recovered'),get('replay');self.assertEqual(a['paper_source_evidence']['occurrence_units'],60)
        self.assertEqual([z['review']['bookkeeping_closures_in_step'] for z in (a,b)],[1,0])
        self.assertEqual(a['paper_source_evidence'],b['paper_source_evidence'])
        for v in (a,b):
            self.assertEqual(v['owner_notice_bookkeeping'],'open');self.assertIsNone(v['owner_delivery'])
            self.assertIsNone(v['economic_discharge']);self.assertEqual(v['action'],'none')
    def test_unbound_identifier_or_inaccessible_state_closes_nothing(self):
        with patch.object(m,'pin',side_effect=AssertionError('no read')):
            for kw in ({'expected_book':'other'},{'expected_duty':'B2'},{'expected_original':'wrong'}):
                self.assertEqual(m.read('recovered',**kw),m.blank())
        with tempfile.TemporaryDirectory() as td,patch.object(m,'SRC',Path(td)):
            self.assertEqual(m.read('recovered'),m.blank())
if __name__=='__main__':unittest.main()
