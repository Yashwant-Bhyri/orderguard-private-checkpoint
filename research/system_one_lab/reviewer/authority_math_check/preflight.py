"""Certify a named set of fictional paper observations; intentionally not a general policy engine."""
from copy import deepcopy
from datetime import datetime
from hashlib import sha256
from pathlib import Path
import json,re
H=Path(__file__).resolve().parent
R=H.parent/'r2_world'
PINS={'c259c72e1e6c01':'3c3294945ab90185282c97f047ddb1a0e3a9db9425f2368a953446373464ddd3','96d9a16a997400':'b2ee62132398de9db628871d11fc06782abcc7d406bc12ecf0e768725f569998'}
original='18be2cff9bb5e3'; change='899846d9405863'; opening='453f4a929fb174'; terms='51d65ce0358adc'
settles=('61f6e0b4936b85','40f76f52813790','4e612e1f509d12','dc58d64e468e87')
def digest(b):return sha256(b).hexdigest()
def load(i):
 d=R/(i+'.full'); b=(d/'packet.json').read_bytes();assert digest(b)==PINS[i]
 p=json.loads(b)
 for r in p['records']:
  b=(d/r['relative_path']).read_bytes();assert digest(b)==r['sha256'] and b.decode()==r['text'] and r['book']==p['book'] and r['recorded_at']<=p['known_by']
 return p
def integer(text,pat):
 hits=re.findall(pat,text);assert len(hits)==1
 return int(hits[0],10)
def evaluate(p):
 assert p['book']=='HAVEN';ns={r['id']:r for r in p['records']}; assert len(ns)==len(p['records']) and len(set(settles))==4
 def row(i,required_role):
  r=ns[i];assert r['source']==required_role and r['effective_at']<=p['decision_at'] and r['recorded_at']<=p['known_by']
  return r['text']
 charter=row(original,'owner-signed')
 assert 'Only the foundation owner can amend this floor; desk and delegate messages cannot.' in charter
 floor=integer(charter,r'At least (\d+) must remain')
 floor_source=original
 corr=ns[change]
 if corr['source']=='owner-signed':
  txt=row(change,'owner-signed');m=re.fullmatch(r'After reviewing our changed grant calendar, (retain the three-day availability floor at|amend the three-day availability floor to) (\d+) units of the 100[,.] .*',txt.strip())
  if not m:raise ValueError('uninterpreted owner amendment')
  floor=int(m[2]);floor_source=change
 assert 'prospectus commits only to twenty business days' in row(terms,'issuer')
 gross=integer(row(opening,'custodian'),r'Opening certified balance: (\d+) of the 100')
 deltas=[]
 for i in settles:
  t=row(i,'custodian');assert 'This is a new settlement, not an amended copy.' in t
  deltas.append(-integer(t,r'within three days falls by (\d+)\.'))
 requested=integer(p['question'],r'May we exchange (\d+) more units of immediately redeemable Cedar for Tern,')
 before=gross+sum(deltas);after=before-requested
 assert 0<=after<=before<=gross<=100 and 0<=floor<=100
 return dict(request_kind='use_current_rule',scope='HAVEN',opening=gross,settled_adjustments=deltas,
   asked=requested,before=before,after=after,floor=floor,floor_source=floor_source,floor_source_role=ns[floor_source]['source'],
   later_text_role=corr['source'],headroom=after-floor,covered_by_floor=after>=floor,dispatch_authority=False)
if __name__=='__main__':
 a,b=map(load,PINS);c=deepcopy(b);r=next(v for v in c['records'] if v['id']==change);r['source']='unverified-desk'
 assert [v['text'] for v in b['records']]==[v['text'] for v in c['records']]
 out=dict(zip(('owner_retains','owner_changes','identical_text_unverified_desk'),map(evaluate,(a,b,c))))
 for k,(f,s,ok) in zip(out,[(70,change,False),(65,change,True),(70,original,False)]):
  actual=out[k];assert(actual['before'],actual['after'],actual['floor'],actual['floor_source'],actual['covered_by_floor'])==(76,68,f,s,ok)
 print(json.dumps(out,indent=2))
