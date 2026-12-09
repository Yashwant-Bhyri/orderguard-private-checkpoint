import json,shutil,tempfile,unittest
from pathlib import Path
from admission import admit,sha,ORIGINAL_MANIFEST_PIN
from audit import PUB,canon,run
CASE='4a5ccfaf5b3531'
class Admission(unittest.TestCase):
 def tmp(self):
  t=tempfile.TemporaryDirectory();self.addCleanup(t.cleanup);p=Path(t.name)/'public';p.mkdir();shutil.copy(PUB/'manifest.json',p/'manifest.json');shutil.copytree(PUB/CASE,p/CASE);return p
 def pack(self,p):return json.loads((p/CASE/'packet.json').read_bytes())
 def ephemeral_repin(self,p,q):
  buf=canon(q);(p/CASE/'packet.json').write_bytes(buf)
  ms=json.loads((p/'manifest.json').read_bytes());row=next(m for m in ms if m['case_id']==CASE);row.update(packet_sha256=sha(buf),packet_bytes=len(buf));mbuf=canon(ms);(p/'manifest.json').write_bytes(mbuf);return sha(mbuf)
 def test_all_originals(self):
  b,n,p=run();self.assertEqual(len(b['results']),7);self.assertEqual(n,186);self.assertEqual(p,0)
 def test_missing_source_with_intact_packet(self):
  p=self.tmp();r=self.pack(p)['records'][0];(p/CASE/r['relative_path']).unlink();z=admit(p,CASE,ORIGINAL_MANIFEST_PIN);self.assertEqual(z['reason'],'declared_file_missing');self.assertEqual(z['evidence'],[])
 def test_same_size_wrong_bytes(self):
  p=self.tmp();r=self.pack(p)['records'][0];f=p/CASE/r['relative_path'];b=f.read_bytes();f.write_bytes(bytes([b[0]^1])+b[1:]);self.assertEqual(admit(p,CASE,ORIGINAL_MANIFEST_PIN)['reason'],'source_file_mismatch')
 def test_mutated_packet_old_external_pin(self):
  p=self.tmp();q=self.pack(p);q['records']=q['records'][:-1];(p/CASE/'packet.json').write_bytes(canon(q))
  self.assertEqual(admit(p,CASE,ORIGINAL_MANIFEST_PIN)['reason'],'packet_mismatch')
 def test_self_repin_does_not_authorize_caller_pin(self):
  p=self.tmp();q=self.pack(p);q['question']='Different request';self.ephemeral_repin(p,q);self.assertEqual(admit(p,CASE,ORIGINAL_MANIFEST_PIN)['reason'],'manifest_pin_mismatch')
 def test_extra_file_not_in_selected_mount(self):
  p=self.tmp();(p/CASE/'additional.txt').write_text('extra');self.assertEqual(admit(p,CASE,ORIGINAL_MANIFEST_PIN)['reason'],'unselected_files_in_case_mount')
 def test_caller_cut_mismatch(self):
  self.assertEqual(admit(PUB,CASE,ORIGINAL_MANIFEST_PIN,requested_known_by='2026-01-01T00:00:00Z')['reason'],'request_scope_or_cut_mismatch')
 def test_temporally_visible_not_effective_kept(self):
  # Temporary, deliberately pinned metadata-only control; not a claim about an original source document.
  p=self.tmp();q=self.pack(p);q['records'][0]['effective_at']='2030-01-01T10:00:00Z';id=q['records'][0]['id'];pin=self.ephemeral_repin(p,q);r=admit(p,CASE,pin)
  self.assertEqual(r['status'],'admitted_selected_set');self.assertEqual(next(e for e in r['evidence'] if e['id']==id)['temporal_class'],'known_not_yet_effective')
 def test_future_recorded_declines_even_when_newly_pinned(self):
  p=self.tmp();q=self.pack(p);q['records'][0]['recorded_at']='2030-01-01T10:00:00Z';pin=self.ephemeral_repin(p,q)
  self.assertEqual(admit(p,CASE,pin)['reason'],'source_not_known_by_cutoff')
if __name__=='__main__':unittest.main()
