import json,subprocess,sys,unittest
from pathlib import Path
D=Path(__file__).resolve().parent
def cli(path,*args):return subprocess.check_output([sys.executable,'-I','-B',str(path/'read.py'),*args])
class Replay(unittest.TestCase):
 def test_actual_call(self):
    x=json.loads(cli(D,'target-replayed'));self.assertIs(x['receiver_call']['another_assertion_submitted_by_this_read'],False);self.assertEqual(x['local_record']['simulated_original_event']['seq'],3);self.assertFalse(x['receiver_call']['new_ledger_effect'])
 def test_other_views_are_byte_exact(self):
    for case in ('target-held','target-restarted','target-committed','other-request-issuer-declined','other-request-prior-approval'):
        self.assertEqual(cli(D,case),(D.parent/'native_recheck_v2'/(case+'.json')).read_bytes())
 def test_refuses_cross_scope(self):
    x=json.loads(cli(D,'target-replayed','--scope','other'));self.assertIsNone(x['subject']);self.assertIsNone(x['receiver_call'])
if __name__=='__main__':unittest.main()
