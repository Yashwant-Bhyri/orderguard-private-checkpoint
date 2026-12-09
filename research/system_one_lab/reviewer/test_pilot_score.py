"""Tests use published DEVELOPMENT labels only; never open the reviewer partition."""
import copy, json, tempfile, unittest
from pathlib import Path
from pilot_score import index, score, readsealed, sha, validate_and_grade
B=Path(__file__).resolve().parent.parent/'data_pilot'/'frozen'
class TestPilot(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.d=index((B/'model_inputs'/'development_inputs.jsonl').read_bytes())
        cls.k=index((B/'scoring'/'development_key.jsonl').read_bytes())
        cls.o={i:{'case_id':i,'affected_book':k['affected_book'],'verdict':k['accepted_verdicts'][0],
          'citations':[{'id':g[0]['id'],'quote':g[0]['quote']} for g in k['required_evidence_groups']]} for i,k in cls.k.items()}
    def test_fixture_oracle(self):
        r=score(self.d,self.k,self.o);self.assertEqual(r['cases'],32);self.assertEqual(r['both_arms_grounded_correct'],16)
    def test_no_citations(self):
        p=copy.deepcopy(self.o)
        for row in p.values():row['citations']=[]
        r=score(self.d,self.k,p);self.assertEqual(r['counts']['acceptable_verdict'],32);self.assertLess(r['counts']['grounded_verdict'],32)
    def test_always_pass(self):
        p=copy.deepcopy(self.o)
        for row in p.values():row['verdict']='proceed'
        self.assertGreater(score(self.d,self.k,p)['counts']['permissive_on_nonpermissive'],0)
    def test_always_hold(self):
        p=copy.deepcopy(self.o)
        for row in p.values():row['verdict']='hold'
        self.assertEqual(score(self.d,self.k,p)['counts']['eligible_grounded_permit'],0)
    def test_missing_rows(self):
        r=score(self.d,self.k,{});self.assertEqual(r['cases'],32);self.assertEqual(r['counts']['present'],0)
    def test_corrupt_input(self):
        c=copy.deepcopy(next(iter(self.d.values())));k=self.k[c['case_id']];c['events'][0]['recorded']='2099-01-01T00:00:00Z'
        with self.assertRaises(ValueError):validate_and_grade(c,k,self.o[k['case_id']])
    def test_fabricated_extra(self):
        p=copy.deepcopy(self.o);i=next(iter(self.d));p[i]['citations'].append({'id':'fake','quote':'not in evidence'})
        g=validate_and_grade(self.d[i],self.k[i],p[i]);self.assertTrue(g['unsupported_citation']);self.assertFalse(g['grounded_verdict'])
    def test_wrong_scope(self):
        i=next(iter(self.d));p={**self.o[i],'affected_book':'other'}
        self.assertFalse(validate_and_grade(self.d[i],self.k[i],p)['grounded_verdict'])
    def test_seal(self):
        with tempfile.TemporaryDirectory() as wd:
            f=Path(wd)/'bundle';f.write_bytes(b'x')
            with self.assertRaises(ValueError):readsealed(f,sha(b'y'))
if __name__=='__main__':unittest.main()
