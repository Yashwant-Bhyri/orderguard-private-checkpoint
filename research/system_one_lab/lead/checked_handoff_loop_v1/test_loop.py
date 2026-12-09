import copy,json,os,sqlite3,subprocess,sys,tempfile,unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import loop as l
PY=sys.executable
def run(*args):
 r=subprocess.run([PY,'-B',str(l.D/'loop.py'),*args],capture_output=True,text=True,timeout=12,check=True)
 return json.loads(r.stdout)
def cli(file,store):
 return run('--reason','inventory','--paper-store',store,'--budget-db',str(file))
class TestLoop(unittest.TestCase):
 def test_recovered_and_receipt(self):
    o=l.demo()['enrolled'];self.assertEqual(o['before']['checked']['status'],'unavailable');self.assertEqual(o['after']['checked']['values']['on_hand'],144)
    self.assertEqual(o['before']['checked']['known_at'],o['after']['checked']['known_at']);self.assertEqual(o['enrolled_locator']['source_ref']['sha256'],o['read_receipt']['row_sha256']);self.assertIsNone(o['substantive_decision']);self.assertEqual(o['authorization'],'not_determined')
 def test_bad_delivery_values_null(self):
    r=l.demo()
    for n,why in [('wrong_scope','inadmissible_posting'),('missing','membership_mismatch'),('repeated','duplicate_returned_posting')]:
        with self.subTest(n=n):
            o=r[n];self.assertEqual(o['status'],'stopped_unresolved');self.assertEqual(o['read_receipt']['verifier_reason'],why);self.assertEqual(o['after']['checked']['values'],{});self.assertEqual(o['lookup_calls_this_invocation'],1)
 def test_no_general_tool(self):
    for n in ['runtime','other_business_fact']:
        h=l.incoming(n);s=l.FixedPaperStore('enrolled');db=sqlite3.connect(':memory:');r=l.run(h,s,db);self.assertEqual(s.calls,[]);self.assertEqual(r['original_handback'],h);self.assertEqual(r['status'],'not_routed');self.assertEqual(db.execute("select count(*) from sqlite_master").fetchone()[0],0);db.close()
 def test_changed_scope_and_freetext_do_not_authorize(self):
    for key,sub in [('scope','Cairn Archives/South'),('known_at','2050-01-01'),('next_step','Freeform lookup request')]:
        h=l.incoming('inventory')
        if key=='next_step':h['gaps'][0][key]=sub
        else:h[key]=sub
        s=l.FixedPaperStore('enrolled');db=sqlite3.connect(':memory:');r=l.run(h,s,db);self.assertEqual(r['lookup_calls_this_invocation'],0);self.assertEqual(s.calls,[]);self.assertEqual(r['status'],'not_routed');db.close()
 def test_separate_process_no_retry_after_miss(self):
    with tempfile.TemporaryDirectory() as t:
        f=Path(t)/'local.sqlite';a=cli(f,'missing');b=cli(f,'enrolled')
        self.assertEqual(b['prior_result'],a);self.assertEqual(b['lookup_calls_this_invocation'],0);self.assertEqual(b['prior_result']['after']['checked']['values'],{})
 def test_competing_processes_total_one(self):
    with tempfile.TemporaryDirectory() as t:
        f=Path(t)/'local.sqlite'
        with ThreadPoolExecutor(max_workers=2) as pool:
            result=list(pool.map(lambda _:cli(f,'enrolled'),range(2)))
        self.assertEqual(sum(r['lookup_calls_this_invocation'] for r in result),1)
        self.assertTrue(any(r['status']=='registry_balance_recovered' for r in result));self.assertTrue(any(r['status'] in ['replay_no_lookup','reserved_outcome_unknown'] for r in result))
 def test_loss_after_reservation_stops(self):
    with tempfile.TemporaryDirectory() as t:
        f=Path(t)/'local.sqlite'
        code="import loop as l,sqlite3,sys,os\nclass Abrupt:\n def read(self,*a): os._exit(54)\nl.run(l.incoming('inventory'),Abrupt(),sqlite3.connect(sys.argv[1]))"
        r=subprocess.run([PY,'-B','-c',code,str(f)],cwd=l.D,timeout=7)
        self.assertEqual(r.returncode,54);again=cli(f,'enrolled');self.assertEqual(again['lookup_calls_this_invocation'],0);self.assertEqual(again['status'],'reserved_outcome_unknown')
 def test_byte_exact_readback(self):
    r=subprocess.run([PY,'-B',str(l.D/'loop.py'),'--demo'],capture_output=True,check=True)
    self.assertEqual(r.stdout,(l.D/'observed.json').read_bytes())
if __name__=='__main__':unittest.main()
