import json,subprocess,sys,unittest
from pathlib import Path
from adapter import review,sha,canon
from demo import run,fact,start,end,later
B=Path(__file__).parent;s=json.loads((B/'fixture.json').read_bytes())
class C09(unittest.TestCase):
 def test_saved_observations(self):
  r,_,_=run();self.assertEqual(canon(r),(B/'observed.json').read_bytes())
 def test_deadline_equality(self):
  due=review(s,'North-gallery',start,'2026-12-14T20:30:00Z');self.assertEqual(due['state'],'review_due')
  self.assertEqual(review(s,'North-gallery',start,'2026-12-14T20:29:59Z')['state'],'not_yet_due')
 def test_future_ack_is_not_known(self):
  a=json.loads((B/'paper_inbox_ack.json').read_bytes())['acks'][0]
  r=review(s,'North-gallery',start,'2026-12-15T14:59:59Z',[],[a]);self.assertEqual(r['state'],'review_due')
 def test_ack_wrong_instance(self):
  bad=fact('North-gallery','candidate_ack',end,{'occurrence_id':'previous-occurrence','status':'paper_inbox_recorded'},'paper-review-inbox')
  self.assertEqual(review(s,'North-gallery',start,later,[],[bad])['state'],'review_due')
 def test_discharge_proof_wrong_revision(self):
  bad=fact('North-gallery','review_discharge',end,{'rule_id':'paper-north-review-42-v1','revision':'obsolete','status':'review_complete'},'paper-collections-registrar')
  rr=review(s,'North-gallery',start,later,[bad],[]);self.assertEqual((rr['completion'],rr['state']),('unknown','review_due'))
 def test_no_matching_trusted_receipt_bundle_digest(self):
  r=subprocess.run([sys.executable,'-B',str(B/'adapter.py'),'--scope','North-gallery','--paper-after',start,'--paper-through',later,'--snapshot',str(B/'fixture.json'),'--receipts',str(B/'paper_inbox_ack.json'),'--trusted-receipts-sha256','0'*64],capture_output=True)
  self.assertNotEqual(r.returncode,0);self.assertTrue(r.stderr.startswith(b'unsupported:'));self.assertEqual(r.stdout,b'')
if __name__=='__main__':unittest.main()
