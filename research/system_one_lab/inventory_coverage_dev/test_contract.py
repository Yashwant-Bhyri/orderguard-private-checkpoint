import copy,json,unittest
from pathlib import Path
from audit import audit
from publisher import issue,InvalidRegistry
from trust_boundary import run
from verify import check
from wire import digest
B=Path(__file__).parent/'frozen'
class Contract(unittest.TestCase):
 def setUp(self):
  self.A=json.loads((B/'trusted/06-after-revision-complete.json').read_bytes());self.p=json.loads((B/'returned/06-after-revision-complete.json').read_bytes());self.src=json.loads((B/'issuer/full_synthetic_catalog.json').read_bytes())
 def test_all_saved_cli_cases(self):
  res=audit(B);self.assertEqual((res['verified_complete'],res['not_proven']),(7,14))
 def test_owner_omission_is_not_solved_by_hash(self):
  self.assertEqual(run(B)['omitted_source_if_caller_trusts_wrong_registry'],161)
 def test_orphan_correction(self):
  xs=[r for r in self.src if not (r['id']=='receipt-81' and r['rev']==1)]
  with self.assertRaises(InvalidRegistry):issue(xs,self.A['query'])
 def test_ambiguous_duplicate_revision(self):
  r=next(x for x in self.src if x['id']=='receipt-81' and x['rev']==2)
  with self.assertRaises(InvalidRegistry):issue(self.src+[r],self.A['query'])
 def test_broken_chain(self):
  for r in self.src:
   if r['id']=='receipt-81' and r['rev']==2:r['previous_sha256']='0'*64
  with self.assertRaises(InvalidRegistry):issue(self.src,self.A['query'])
 def test_invalid_posting_kind_must_not_disappear(self):
  for r in self.src:
   if r['id']=='loan-19':r['kind']='unmapped'
  with self.assertRaises(InvalidRegistry):issue(self.src,self.A['query'])
 def test_preopening_overlap_cannot_be_rolled_forward(self):
  for r in self.src:
   if r['id']=='loan-19':r['effective_at']='2025-05-25T12:00:00Z'
  with self.assertRaises(InvalidRegistry):issue(self.src,self.A['query'])
 def test_no_pin_no_result(self):
  p=self.p
  self.assertIsNone(check(self.A['query'],None,p['receipt'],p['opening'],p['postings'])['on_hand'])
 def test_zero_qty_is_distinct_from_no_proof(self):
  o=dict(self.p['opening'],qty=0,source_text='Fresh empty physical count.');receipt=dict(self.p['receipt'],opening={'id':o['id'],'rev':o['rev'],'sha256':digest(o)},posting_refs=[])
  self.assertEqual(check(self.A['query'],digest(receipt),receipt,o,[])['on_hand'],0)
if __name__=='__main__':unittest.main()
