"""Read-only PAPER review-candidate adapter. Real repo clock logic, isolated in-memory replay; no dispatcher."""
import argparse,hashlib,json,sys
from pathlib import Path
from datetime import datetime,timezone
TIME=Path(__file__).resolve().parents[2]/'system_one/components/time'
sys.path.insert(0,str(TIME));from core import Ledger
import clock as native_clock,core as native_core
assert Path(native_clock.__file__).resolve()==TIME/'clock.py' and Path(native_core.__file__).resolve()==TIME/'core.py'
def canon(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()+b'\n'
def sha(b):return hashlib.sha256(b).hexdigest()
def at(x):
 t=datetime.fromisoformat(x.replace('Z','+00:00'))
 if t.tzinfo is None:raise ValueError('paper clock requires timezone')
 return t.astimezone(timezone.utc)
def stamp(t):return t.astimezone(timezone.utc).isoformat(timespec='seconds').replace('+00:00','Z')
def candidate_id(rule_record,due):
 return 'paper-review:'+sha(canon({'notice_kind':'review_due','scope':rule_record['scope'],'obligation':rule_record['obligation'],'rule_id':rule_record['rule_id'],'revision':rule_record['revision'],'due_at':due}))
def admissible(f,s,ob,now,kind):
 return (isinstance(f,dict) and f.get('scope')==s and f.get('obligation')==ob and f.get('kind')==kind and at(f['recorded_at'])<=now and at(f['effective_at'])<=now and at(f['effective_at'])<=at(f['recorded_at']) and isinstance(f.get('source_record'),dict) and sha(canon(f['source_record']))==f.get('source_sha256'))
def review(snapshot,scope,begin,end,facts=(),acknowledgments=()):
 b,n=at(begin),at(end)
 if b>=n:raise ValueError('paper window must have positive duration')
 if snapshot['schema']!='og.paper.review-fixture/v1':raise ValueError('unsupported fixture')
 # Two separate scopes may share local obligation identifiers. Replay never mutates input files.
 rows=[r for r in snapshot['rules'] if r['scope']==scope and at(r['known_at'])<=n]
 if len(rows)!=1:raise ValueError('unsupported missing/ambiguous scope')
 r=rows[0];ob=r['obligation'];rule=r['rule']
 if rule['trigger']!='date' or rule['act']!='review' or set(rule)!={'trigger','date','time','tz','act'} or r['issuer']!='paper-owner':raise ValueError('only owner-declared dated paper review rules allowed')
 core=Ledger(':memory:')
 try:
  core.sign(r['rule_id'],r['instruction'],rule,at(r['known_at']),'owner')
  # This is the repo's original temporal trigger and occurrence identity; no duplicate deadline scheduler.
  core.due(n);logged=core.rows('due',n);same_store_again=core.due(n)
  if same_store_again:raise RuntimeError('native duplicate')
 finally:core.db.close()
 detail={'schema':'og.paper.due-review/v1','mode':'closed_paper_window','scope':scope,'obligation':ob,'window':{'after':stamp(b),'through':stamp(n)},'completion':'unknown','candidate':None,'acknowledgment':None,'external_delivery':'not_attempted','action':'none'}
 closed=[]
 for f in facts:
  if admissible(f,scope,ob,n,'review_discharge') and f.get('issuer')=='paper-collections-registrar' and at(f['effective_at'])>=at(r['known_at']) and f['source_record']=={'scope':scope,'obligation':ob,'rule_id':r['rule_id'],'revision':r['revision'],'status':'review_complete','effective_at':f['effective_at'],'issuer':f['issuer']}:
   closed.append(f)
 if closed:detail.update(completion='review_discharge_evidenced',completion_ref=closed[-1]['source_sha256'])
 if not logged:detail['state']='review_already_discharged' if closed else 'not_yet_due';return detail
 if len(logged)!=1:raise RuntimeError('single-date scope only')
 x=logged[0];due=stamp(x['at']);id=candidate_id(r,due);detail['native_occurrence']=x['key'];detail['due_at']=due;detail['occurrence_id']=id
 if closed:detail['state']='review_already_discharged';return detail
 # An ack means the local paper inbox recorded this review item, not the review or its underlying event was done.
 for f in acknowledgments:
  if admissible(f,scope,ob,n,'candidate_ack') and f.get('issuer')=='paper-review-inbox' and at(f['effective_at'])>=at(due) and f['source_record']=={'scope':scope,'obligation':ob,'occurrence_id':id,'status':'paper_inbox_recorded','effective_at':f['effective_at'],'issuer':f['issuer']}:
   detail.update(state='already_acknowledged',acknowledgment=f['source_sha256']);return detail
 detail['state']='review_due';detail['candidate']={'id':id,'kind':'review_due','scope':scope,'obligation':ob,'due_at':due,'catch_up':'crossed_during_window' if b<x['at']<=n else 'previously_due_without_matching_ack','summary':'Review the available custody evidence; completion has not been established.'}
 return detail
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--snapshot',required=True,type=Path);a.add_argument('--paper-after',required=True);a.add_argument('--paper-through',required=True);a.add_argument('--scope',required=True);a.add_argument('--receipts',type=Path);a.add_argument('--trusted-receipts-sha256');p=a.parse_args()
 s=json.loads(p.snapshot.read_bytes());receipts={'facts':[],'acks':[]}
 if p.receipts:
  b=p.receipts.read_bytes()
  if sha(b)!=p.trusted_receipts_sha256:raise SystemExit('unsupported: missing or mismatched trusted receipt-bundle digest')
  receipts=json.loads(b)
 sys.stdout.buffer.write(canon(review(s,p.scope,p.paper_after,p.paper_through,receipts['facts'],receipts['acks'])))
