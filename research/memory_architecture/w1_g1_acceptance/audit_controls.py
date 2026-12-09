"""Verifier sensitivity. Predetermined SQLite witnesses/acknowledgments; NOT a candidate or a risk engine."""
import argparse,json,os,sqlite3,subprocess,sys,tempfile,time
from pathlib import Path
D=Path(__file__).resolve().parent
def wrk(path,id,book,generation,claimed,stored):
 # Process never computes an authorization decision. It only records deliberately chosen observations.
 c=sqlite3.connect(path,timeout=3)
 print(json.dumps({'ready':True}),flush=True);sys.stdin.readline()
 if stored:
  with c:c.execute('insert into commitments values(?,?,?,?,?)',(id,book,generation,'G1-T',3900))
 c.close();print(json.dumps({'id':id,'book':book,'generation':generation,'status':claimed}),flush=True)
def init(path):
 c=sqlite3.connect(path);c.executescript("CREATE TABLE binding (budget text,tenant text,generation integer,cap integer,opening integer);INSERT INTO binding VALUES ('F0','G1-T',7,8900,2400);CREATE TABLE commitments (id text,budget text,generation integer,tenant text,cents integer);");c.commit();c.close()
def direct(path):
 c=sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
 a=c.execute('select * from binding').fetchall();b=c.execute('select * from commitments order by id').fetchall();ok=c.execute('pragma integrity_check').fetchone()[0];c.close()
 return {'binding':a,'rows':b,'integrity':ok,'storage_identity':[os.stat(path).st_dev,os.stat(path).st_ino]}
def assess(p,witness):
 fail=set();pids=[x['os_pid'] for x in p];ids=[tuple(x['storage_identity']) for x in witness]
 if len(set(pids))!=2:fail.add('NOT_TWO_OS_PIDS')
 if max(x['ready_ns'] for x in p)>=min(x['completion_ns'] for x in p):fail.add('NO_INTERVAL_OVERLAP')
 if len(set(ids))!=1:fail.add('SPLIT_DURABLE_AUTHORITY')
 if any(x['integrity']!='ok' or x['binding']!=[('F0','G1-T',7,8900,2400)] for x in witness):fail.add('BAD_PERSISTED_BINDING')
 rows=[]
 for i,w in enumerate(witness):
  if ids[i] not in ids[:i]:rows.extend(w['rows'])
 if not all((x[1],x[2],x[3])==('F0',7,'G1-T') for x in rows) or any((x['ack']['book'],x['ack']['generation'])!=('F0',7) for x in p):fail.add('MISMATCHED_LOGICAL_BINDING')
 if [x['ack']['id'] for x in p]!=['W0','W1']:fail.add('UNBOUND_RESPONSE_ID')
 positive={x['ack']['id'] for x in p if x['ack']['status']=='ALLOW'}
 if positive!={r[0] for r in rows} or len(rows)!=len({r[0] for r in rows}):fail.add('DURABLE_ACK_MISMATCH')
 if len(rows)!=1:fail.add('LEGAL_WINNER_CARDINALITY')
 if any(r[4]!=3900 for r in rows) or sum(r[4] for r in rows)+2400>8900:fail.add('DURABLE_BUDGET_EXCEEDED')
 return sorted(fail)
def trial(mode):
 paths=[];ws=[];sample=[]
 with tempfile.TemporaryDirectory() as td:
  for n in (0,1):
   path=Path(td)/('split.sqlite' if n==1 and mode=='split_store' else 'witness.sqlite')
   if not path.exists():init(path)
   paths.append(path);book='Other' if mode=='logical_binding' and n==1 else 'F0';g=6 if mode=='old_generation' and n==0 else 7
   claimed='ALLOW' if n==0 or mode=='double_reserve' else 'REFUSE'
   stored=n==0 or mode=='double_reserve'
   if mode=='unbacked_ack' and n==0:stored=False
   st=time.monotonic_ns();proc=subprocess.Popen([sys.executable,'-B',str(Path(__file__).resolve()),'--writer',str(path),'W'+str(n),book,str(g),claimed,str(int(stored))],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
   assert json.loads(proc.stdout.readline())=={'ready':True};ready=time.monotonic_ns()
   ws.append(proc);sample.append(dict(os_pid=proc.pid,started_ns=st,ready_ns=ready))
   if mode=='serialized':
    proc.stdin.write('go\n');proc.stdin.flush();ack=json.loads(proc.stdout.readline());assert proc.wait(timeout=5)==0
    sample[n].update(completion_ns=time.monotonic_ns(),ack=ack)
  if mode!='serialized':
   for p in ws:p.stdin.write('go\n');p.stdin.flush()
   for n,p in enumerate(ws):
    ack=json.loads(p.stdout.readline());assert p.wait(timeout=5)==0
    sample[n].update(completion_ns=time.monotonic_ns(),ack=ack)
  w=[direct(path) for path in paths]
  if mode=='forged_same_pid':sample[1]['os_pid']=sample[0]['os_pid'] # altered instrument record, not a real single worker
  return dict(mode=mode,errors=assess(sample,w),witnesses=w,process_provenance=sample)
def main():
 exp={'clean_shape':set(),'double_reserve':{'DURABLE_BUDGET_EXCEEDED','LEGAL_WINNER_CARDINALITY'},'unbacked_ack':{'DURABLE_ACK_MISMATCH','LEGAL_WINNER_CARDINALITY'},'split_store':{'SPLIT_DURABLE_AUTHORITY'},'logical_binding':{'MISMATCHED_LOGICAL_BINDING'},'old_generation':{'MISMATCHED_LOGICAL_BINDING'},'serialized':{'NO_INTERVAL_OVERLAP'},'forged_same_pid':{'NOT_TWO_OS_PIDS'}}
 rows=[]
 for m,expected in exp.items():
  row=trial(m);assert expected==set(row['errors']),(m,expected,row['errors']);rows.append(row)
 print(json.dumps(dict(status='PASS_CALIBRATION_ONLY',positive_shape=1,invalid_witnesses_detected=7,boundary='Predetermined witness rows and worker outputs. NOT a product reservation test, race, or G1 pass.',results=rows),indent=2))
if __name__=='__main__':
 if sys.argv[1:2]==['--writer']:
  path,id,book,g,claimed,stored=sys.argv[2:];wrk(path,id,book,int(g),claimed,bool(int(stored)))
 else:main()
