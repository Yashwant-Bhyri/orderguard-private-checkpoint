from pathlib import Path
import copy,hashlib,json,shutil,tempfile,unittest
from compile import build_packet,cb,H
from disjoint_control import packet
B=Path(__file__).parent/'frozen_r2'
def jj(f):return json.loads(f.read_bytes())
def public_copy(t):
 d=Path(t)/'dev';d.mkdir();shutil.copy(B/'dev/reviews.json',d/'reviews.json');shutil.copytree(B/'dev/world',d/'world');return d.parent
def qp(i,base=B):return build_packet(base,i,'full')[0]
class PaperWorld(unittest.TestCase):
 def test_calendar(self):
  ix=jj(B/'dev/world/source_index.json')['base']
  self.assertEqual(len(set(e['recorded_at'][:10] for e in ix.values())),168)
  r=next(x for x in ix.values() if x['source']=='custodian' and b'Murre advance booked: 40' in (B/'dev/world'/x['relative_path']).read_bytes());self.assertEqual(r['recorded_at'][5:7],'03')
 def test_earlier_view_does_not_get_future_backdated_correction(self):
  q=next(q for q in jj(B/'dev/reviews.json') if 'original Murre report' in q['question']);p=qp(q['case_id']);self.assertFalse(any('Correction for the March' in r['text'] for r in p['records']))
  ix=jj(B/'dev/world/source_index.json')['base'];f=next(e for e in ix.values() if e['source']=='depositary' and 'Correction for the March' in (B/'dev/world'/e['relative_path']).read_text());self.assertLess(f['effective_at'],q['known_by']);self.assertGreater(f['recorded_at'],q['known_by'])
 def test_scoped_export_no_wrong_book(self):
  for q in jj(B/'dev/reviews.json'):
   p=qp(q['case_id']);wrong=[r for r in p['records'] if r['book']!=q['book']]
   self.assertEqual([r['id'] for r in wrong],[q['read_grant']['target_id']] if q['read_grant'] else [])
 def test_exact_single_matched_source(self):
  p=qp('c259c72e1e6c01');q=qp('96d9a16a997400');self.assertEqual(p['question'],q['question']);self.assertEqual(p['known_by'],q['known_by'])
  a={r['id']:r for r in p['records']};b={r['id']:r for r in q['records']};self.assertEqual(a.keys(),b.keys())
  changed=[(a[i],b[i]) for i in a if a[i]!=b[i]];self.assertEqual(len(changed),1)
  first,second=changed[0];self.assertEqual([k for k in first if first[k]!=second[k]],['byte_span','sha256','text']) # provenance unchanged, content-derived fields differ
 def test_disjoint_same_packet_under_HAVEN_intervention(self):
  for mode in ['full','lexical']:
   a,sa=packet(B,False,mode);b,sb=packet(B,True,mode);self.assertEqual(cb(a),cb(b));self.assertEqual(sa['packet_sha256'],sb['packet_sha256'])
 def test_floor_intervention_known_before_disjoint_check(self):
  a,ax=packet(B,False,'full',intervention='floor');b,bx=packet(B,True,'full',intervention='floor');self.assertEqual(cb(a),cb(b))
  qa=qp('c259c72e1e6c01');qb=qp('96d9a16a997400');changes=[v for v,w in zip(qa['records'],qb['records']) if v!=w];self.assertEqual(len(changes),1)
  self.assertLess(changes[0]['recorded_at'],a['known_by']);self.assertEqual(a['known_by'],qa['known_by'])
 def test_grant_not_generalizable(self):
  with tempfile.TemporaryDirectory() as t:
   b=public_copy(t);p=b/'dev/reviews.json';qs=jj(p);q=next(q for q in qs if q['read_grant']);x=next(e for e in jj(b/'dev/world/source_index.json')['base'].values() if e['book']=='ECHO' and e['source']=='depositary');q['read_grant']['target_id']=x['id'];p.write_bytes(cb(qs))
   with self.assertRaises(ValueError):qp(q['case_id'],b)
 def test_mutated_source_rejected(self):
  with tempfile.TemporaryDirectory() as t:
   b=public_copy(t);ix=jj(b/'dev/world/source_index.json')['base'];r=next(e for e in ix.values() if e['book']=='HAVEN' and e['recorded_at']<'2025-02');f=b/'dev/world'/r['relative_path'];f.write_text(f.read_text()+'changed')
   with self.assertRaises(ValueError):qp('c259c72e1e6c01',b)
 def test_actual_export_and_hash(self):
  with tempfile.TemporaryDirectory() as t:
   dest=Path(t)/'export';p,s=build_packet(B,'c259c72e1e6c01','lexical',12,dest)
   self.assertEqual(s['packet_sha256'],H((dest/'packet.json').read_bytes()))
   for r in p['records']:self.assertEqual(H((dest/r['relative_path']).read_bytes()),r['sha256'])
if __name__=='__main__':unittest.main()
