import json,tempfile,shutil,unittest
from pathlib import Path
from compile import packet,cb
from validate import check
B=Path(__file__).parent/'frozen'; q=json.loads((B/'custody/reviews.json').read_bytes())
def rec(i):return packet(B,q[i]['case_id'])[0]['records']
def changes(i,j):return [(a,b) for a,b in zip(rec(i),rec(j)) if a!=b]
class World(unittest.TestCase):
 def test_single_source_issue_date(self):
  d=changes(0,1);self.assertEqual(len(d),1);a,b=d[0];self.assertEqual(a['recorded_at'],b['recorded_at']);self.assertEqual(a['issuer'],b['issuer']);self.assertNotEqual(a['effective_at'],b['effective_at'])
  self.assertEqual({k for k in a if a[k]!=b[k]},{'effective_at','text','sha256'})
 def test_single_source_signer(self):
  d=changes(0,2);self.assertEqual(len(d),1);a,b=d[0];self.assertEqual(a['recorded_at'],b['recorded_at']);self.assertEqual(a['effective_at'],b['effective_at']);self.assertNotEqual(a['issuer'],b['issuer'])
 def test_single_source_bank_finality(self):
  d=changes(0,3);self.assertEqual(len(d),1);a,b=d[0];self.assertEqual(a['issuer'],b['issuer']);self.assertEqual(a['recorded_at'],b['recorded_at']);self.assertNotEqual(a['text'],b['text'])
 def test_disjoint_identical_documents(self):
  self.assertEqual(rec(5),rec(6));self.assertTrue(all(e['book']=='SABLE' for e in rec(6)))
 def test_early_no_later_sources(self):
  early=rec(4);self.assertTrue(all(e['recorded_at']<=q[4]['known_by'] for e in early));late=set(e['id'] for e in rec(0))-set(e['id'] for e in early);self.assertTrue(late)
 def test_integrity_error(self):
  with tempfile.TemporaryDirectory() as t:
   d=Path(t)/'x';shutil.copytree(B/'custody',d/'custody');m=next(e for e in rec(0) if e['source']=='fund-ledger')
   f=d/'custody/world/bodies/main'/m['relative_path'];f.write_text(f.read_text()+'tampered')
   with self.assertRaises(ValueError):packet(d,q[0]['case_id'])
 def test_author_calibration(self):
  r=check();self.assertEqual(r['disagreements'],[]);self.assertEqual(set(r['score'].values()),{7})
if __name__=='__main__':unittest.main()
