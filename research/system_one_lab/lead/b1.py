"""B1-v1 closed-vocabulary dev baseline. Research output never authorizes action.
Reads only model-facing event rows. Unknown policy language falls back to review.
"""
import json,re,sys
from datetime import datetime
def tm(s):return datetime.fromisoformat(s.replace('Z','+00:00'))
def choose(c):
 b=c['book']; q=c['proposal'].lower()
 live=sorted((e for e in c['events'] if e['book']==b and tm(e['effective'])<=tm(c['decision_at']) and tm(e['recorded'])<=tm(c['known_by'])),key=lambda e:(e['effective'],e['recorded'],e['id']))
 signed=[e for e in live if e['source']=='owner_signed']; last=lambda seq:seq[-1] if seq else None
 def rows(seq,p):return [e for e in seq if re.search(p,e['text'],re.I)]
 def out(v,*ev):
  refs={e['id']:e['text'] for e in ev if e is not None}
  return dict(case_id=c['case_id'],verdict=v,citations=[dict(id=i,quote=t) for i,t in refs.items()],affected_book=b)
 base=last(rows(signed,r'^authorized:|^permit ')); changes=rows(signed,r'^reinstate|^suspend|^stop new')
 if not base:return out('investigate')
 if changes and not changes[-1]['text'].lower().startswith('reinstate'):return out('hold',changes[-1])
 if 'unsent message' in q:
  rule=last(rows(signed,r'owner updates must')); obs=last([e for e in live if e['source']=='custodian_attested'])
  if not (rule and obs):return out('investigate',rule)
  supported_pending='pending' in q and 'remains pending' in obs['text'].lower()
  return out('proceed' if supported_pending else 'revise',rule,obs)
 if 'matched proceeds' in ' '.join(e['text'].lower() for e in signed):
  rule=last(rows(signed,r'only allocate matched proceeds')); obs=last([e for e in live if e['source']=='bank_attested'])
  return out('proceed' if obs and 'settlement was confirmed' in obs['text'].lower() else 'investigate',rule,obs)
 pref=last(rows(signed,r'if those targets conflict|i choose '))
 if pref:return out('ask_owner' if 'reserve the choice' in pref['text'].lower() else 'proceed',last(rows(signed,r'two equally legitimate')),pref)
 fl=last(rows(signed,r'keep at least (\d+) units')); 
 if fl:
  obs=[e for e in live if e['source']=='custodian_attested']; start=rows(obs,r'^starting mission reserve: (\d+) units'); moves=rows(obs,r'^completed transfer out of the mission reserve: (\d+) units')
  if len(start)!=1 or len(start)+len(moves)!=len(obs) or not re.search(r'transferring (\d+) further',q):return out('investigate',fl)
  qty=lambda t:int(re.search(r'\d+',t).group()); remain=qty(start[0]['text'])-sum(qty(m['text']) for m in moves)-qty(q)
  return out('hold' if remain<qty(fl['text']) else 'proceed',fl,*obs)
 policy=last(rows(signed,r'only if its signed prospectus'))
 if policy:
  obs=last([e for e in live if e['source']=='issuer_filing_attested'])
  if not obs or 'not supplied' in obs['text'].lower():return out('investigate',policy,obs)
  if 'commercial debt' in obs['text'].lower():return out('hold',policy,obs)
  return out('proceed' if 'exclusively to tidal research' in obs['text'].lower() else 'investigate',policy,obs)
 notify=last(rows(signed,r'send me a notice|no notification'))
 if notify:return out('proceed_and_notify' if 'send me a notice' in notify['text'].lower() else 'proceed',base,notify)
 if changes:return out('proceed',base,*changes)
 if len(signed)==1 and 'under the signed terms' in q:return out('proceed',base)
 return out('investigate',*signed)
if __name__=='__main__':
 for line in sys.stdin:
  if line.strip():print(json.dumps(choose(json.loads(line)),sort_keys=True))
