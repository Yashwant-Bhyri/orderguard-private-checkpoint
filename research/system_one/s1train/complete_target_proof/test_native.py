import ast,json,subprocess,unittest
from pathlib import Path
import verify
import replay_predecessor as old
H=Path(__file__).resolve().parent
class TrainerIntegration(unittest.TestCase):
    def test_real_cli_and_legacy_evidence(self):
        result=verify.run()
        # The archived hash identifies the exact prior trainer; optional source admission legitimately
        # changes that file. Preserve the old capture, comparing all legacy observations and helper hash.
        prior=json.loads((H/"observed.json").read_bytes())
        self.assertEqual(prior.pop("real_trainer_sha256"),"b6969f59a171674f4cf6c80ef258a4d57a01d7e05b3181213a6190c1f21b362c")
        self.assertEqual(result.pop("real_trainer_sha256"),verify.sha(verify.TRAIN.read_bytes()))
        self.assertEqual(result,prior)
        previous=old.run()
        self.assertEqual((json.dumps(previous,sort_keys=True,indent=2)+"\n").encode(),(H/"historical.json").read_bytes())
    def test_legacy_encode_and_dataset_statements_unchanged(self):
        base=ast.parse(subprocess.check_output(["git","-C",str(verify.ROOT),"cat-file","blob",old.OLD]))
        now=ast.parse(verify.TRAIN.read_bytes())
        fn=lambda tree,name:next(node for node in tree.body if getattr(node,"name",None)==name)
        self.assertEqual(ast.dump(fn(base,"encode")),ast.dump(fn(now,"encode")))
        assignments=lambda body:[ast.dump(n) for n in body if isinstance(n,ast.Assign) and len(n.targets)==1 and getattr(n.targets[0],"id",None) in ("rows","data")]
        branch=next(n for n in fn(now,"main").body if isinstance(n,ast.If) and ast.unparse(n.test)=="not strict")
        self.assertEqual(assignments(fn(base,"main").body),assignments(branch.body))
if __name__=="__main__":unittest.main()
