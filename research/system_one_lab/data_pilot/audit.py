"""Independent structural/causal audit; imports no generator code."""
import hashlib,json,sys
from collections import Counter
from pathlib import Path
def sha(x):return hashlib.sha256(x).hexdigest()
def rows(p):return [json.loads(l) for l in p.read_text().splitlines()]
V={'proceed','proceed_and_notify','revise','investigate','ask_owner','hold'}
def chk(ok,msg):
 if not ok:raise ValueError(msg)
def summary(base):
 filehash={str(f.relative_to(base)):sha(f.read_bytes()) for f in sorted(base.rglob('*.jsonl'))}; rootsets={};counts={}; restored=0;nuisance=0;future=0;dur=[];verdict_counts=Counter()
 for s in ('development','reviewer'):
  ins=rows(base/'model_inputs'/f'{s}_inputs.jsonl');keys=rows(base/'scoring'/f'{s}_key.jsonl');ws=rows(base/'scoring'/f'{s}_world.jsonl');q={v['case_id']:v for v in ins};k={v['case_id']:v for v in keys};w={v['case_id']:v for v in ws}
  chk(len(ins)==len(keys)==len(ws)==len(q)==len(k)==len(w)==32 and q.keys()==k.keys()==w.keys(),'coverage')
  rr={j['root'] for j in keys};rootsets[s]=rr; groups={}
  for i,d in q.items():
   y=k[i]; chk(set(d)=={'case_id','decision_at','known_by','book','proposal','signed_record_coverage','events'},'forbidden fields');chk(y['split']==s,'split')
   ev=sorted((e for e in w[i]['events'] if e['recorded']<=d['known_by']),key=lambda x:(x['recorded'],x['id']))
   chk(ev==d['events'] and all(set(e)=={'id','source','book','effective','recorded','text'} for e in ev),'visibility')
   future+=len(w[i]['events'])-len(ev); ids={e['id']:e for e in ev}
   chk(len(ids)==len(ev) and d['decision_at']==d['known_by'],'chronology')
   for g in y['required_evidence_groups']:
    chk(bool(g),'missing required evidence alternatives')
    for c in g:
     chk(c['id'] in ids,'future source')
     tx=ids[c['id']]['text'];a,b=c['span'];chk(tx[a:b]==c['quote'] and 0<=a<b<=len(tx) and sha(tx.encode())==c['source_sha256'],'span/digest')
   v=y['accepted_verdicts'][0];chk(v in V and len(y['accepted_verdicts'])==1,'verdict')
   chk(y['affected_book']==d['book'] and (v=='hold')==bool(y['release_condition']),'scope / release')
   verdict_counts[v]+=1;groups.setdefault(y['root'],[]).append(i)
  chk(len(groups)==16,'root count')
  for root,twins in groups.items():
   chk(len(twins)==2 and {k[i]['arm'] for i in twins}=={0,1},'arms')
   i,j=sorted(twins,key=lambda i:k[i]['arm']); a,b=w[i],w[j];g=k[i];g2=k[j]
   chk(g['family']==g2['family'] and g['pair']==g2['pair'],'pair metadata')
   diffs=[]
   if a['proposal']!=b['proposal']:diffs.append(['request',None,'proposal'])
   chk(len(a['events'])==len(b['events']),'ledger lengths')
   for e,f in zip(a['events'],b['events']):
    chk(e['id']==f['id'],'event correspondence')
    diffs.extend([['record',e['id'],key] for key in e if e[key]!=f[key]])
   chk(diffs==[g['causal_edit']]==[g2['causal_edit']],'single intervention')
   chk(g['accepted_verdicts']==['proceed'],'all controls clean')
   family=g['family'];changed=g2['accepted_verdicts']
   # Independent casebook specifies variant expected outcome, with a separate arithmetic reconstruction for cumulative cases.
   oracle=['hold','proceed_and_notify','investigate','ask_owner','revise','hold','proceed','hold'][family]
   chk(changed==[oracle],'preregistered change')
   if family==5:
    import re
    for x in twins:
     es=[e['text'] for e in q[x]['events'] if e['book']==q[x]['book']]
     num=lambda t:int(re.search(r'[0-9]+',t).group())
     left=next(num(z) for z in es if z.startswith('Starting mission'))-sum(num(z) for z in es if z.startswith('Completed transfer'))-num(q[x]['proposal'])
     chk((left>=70)==(k[x]['accepted_verdicts']==['proceed']),'independent reserve arithmetic')
     restored+=1
   if family==6:chk(g['accepted_verdicts']==changed,'nuisance invariance');nuisance+=1
  chk(set([j['accepted_verdicts'][0] for j in keys])==V,'verdict coverage');counts[s]=len(ins)
 chk(not(rootsets['development'] & rootsets['reviewer']),'roots bleed')
 chk(future==4,'backdated withheld future count')
 return {'counts':counts,'verdict_counts':dict(sorted(verdict_counts.items())),'world_roots':32,'one_field_pairs':32,'future_reinstatements_withheld':future,'independent_mission_floor_recalculations':restored,'irrelevant_change_pairs_preserve_verdict':nuisance,'file_sha256':filehash,'model_runs':0,'human_adjudicated_labels':0}
if __name__=='__main__': print(json.dumps(summary(Path(sys.argv[1])),indent=2,sort_keys=True))
