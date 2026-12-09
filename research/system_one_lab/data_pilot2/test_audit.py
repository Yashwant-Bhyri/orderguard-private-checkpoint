import json,shutil,tempfile,unittest
from pathlib import Path
from audit import check
BASE=Path(__file__).parent/'frozen'
class Audit(unittest.TestCase):
 def mutate(self,file,change):
  with tempfile.TemporaryDirectory() as t:
   d=Path(t)/'data';shutil.copytree(BASE,d);p=d/file;rows=[json.loads(l) for l in p.read_text().splitlines()];change(rows[0]);p.write_text(''.join(json.dumps(r)+'\n' for r in rows)); 
   with self.assertRaises(ValueError):check(d)
 def test_reference(self): self.assertEqual(check(BASE)['unique_decisions'],48)
 def test_forbidden_field(self): self.mutate('inputs.jsonl',lambda r:r.update(expected='proceed'))
 def test_shifted_provenance(self): self.mutate('inputs.jsonl',lambda r:r['events'][0].update(source='public_filing'))
 def test_future(self): self.mutate('inputs.jsonl',lambda r:r['events'][0].update(recorded='2031-01-01T00:00:00Z'))
 def test_wrong_label(self): self.mutate('development_key.jsonl',lambda r:r.update(expected='unknown'))
 def test_unreported_intervention(self): self.mutate('development_key.jsonl',lambda r:r.update(single_changed_field=['fabricated']))
if __name__=='__main__':unittest.main()
