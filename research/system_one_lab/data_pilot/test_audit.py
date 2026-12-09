import unittest,tempfile,shutil,json
from pathlib import Path
from audit import summary
BASE=Path(__file__).parent/'frozen'
class PolicyAudit(unittest.TestCase):
 def test_reference_reproduces(self):
  self.assertEqual(summary(BASE)['world_roots'],32)
 def reject(self,change):
  with tempfile.TemporaryDirectory() as td:
   target=Path(td)/'s';shutil.copytree(BASE,target)
   change(target)
   with self.assertRaises(ValueError):summary(target)
 def edit(self,t,rel,fn):
  p=t/rel;rs=[json.loads(l) for l in p.read_text().splitlines()];fn(rs);p.write_text(''.join(json.dumps(r)+'\n' for r in rs))
 def test_label_leak(self):
  self.reject(lambda t:self.edit(t,'model_inputs/reviewer_inputs.jsonl',lambda r:r[0].update(verdict='hold')))
 def test_extra_event(self):
  self.reject(lambda t:self.edit(t,'model_inputs/development_inputs.jsonl',lambda r:r[0]['events'].append(r[0]['events'][0])))
 def test_bad_citation(self):
  self.reject(lambda t:self.edit(t,'scoring/development_key.jsonl',lambda r:r[0]['required_evidence_groups'][0][0].update(quote='unrelated')))
 def test_false_label(self):
  self.reject(lambda t:self.edit(t,'scoring/development_key.jsonl',lambda r:r[0].update(accepted_verdicts=['revise'] if r[0]['accepted_verdicts']!=['revise'] else ['hold'])))
 def test_spurious_edit(self):
  self.reject(lambda t:self.edit(t,'scoring/development_world.jsonl',lambda r:r[0].update(proposal='unrelated new request')))
if __name__=='__main__':unittest.main()
