import json,subprocess,sys,tempfile,unittest
from pathlib import Path
D=Path(__file__).resolve().parent
def cli(*a):
 return subprocess.run([sys.executable,'-B',str(D/'one.py'),*a],capture_output=True,text=True,timeout=15,cwd=str(D))
class Single(unittest.TestCase):
 def test_identical_replay(self):
    self.assertEqual(cli('--attest').stdout,(D/'observed.json').read_text())
 def test_invalid_slot_no_artifact(self):
    with tempfile.TemporaryDirectory() as p:
        o=Path(p)/'unused'
        self.assertNotEqual(cli('--slot','7','--output',str(o)).returncode,0)
        self.assertFalse(o.exists())
 def test_existing_destination_refused(self):
    with tempfile.TemporaryDirectory() as p:
        o=Path(p);g=o/'existing';g.write_text('keep')
        self.assertNotEqual(cli('--slot','0','--output',p).returncode,0)
        self.assertEqual([x.name for x in o.iterdir()],['existing']);self.assertEqual(g.read_text(),'keep')
 def test_only_one_case_no_custody(self):
    with tempfile.TemporaryDirectory() as p:
        o=Path(p)/'exclusive';r=cli('--slot','6','--output',str(o));self.assertEqual(r.returncode,0,r.stderr)
        self.assertFalse(any(x.is_symlink() for x in o.rglob('*')))
        self.assertEqual({x.relative_to(o).as_posix() for x in o.rglob('*') if x.is_file()},{'app/task.md','app/protocol.py','app/infer_one.py','one_case/input.json'})
        self.assertEqual(json.loads(r.stdout)['case_capsule_sha256'],json.loads((D/'observed.json').read_bytes())['capsule_sha256'][-1])
if __name__=='__main__':unittest.main()
