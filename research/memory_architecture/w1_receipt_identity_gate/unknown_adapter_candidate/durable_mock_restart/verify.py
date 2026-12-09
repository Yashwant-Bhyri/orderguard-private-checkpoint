"""Independent count oracle reads both SQLite files, not either component's memory or model."""
import hashlib,json,os,sqlite3,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
def call(prog,*args):
    proc=subprocess.run([sys.executable,'-B',str(HERE/prog),*(str(x) for x in args)],capture_output=True)
    if proc.returncode:raise RuntimeError(proc.stderr.decode())
    return json.loads(proc.stdout)
def query(p,sql):
    c=sqlite3.connect(f'file:{p}?mode=ro',uri=True)
    try:return c.execute(sql).fetchall()
    finally:c.close()
def run():
    g=(HERE/'expected.json').read_bytes();gh=hashlib.sha256(g).hexdigest()
    assert gh==(HERE/'EXPECTED.sha256').read_text().split()[0]
    records=[]
    for name,mode,action,verdict,counts in json.loads(g)['cases']:
        with tempfile.TemporaryDirectory(dir=HERE) as td:
            local=Path(td)/'caller.db'; remote=Path(td)/'receiver.db';old=remote
            call('service.py',remote,'init',json.dumps({'id':'receiver-one','mode':mode}))
            oldpid=call('caller.py',local,remote,'seed')
            assert oldpid['result']=='unresolved_lost_ack'
            assert query(local,"SELECT intent,status FROM jobs ORDER BY intent")==[('explicit-A','unresolved'),('explicit-B','enrolled')]
            assert query(old,'SELECT k FROM effects')==[('client-A',)] and query(old,'SELECT k FROM calls')==[('client-A',)]
            if action=='different_receiver':
                remote=Path(td)/'replacement.db';call('service.py',remote,'init',json.dumps({'id':'receiver-two','mode':mode}))
            if action=='missing_dedup':
                c=sqlite3.connect(remote);c.execute('DELETE FROM bindings');c.commit();c.close()
            y=call('caller.py',local,remote,action)
            assert y['pid']!=oldpid['pid'] and y['result']==verdict
            paths=[old] if remote==old else [old,remote]
            calls=[r for p in paths for r in query(p,'SELECT k,digest FROM calls ORDER BY n')]
            effects=[(k,json.loads(b)['book']) for p in paths for k,b in query(p,'SELECT k,body FROM effects ORDER BY n')]
            attempts=query(local,'SELECT k,digest,pid FROM attempts ORDER BY n')
            assert [(k,d) for k,d,p in attempts]==calls
            assert [len(calls),len(effects),len(attempts)]==counts
            assert attempts[0][-1]==oldpid['pid'] and (len(attempts)==1 or attempts[1][-1]==y['pid'])
            statuses=dict(query(local,'SELECT intent,status FROM jobs'))
            assert statuses['explicit-A']==('acknowledged' if action in ('retry','unsafe_blind_retry') and counts[0]==2 else 'unresolved')
            assert statuses['explicit-B']==('acknowledged' if action=='fresh_B' else 'enrolled')
            if action=='fresh_B': assert effects==[('client-A','A'),('client-B','B')]
            if action=='unsafe_blind_retry':assert effects==[('client-A','A')]*2
            records.append({'case':name,'result':verdict,'distinct_caller_processes':True,'prior_unknown_durable':True,'receiver_calls':len(calls),'caller_attempts':len(attempts),'economic_effects':effects,'after_jobs':statuses})
    print(json.dumps({'expected_sha256':gh,'scenarios':records,'observed':'seven safe controls; one deliberately unsafe comparator reproduced'},indent=2,sort_keys=True))
if __name__=='__main__':run()
