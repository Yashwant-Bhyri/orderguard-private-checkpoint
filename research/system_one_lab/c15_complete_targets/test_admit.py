import json,subprocess,sys,tempfile,unittest
from pathlib import Path
import admit as a
class CompleteTargets(unittest.TestCase):
    def cli(self,n,*more):
        r=subprocess.run([sys.executable,"-B",str(a.HERE/"admit.py"),"--max-len",str(n),"--require-all",*more],capture_output=True)
        return r.returncode,r.stdout,json.loads(r.stdout)
    def test_real_operators_cutoff_and_missing_eos(self):
        for n,stored,code,kept in [(525,"partial",2,0),(533,"boundary",2,1),(665,"complete",0,2)]:
            ret,b,r=self.cli(n)
            self.assertEqual((ret,r["kept"]),(code,kept));self.assertEqual(b,(a.HERE/(stored+".json")).read_bytes())
        row=json.loads((a.HERE/"partial.json").read_bytes())["decisions"][0]
        self.assertEqual((row["native_would_keep"],row["retained_target_tokens"],row["required_target_tokens"]),(True,7,15))
        _,_,no_eos=self.cli(532)
        self.assertEqual((no_eos["decisions"][0]["retained_target_tokens"],no_eos["decisions"][0]["reason"]),(14,"partial_target_at_cutoff"))
    def test_candidate_exact_and_tokenizer_contract(self):
        reference=(a.PRIOR/a.P.FILE).read_bytes();r=json.loads(reference.splitlines()[0])
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)/"candidate.jsonl";rows=[]
            for answer in ['{"status":','{"matching_primary_ids":[],"status":"not_established"}']:
                r["messages"][-1]["content"]=answer;rows.append(json.dumps(r))
            p.write_text("\n".join(rows)+"\n")
            ret,_,x=self.cli(665,"--data",str(p))
            self.assertEqual((ret,x["by_reason"]),(2,{"invalid_finite_json_answer":1,"answer_differs_from_enrolled_exact_target":1}))
            ret,_,x=self.cli(665,"--tokenizer-dir",d)
            self.assertEqual((ret,x["by_reason"]),(2,{"unknown_tokenizer_contract":2}))
            p.write_bytes(b"");ret,_,x=self.cli(665,"--data",str(p));self.assertEqual((ret,x["rows"]),(2,0))
        self.assertEqual((a.PRIOR/a.P.FILE).read_bytes(),reference)
if __name__=="__main__":unittest.main()
