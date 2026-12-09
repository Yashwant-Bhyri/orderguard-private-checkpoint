"""Local reference caller; shut down and restarted between each seed and recovery."""
import hashlib,json,os,sqlite3,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'))
def sha(x):return hashlib.sha256(canon(x).encode()).hexdigest()
def service(path,op,arg):
    out=subprocess.run([sys.executable,'-B',str(HERE/'service.py'),str(path),op,canon(arg)],capture_output=True,check=True)
    return json.loads(out.stdout)
def fresh(book):
    return {'tenant':'sim','book':book,'intent':'explicit-'+book,'reservation':'r-'+book,'generation':1,'key':'client-'+book,'sku':'X','quantity':2,'price_cents':1000}
def run(local,remote,action):
    c=sqlite3.connect(local); c.row_factory=sqlite3.Row
    def submit(q,lose):
        with c:
            c.execute('INSERT INTO attempts(intent,k,digest,pid) VALUES (?,?,?,?)',(q['intent'],q['key'],sha(q),os.getpid()))
            c.execute("UPDATE jobs SET status='unresolved' WHERE intent=?",(q['intent'],))
        r=service(remote,'submit',{'request':q,'lose_ack':lose})
        if r['outcome']=='ack':
            if r['digest']!=sha(q) or r['key']!=q['key'] or r['id']!=contract['id']: raise RuntimeError('wrong ack binding')
            with c:c.execute("UPDATE jobs SET status='acknowledged' WHERE intent=?",(q['intent'],))
        return r
    try:
        if action=='seed':
            c.executescript('CREATE TABLE jobs(intent TEXT PRIMARY KEY,body TEXT,digest TEXT,contract TEXT,status TEXT); CREATE TABLE attempts(n INTEGER PRIMARY KEY,intent TEXT,k TEXT,digest TEXT,pid INTEGER);')
            # B is an independently pre-enrolled, disjoint explicit request; not a re-key of A.
            with c:
                for book in ('A','B'):
                    q=fresh(book); contract=service(remote,'inspect',{'key':q['key']})['contract']
                    c.execute('INSERT INTO jobs VALUES(?,?,?,?,?)',(q['intent'],canon(q),sha(q),canon(contract),'enrolled'))
            assert submit(fresh('A'),True)=={'outcome':'unknown'}
            return 'unresolved_lost_ack'
        q=fresh('B' if action=='fresh_B' else 'A')
        if action=='change':q['quantity']+=1
        if action=='new_key_same_intent':q['key']='invented-new-key'
        job=c.execute('SELECT * FROM jobs WHERE intent=?',(q['intent'],)).fetchone()
        if job is None or job['body']!=canon(q) or job['digest']!=sha(q):return 'blocked_request_binding'
        contract=json.loads(job['contract'])
        if action=='fresh_B':
            if job['status']!='enrolled':raise ValueError('not a new explicit intent')
            assert service(remote,'inspect',{'key':q['key']})['contract']==contract
            assert submit(q,False)['replay'] is False
            return 'new_distinct_acknowledged'
        if job['status']!='unresolved':raise ValueError('not an unresolved request')
        if action=='unsafe_blind_retry':
            # Deliberately wrong comparator, never entered on a safe route.
            assert submit(q,False)['replay'] is False;return 'UNSAFE_duplicate_effect'
        view=service(remote,'inspect',{'key':q['key']})
        if view['contract']!=contract:return 'held_contract_mismatch'
        if contract['mode']!='strong':return 'held_no_verified_contract'
        prior=view['prior']
        if (not prior or prior['digest']!=sha(q) or prior['stored_digest']!=sha(q) or prior['effect_key']!=q['key']):
            return 'held_missing_receipt_binding'
        r=submit(q,False)
        if r['replay'] is not True or r['effect']!=prior['effect']:raise AssertionError('known effect was not replayed')
        return 'confirmed_replay'
    finally:c.close()
if __name__=='__main__':print(canon({'result':run(*sys.argv[1:]),'pid':os.getpid()}))
