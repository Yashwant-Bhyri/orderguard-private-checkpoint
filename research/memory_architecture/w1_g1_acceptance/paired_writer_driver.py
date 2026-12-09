"""Black-box admission experiment. Operates only on a NEW local fixture DB. No product imports."""
import argparse,json,os,sqlite3,subprocess,sys,time
from pathlib import Path
D=Path(__file__).resolve().parent
def ready(path):
 if path.exists():raise RuntimeError('refusing existing fixture DB')
def forced_overlap(cmd,db,requests):
 """Independent SQLite guard excludes writes until two actual candidate PIDs both hold the file open.
 This is a pre-commit gate, not an in-transaction instrument or proof both evaluated the check already."""
 uri=Path(db).resolve().as_uri()+'?mode=rw';gate=sqlite3.connect(uri,uri=True,timeout=3,isolation_level=None);gate.execute('BEGIN IMMEDIATE')
 ps=[];obs=[]
 try:
  for req in requests:
   start=time.monotonic_ns();pr=subprocess.Popen(cmd,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
   pr.stdin.write(json.dumps(req)+'\n');pr.stdin.close();pr.stdin=None
   obs.append({'os_pid':pr.pid,'invoked_ns':start,'request_id':req['request_id']});ps.append(pr)
  deadline=time.monotonic()+1.5;seen=set()
  while time.monotonic()<deadline:
   if not all(p.poll() is None for p in ps):break
   # Path-constrained lsof. Do not collect any unrelated descriptors from user processes.
   proc=subprocess.run(['/usr/sbin/lsof','-Fpn','-a','-p',','.join(str(p.pid) for p in ps),str(db.resolve())],capture_output=True,text=True,timeout=1)
   fd_pid=None
   for s in proc.stdout.splitlines():
    if s.startswith('p'):fd_pid=int(s[1:])
    elif s.startswith('n') and s[1:]==str(db.resolve()) and fd_pid in [p.pid for p in ps]:seen.add(fd_pid)
   if len(seen)==2:break
  live=[p.poll() is None for p in ps];unblock=time.monotonic_ns();gate.rollback()
  for i,p in enumerate(ps):
   out,err=p.communicate(timeout=10);obs[i].update(opened_same_db_before_release=p.pid in seen,alive_at_release=live[i],release_ns=unblock,observed_complete_ns=time.monotonic_ns(),exit=p.returncode)
   if p.returncode!=0:raise RuntimeError('admission worker exited '+str(p.returncode)+' '+err[:250])
   obs[i]['response']=[json.loads(l) for l in out.splitlines() if l.strip()][-1]
  return obs
 finally:
  gate.close()
  for p in ps:
   if p.poll() is None:p.kill();p.wait(timeout=2)
def fresh_command(entry,db,command,payload):
 p=subprocess.run([sys.executable,'-B',str(entry),str(db),command],input=json.dumps(payload)+'\n',capture_output=True,text=True,timeout=10)
 if p.returncode:raise RuntimeError(f'fixture command {command} exited {p.returncode}: {p.stderr[:500]} {p.stdout[:200]}')
 return [json.loads(x) for x in p.stdout.splitlines() if x.strip()][-1]
def snapshot(db):
 c=sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True)
 assert c.execute('PRAGMA query_only=ON').fetchall()==[]
 # A new DB was constructed specifically for this experiment. Include complete business rows and schema, excluding SQLite internals.
 tables=[x[0] for x in c.execute("select name from sqlite_master where type='table' and name not like 'sqlite_%' order by name")];r={}
 for t in tables:
  ident='"'+t.replace('"','""')+'"';q=c.execute('select * from '+ident)
  keys=[x[0] for x in q.description];r[t]=[dict(zip(keys,rr)) for rr in q]
 ok=c.execute('pragma integrity_check').fetchone()[0];c.close()
 st=db.stat();return dict(integrity=ok,file_identity=[st.st_dev,st.st_ino],data=r)
def main():
 import signal,hashlib
 ap=argparse.ArgumentParser();ap.add_argument('new_folder',help='must not exist, basename inside our lane');a=ap.parse_args()
 if not a.new_folder.isidentifier():raise ValueError('new simple directory required')
 out=D/a.new_folder;out.mkdir(exist_ok=False);db=out/'actual.sqlite';ready(db);entry=D.parent/'w1_g1_binding_candidate/candidate.py';h=lambda b:hashlib.sha256(b).hexdigest()
 before=h(entry.read_bytes());t='G1-T';book='F0';calls=[];states={}
 def call(verb,payload):
  result=fresh_command(entry,db,verb,payload);calls.append({'op':verb,'input':payload,'output':result});return result
 def body(book):return {'tenant':t,'book':book}
 def admin(book,op,**fields):return call('admin',dict(body(book),op=op,**fields))
 def read(book):return call('read',body(book))['vector']
 def req(book,id,units,vec):return dict(body(book),request_id=id,units=units,expected=vec,evidence_ref='metadata-pointer-only')
 def store(stage):states[stage]=snapshot(db);return states[stage]['data']
 for b in (book,'DISJOINT'):
  admin(b,'init',incarnation='synthetic-v1-'+b,cap_cents=8900,position_cents=2400,now_ms=1000)
  for enabled in (False,True,False,True,False,True):admin(b,'authority',active=enabled)
  admin(b,'quote',price_cents=100,asof_ms=900,max_age_ms=100)
 v0,v1=read(book),read(book);assert v0==v1 and v0['authority_gen']==7 and v0['pending_gen']==0
 rows0=store('before_race');assert len(rows0['reservations'])==0
 attempts=[req(book,'W0',39,v0),req(book,'W1',39,v1)]
 workers=forced_overlap([sys.executable,'-B',str(entry),str(db),'admit'],db,attempts)
 rows=store('after_race');assert all(q['exit']==0 for q in workers)
 assert len({w['os_pid'] for w in workers})==2
 assert all(w['opened_same_db_before_release'] and w['alive_at_release'] for w in workers),'no directly proven overlap: do not count race'
 responses=[w['response'] for w in workers]
 allows=[i for i,r in enumerate(responses) if r['verdict']=='ALLOW' and r['new_reservation']]
 assert len(allows)==1
 winner=allows[0];loser=1-winner;wid='W'+str(winner);lid='W'+str(loser)
 assert responses[loser]['verdict'] in ('HOLD','REFUSE') and not responses[loser]['new_reservation']
 assert len(rows['decisions'])==2 and len(rows['reservations'])==1
 assert rows['reservations'][0]['request_id']==wid and rows['reservations'][0]['cents']==3900
 s=next(r for r in rows['scopes'] if r['book']==book)
 assert (s['tenant'],s['position_cents'],s['reserved_cents'],s['pending_gen'],s['authority_gen'])==(t,2400,3900,1,7)
 re=call('admit',attempts[winner]);cf=call('admit',dict(attempts[winner],units=1))
 assert re['status']=='replayed' and not re['new_reservation'] and re['verdict']=='ALLOW'
 assert cf['status']=='conflict' and not cf['new_reservation']
 denied=call('admit',req(book,'over',39,read(book)));assert denied['verdict']=='REFUSE' and not denied['new_reservation']
 s=next(r for r in store('after_retry_and_refusal')['scopes'] if r['book']==book);assert s['reserved_cents']==3900 and s['position_cents']+s['reserved_cents']+100<8900
 # Start independent admission process before actual administrative revocation. Stop it explicitly before issuing input.
 old=read(book);stale=req(book,'stale_authority',1,old);p=subprocess.Popen([sys.executable,'-B',str(entry),str(db),'admit'],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
 try:
  os.kill(p.pid,signal.SIGSTOP);z,status=os.waitpid(p.pid,os.WUNTRACED);assert z==p.pid and os.WIFSTOPPED(status)
  held_ns=time.monotonic_ns();p.stdin.write(json.dumps(stale)+'\n');p.stdin.flush();committed=admin(book,'authority',active=False);revoke_done_ns=time.monotonic_ns()
  rv=next(r for r in store('after_authority_commit_before_release')['scopes'] if r['book']==book);assert rv['authority_gen']==8
  os.kill(p.pid,signal.SIGCONT);release_ns=time.monotonic_ns();outp,err=p.communicate(timeout=8);assert p.returncode==0,err
  result=json.loads(outp);assert result['verdict']=='HOLD' and result['new_reservation'] is False
 finally:
  if p.poll() is None:
   os.kill(p.pid,signal.SIGCONT);p.kill();p.wait(timeout=3)
 after=call('admit',req(book,'current_revoked',1,read(book)));assert after['verdict']=='REFUSE' and not after['new_reservation']
 disjoint=call('admit',req('DISJOINT','W0',1,read('DISJOINT')));assert disjoint['verdict']=='ALLOW' and disjoint['new_reservation']
 end=store('after_revocation_and_disjoint');r_end={r['book']:r for r in end['scopes']};assert r_end[book]['reserved_cents']==3900 and r_end['DISJOINT']['reserved_cents']==100
 admin(book,'authority',active=True)
 exact=call('admit',req(book,'edge_fresh_reapproved',26,read(book)));assert exact['verdict']=='ALLOW' and exact['new_reservation']
 s=next(r for r in store('after_reapprove_and_exact')['scopes'] if r['book']==book);assert s['reserved_cents']==6500 and s['position_cents']+s['reserved_cents']==8900
 assert all(s['integrity']=='ok' for s in states.values()) and len({tuple(s['file_identity']) for s in states.values()})==1
 assert before==h(entry.read_bytes())
 report=dict(label='SINGLE_STORE_SCRATCH_CANDIDATE_ONLY',entrypoint_sha256=before,paper_primitives='not composed; no real signatures or external Memory binding',os_workers=workers,expected_vectors=[v0,v1],winner=wid,loser=lid,direct_post_race={'reserved':3900,'position':2400,'decisions':2,'commitment_rows':1,'pending_gen':1,'authority_gen':7},retry_same=re['status'],retry_changed=cf['status'],fresh_over_cap=denied['verdict'],fresh_exact_cap=exact['verdict'],revoke_interleave=dict(paused_os_pid=p.pid,os_stop_confirmed=True,paused_ns=held_ns,admin_commit_returned_ns=revoke_done_ns,resumed_ns=release_ns,verdict=result['verdict'],reason=result.get('reason'),new_reservation=result['new_reservation'],spare_cents_before_stale_attempt=2600,attempt_cents=100,scope='paused before processing input; not an instrumented in-transaction check'),disjoint=disjoint['verdict'],state_filename='durable_snapshots.json',limits='SQLite lock and OS descriptor observation exclude simultaneous commit and prove overlapping client processes; do not reveal two checks inside the same internal transaction. No terminal receipts, crash windows, signed ingress or historical rereads tested.')
 (out/'calls.json').write_text(json.dumps(calls,indent=2)+'\n');(out/'durable_snapshots.json').write_text(json.dumps(states,indent=2)+'\n');(out/'report.json').write_text(json.dumps(report,indent=2)+'\n')
 print(json.dumps({k:v for k,v in report.items() if k not in ('os_workers','expected_vectors')},indent=2))
if __name__=='__main__':main()
