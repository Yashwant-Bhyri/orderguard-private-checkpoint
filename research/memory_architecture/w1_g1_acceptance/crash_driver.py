"""Test only scratch candidate. Deliberately SIGKILL isolated child PIDs we spawn; parent/store untouched."""
from paired_writer_driver import fresh_command,snapshot,D
import argparse,hashlib,json,os,signal,sqlite3,subprocess,sys,time
def main():
 ap=argparse.ArgumentParser();ap.add_argument('new_dir');a=ap.parse_args()
 if not a.new_dir.isidentifier():raise ValueError('simple new folder required')
 storage=D/a.new_dir;storage.mkdir(exist_ok=False);db=storage/'fixture.sqlite';entry=D.parent/'w1_g1_binding_candidate/candidate.py'
 h=lambda b:hashlib.sha256(b).hexdigest();digest=h(entry.read_bytes());scope=dict(tenant='G1-T',book='F0')
 def call(op,req):return fresh_command(entry,db,op,dict(scope,**req))
 call('admin',dict(op='init',incarnation='crash-fixture',cap_cents=8900,position_cents=2400,now_ms=1000))
 for val in (False,True,False,True,False,True):call('admin',dict(op='authority',active=val))
 call('admin',dict(op='quote',price_cents=100,asof_ms=900,max_age_ms=100))
 vector=call('read',{})['vector'];assert vector['authority_gen']==7 and vector['pending_gen']==0
 def req(id):return dict(scope,request_id=id,units=39,expected=vector,evidence_ref='synthetic-pointer-not-an-authority')
 def spawn(request,fd=subprocess.PIPE):
  p=subprocess.Popen([sys.executable,'-B',str(entry),str(db),'admit'],stdin=subprocess.PIPE,stdout=fd,stderr=subprocess.PIPE)
  p.stdin.write((json.dumps(request)+'\n').encode());p.stdin.close();p.stdin=None;return p
 def locked_open(pid):
  deadline=time.monotonic()+1.5
  while time.monotonic()<deadline:
   s=subprocess.run(['/usr/sbin/lsof','-Fpn','-a','-p',str(pid),str(db.resolve())],capture_output=True,text=True,timeout=1)
   if ('n'+str(db.resolve())) in s.stdout.splitlines():return True
  return False
 initial=snapshot(db);assert len(initial['data']['decisions'])==0
 gate=sqlite3.connect(db.resolve().as_uri()+'?mode=rw',uri=True,isolation_level=None,timeout=3)
 p=None
 try:
  gate.execute('BEGIN IMMEDIATE');p=spawn(req('kill-before-commit'))
  assert locked_open(p.pid) and p.poll() is None
  pre_pid=p.pid;before_kill_ns=time.monotonic_ns();p.kill();before_rc=p.wait(timeout=3);before_stdout=p.stdout.read();assert before_rc==-signal.SIGKILL and before_stdout==b''
 finally:
  gate.rollback();gate.close()
  if p and p.poll() is None:p.kill();p.wait(timeout=3)
 pre=snapshot(db);before_inspected_ns=time.monotonic_ns();assert len(pre['data']['decisions'])==len(pre['data']['reservations'])==0
 rfd,wfd=os.pipe();os.set_blocking(wfd,False);p=None;sentinel=b'x'*4096;count=0
 try:
  # Fill a pipe before launching the candidate so no application acknowledgement can reach our reader.
  while True:
   try:count+=os.write(wfd,sentinel)
   except BlockingIOError:break
  while True:
   try:count+=os.write(wfd,b'x')
   except BlockingIOError:break
  os.set_blocking(wfd,True);post_req=req('kill-after-commit');p=spawn(post_req,fd=wfd);os.close(wfd);wfd=-1
  deadline=time.monotonic()+3;post=None
  while time.monotonic()<deadline:
   trial=snapshot(db);data=trial['data']
   if len(data['reservations'])==len(data['decisions'])==1:
    post=trial;break
   if p.poll() is not None:break
   time.sleep(.004)
  assert post is not None and p.poll() is None,'not proven after commit while ack withheld'
  assert post['data']['reservations'][0]['request_id']=='kill-after-commit' and post['data']['reservations'][0]['cents']==3900
  after_commit_seen_ns=time.monotonic_ns();post_pid=p.pid;p.kill();after_rc=p.wait(timeout=3);assert after_rc==-signal.SIGKILL
  got=bytearray()
  while True:
   b=os.read(rfd,8192)
   if not b:break
   got+=b
  assert len(got)==count and not got.strip(b'x'),'an actual candidate byte entered the pipe; do not claim no acknowledgement'
 finally:
  if p and p.poll() is None:p.kill();p.wait(timeout=3)
  if wfd>=0:os.close(wfd)
  os.close(rfd)
 reopened=snapshot(db);post_reopened_ns=time.monotonic_ns();assert reopened['data']==post['data']
 same=fresh_command(entry,db,'admit',post_req);changed=fresh_command(entry,db,'admit',dict(post_req,units=38));final=snapshot(db)
 assert same['status']=='replayed' and same['verdict']=='ALLOW' and not same['new_reservation']
 assert changed['status']=='conflict' and not changed['new_reservation']
 assert final['data']==reopened['data'] and h(entry.read_bytes())==digest
 for state in (initial,pre,post,reopened,final):assert state['integrity']=='ok'
 report=dict(label='SCRATCH_CANDIDATE_CRASH_WINDOW_ONLY',entrypoint_sha256=digest,precommit=dict(os_pid=pre_pid,kill_requested_ns=before_kill_ns,read_after_process_exit_ns=before_inspected_ns,kill_rc=before_rc,os_observed_open_while_writer_excluded=True,stdout_bytes=len(before_stdout),durable_decisions=len(pre['data']['decisions']),durable_reservations=len(pre['data']['reservations'])),postcommit_preack=dict(os_pid=post_pid,committed_row_seen_live_ns=after_commit_seen_ns,read_after_process_exit_ns=post_reopened_ns,kill_rc=after_rc,child_alive_when_independent_SQL_saw_commit=True,pipe_prefill_bytes=count,candidate_stdout_bytes_delivered=0,decisions_after_restart=1,reservations_after_restart=1,reserved_cents=3900,identical_retry=same['status'],same_retry_new_effect=same['new_reservation'],changed_payload=changed['status'],state_identical_after_retries=True),boundary='Injected loss on local scratch SQLite candidate; process crashes only. Not native paper/Memory, power loss, mid-SQL rollback, signed authority, receiver finality or independent safety certification.')
 (storage/'report.json').write_text(json.dumps(report,indent=2)+'\n');(storage/'direct_states.json').write_text(json.dumps(dict(precommit_after_kill=pre,postcommit_before_kill=post,after_restart=reopened,after_retries=final),indent=2)+'\n');print(json.dumps(report,indent=2))
if __name__=='__main__':main()
