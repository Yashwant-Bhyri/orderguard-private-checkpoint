"""Run paper windows as fresh CLI processes; produce locally inspectable outputs only when the harness requests them."""
import json,subprocess,sys,tempfile
from pathlib import Path
from adapter import canon,sha
B=Path(__file__).parent
start='2026-12-14T17:00:00Z';end='2026-12-15T15:00:00Z';later='2026-12-15T15:01:00Z'
def invoke(scope,b,n,receipts=None):
 cmd=[sys.executable,'-B',str(B/'adapter.py'),'--snapshot',str(B/'fixture.json'),'--scope',scope,'--paper-after',b,'--paper-through',n]
 with tempfile.TemporaryDirectory() as t:
  if receipts is not None:
   buf=canon(receipts);p=Path(t)/'paper-inbox.json';p.write_bytes(buf)
   cmd+=['--receipts',str(p),'--trusted-receipts-sha256',sha(buf)]
  r=subprocess.run(cmd,capture_output=True,check=True);assert not r.stderr;return json.loads(r.stdout)
def fact(scope,kind,when,data,issuer,ob='crate-review-42'):
 bare={'scope':scope,'obligation':ob,'effective_at':when,'issuer':issuer,**data}
 return {'scope':scope,'obligation':ob,'kind':kind,'effective_at':when,'recorded_at':when,'issuer':issuer,'source_record':bare,'source_sha256':sha(canon(bare))}
def run():
 before=invoke('North-gallery','2026-12-14T14:00:00Z',start);first=invoke('North-gallery',start,end);id=first['candidate']['id'];again=invoke('North-gallery',end,later)
 assert before['state']=='not_yet_due' and first['state']=='review_due' and first['completion']=='unknown' and first['due_at']=='2026-12-14T20:30:00Z'
 assert first['candidate']['catch_up']=='crossed_during_window' and again['candidate']['id']==id and again['candidate']['catch_up']=='previously_due_without_matching_ack'
 a=fact('North-gallery','candidate_ack',end,{'occurrence_id':id,'status':'paper_inbox_recorded'},'paper-review-inbox')
 ack={'facts':[],'acks':[a]};replayed=invoke('North-gallery',start,later,ack);assert replayed['state']=='already_acknowledged' and replayed['completion']=='unknown' and replayed['candidate'] is None
 wrong_scope=fact('South-gallery','candidate_ack',end,{'occurrence_id':id,'status':'paper_inbox_recorded'},'paper-review-inbox')
 foreign=invoke('North-gallery',start,later,{'facts':[],'acks':[wrong_scope]});assert foreign['candidate']['id']==id
 south1=invoke('South-gallery',start,later,ack);south2=invoke('South-gallery',start,'2026-12-18T21:00:00Z',ack);assert south1['candidate'] is None and south2['candidate']['id']!=id
 done=fact('North-gallery','review_discharge',later,{'rule_id':'paper-north-review-42-v1','revision':'one','status':'review_complete'},'paper-collections-registrar')
 evidence={'facts':[done],'acks':[]};closed=invoke('North-gallery',start,'2026-12-15T15:02:00Z',evidence);assert closed['state']=='review_already_discharged' and closed['candidate'] is None and closed['completion']=='review_discharge_evidenced'
 for row in [before,first,again,replayed,foreign,south1,south2,closed]:assert row['action']=='none' and row['external_delivery']=='not_attempted'
 return {'schema':'og.paper.due-review-demo/v1','source_core_sha256':sha((B.parents[1]/'system_one/components/time/core.py').read_bytes()),'first':first,'before':before,'later_without_ack':again,'replay_with_ack':replayed,'foreign_ack':foreign,'unrelated_scope_same_window':south1,'unrelated_scope_later':south2,'separate_discharge':closed},ack,evidence
if __name__=='__main__':
 result,ack,evidence=run()
 if '--save' in sys.argv:
  for name,obj in [('observed.json',result),('paper_inbox_ack.json',ack),('paper_review_discharge.json',evidence)]: (B/name).write_bytes(canon(obj))
 print('8 separate CLI processes; North produced one stable occurrence; a matching inbox ack suppresses its replay without clearing the obligation; the independent South occurrence remained eligible.')
