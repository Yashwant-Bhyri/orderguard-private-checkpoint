import json,unittest
from pathlib import Path
from paper_review import review
ROWS=list(map(json.loads,Path(__file__).with_name('smoke_inputs.jsonl').read_text().splitlines()))
class PaperTest(unittest.TestCase):
 def outcome(self,idx,v=None,ident=None):
  c=ROWS[idx];r=review(c,{'case_id':ident or c['case_id'],'verdict':v} if v else None)
  self.assertEqual(r['authority'],'none');self.assertFalse(r['dispatches_supported'])
  self.assertEqual(r['model_evidence'],'not_measured')
  return r['paper_recommendation']
 def test_known_yes(self):self.assertEqual(self.outcome(0,'proceed'),'proceed')
 def test_model_can_hold(self):self.assertEqual(self.outcome(0,'hold'),'hold')
 def test_model_cannot_override(self):self.assertEqual(self.outcome(1,'proceed'),'investigate')
 def test_competing_restrictions(self):self.assertEqual(self.outcome(1,'ask_owner'),'hold')
 def test_no_vote(self):self.assertEqual(self.outcome(0),'investigate')
 def test_foreign_id(self):self.assertEqual(self.outcome(0,'proceed','unrelated'),'investigate')
 def test_invalid(self):self.assertEqual(self.outcome(0,'approve_anyway'),'investigate')
 def test_pending_bank_has_concrete_remedy_not_approval(self):
  c=ROWS[1];r=review(c,dict(case_id=c['case_id'],verdict='hold'));self.assertIn('bank confirmation',r['rule_derived_remediation']['next_step']);self.assertFalse(r['rule_derived_remediation']['automatic_release'])
