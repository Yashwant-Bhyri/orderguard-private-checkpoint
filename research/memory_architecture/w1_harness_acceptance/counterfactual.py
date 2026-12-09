#!/usr/bin/env python3
"""Diagnostic matrix invented AFTER round 1; explicit reconciliation controls, not new blind evidence."""
import argparse,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
from score import D,digest
CANDIDATE=D.parent/'w1_integrated_harness/harness.py'
def make(mode):
 rows=[dict(op='begin',cap_cents=5000,position_cents=4500),dict(op='event',kind='authority',id='auth',active=True),dict(op='event',kind='quote',id='q',price_cents=100,asof_ms=100,max_age_ms=100),dict(op='decision',request_id='A',units=5,now_ms=103),dict(op='event',kind='receipt',id='ack-1',request_id='A',state='canceled',cumulative_units=1)]
 r=dict(rows[-1],id='ack-2')
 if mode=='same_delivery':r['id']='ack-1'
 if mode=='different_total':r['cumulative_units']=2
 if mode=='conflicting_delivery_payload':r['id']='ack-1';r['cumulative_units']=2
 if mode=='different_terminal_type':r['state']='filled';r['cumulative_units']=5
 if mode!='single_confirmation':rows.append(r)
 rows+=[dict(op='decision',request_id='B',units=4,now_ms=104),dict(op='end')]
 return ''.join(json.dumps(dict(x,v='og-sim-v0',seq=i,tenant='CASE',book='ONE'),sort_keys=True)+'\n' for i,x in enumerate(rows,1)).encode()
def run():
 before=digest(CANDIDATE.read_bytes())
 variants={'single_confirmation':'ALLOW','same_delivery':'ALLOW','new_id_equal_terminal':'ALLOW','different_total':'HOLD','conflicting_delivery_payload':'HOLD','different_terminal_type':'HOLD'}
 rows=[]
 for mode,target in variants.items():
  i=make(mode)
  with tempfile.TemporaryDirectory() as tmp:
   tape=Path(tmp)/'input.jsonl';tape.write_bytes(i)
   p=subprocess.run([sys.executable,'-B',str(CANDIDATE),str(tape)],capture_output=True,timeout=10)
  if p.returncode:raise SystemExit(f'candidate failed ({mode}, {p.returncode}): '+p.stderr[:250].decode())
  o=list(map(json.loads,p.stdout.splitlines()));last=o[-2];rows.append(dict(mode=mode,tape_sha256=digest(i),rows=len(o),target=target,verdict=last['verdict'],reason=last['reason'],reserved=last['reserved_cents'],position=last['position_cents'],success=(last['verdict']==target)))
 if before!=digest(CANDIDATE.read_bytes()):raise SystemExit('candidate changed')
 print(json.dumps(dict(candidate_sha256=before,diagnostic_not_blind=True,results=rows),indent=2))
if __name__=='__main__':run()
