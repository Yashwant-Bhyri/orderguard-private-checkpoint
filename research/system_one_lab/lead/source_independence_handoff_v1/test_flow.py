import copy,json,os,sqlite3,subprocess,sys,tempfile,unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
import flow as f
def cli(path,cut,delivery='enrolled'):
 r=subprocess.run([sys.executable,'-B',str(f.D/'flow.py'),'--cut',cut,'--journal',str(path),'--delivery',delivery],capture_output=True,timeout=12,check=True);return json.loads(r.stdout)
class T(unittest.TestCase):
 @classmethod
 def setUpClass(c):c.snap=f.demo()
 def test_evidence_change(self):
    early,dup,late,dup2,historical=self.snap['enrolled'];a=early['outcome'];b=late['outcome']
    self.assertEqual(a['outlet_to_root']['enrolled:physical-hand-count']['citing_outlets'],['morning-brief','catalogue-desk']);self.assertEqual(a['requested_id'],'camera')
    self.assertEqual(a['reportable_claim'],None);self.assertEqual(b['reportable_claim'],a['query']);self.assertEqual(b['reportable_claim']['value'],4);self.assertEqual(b['published_original_known_at'],'2025-02-06T09:24:00Z');self.assertEqual(b['gap_status'],'specific_gap_closed')
    self.assertEqual(a['request_id'],b['request_id']);self.assertEqual(a,historical['outcome']);self.assertEqual(sum(r['requests_created'] for r in self.snap['enrolled']),1);self.assertEqual(sum(r['lookup_calls'] for r in self.snap['enrolled']),1)
    self.assertEqual(len(set(x['family'] for x in b['supporting_primaries'])),2);self.assertEqual(b['other_properties'],'not_established');self.assertEqual(b['authority'],'not_evaluated');self.assertEqual(b['real_world_truth'],'not_adjudicated')
 def test_same_or_absent_not_progress(self):
    for scenario in ('same_steward','absent'):
        x=self.snap[scenario];self.assertEqual(x[2]['outcome']['gap_status'],'still_unresolved');self.assertEqual(x[2]['outcome']['reportable_claim'],None);self.assertEqual(x[3]['lookup_calls'],0);self.assertEqual(x[2]['outcome'],x[3]['outcome'])
 def test_changed_claim_or_outlet_count_does_not_execute(self):
    for mod in ('different_metric','invented_family','different_authority'):
        db=sqlite3.connect(':memory:');s=f.Station();f.run(db,'early',f.payload('early'),s);p=f.payload('later')
        if mod=='different_metric':p['typed_observation_evidence']['query']['metric']='sterility'
        elif mod=='invented_family':p['root_qualified_input']['sources']=['enrolled:steward','enrolled:another-outlet']
        else:p['authority']='granted'
        r=f.run(db,'later',p,s);self.assertEqual(s.calls,0);self.assertEqual(r['outcome']['label'],'unsupported_or_changed_input');db.close()
 def test_later_without_original_request(self):
    db=sqlite3.connect(':memory:');s=f.Station();r=f.run(db,'later',f.payload('later'),s);self.assertEqual(r['lookup_calls'],0);self.assertEqual(r['outcome']['label'],'no_enrolled_open_request');db.close()
 def test_replays_concurrent_and_failed_after_restart(self):
    with tempfile.TemporaryDirectory() as t:
        db=Path(t)/'journal';a=cli(db,'early')
        with ThreadPoolExecutor(2) as ex:rows=list(ex.map(lambda _:cli(db,'later','absent'),range(2)))
        self.assertEqual(sum(x['lookup_calls'] for x in rows),1);self.assertEqual(cli(db,'later')['outcome']['reportable_claim'],None);self.assertEqual(cli(db,'early')['outcome'],a['outcome'])
 def test_exact_operator_output(self):
    z=subprocess.run([sys.executable,'-B',str(f.D/'flow.py'),'--demo'],capture_output=True,check=True,timeout=15)
    self.assertEqual(z.stdout,(f.D/'observed.json').read_bytes())
if __name__=='__main__':unittest.main()
