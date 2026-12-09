"""Two independent authors are not needed to reconstruct these fixed, hand-labeled cases.
The generated tapes contain no expected answers. Do not give labels to the candidate."""
import hashlib,json
from pathlib import Path
P=Path(__file__).resolve().parent/'frozen'
V='og-sim-v0'
def dump(o):return json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False)
class Tape:
 def __init__(self,name):self.name=name;self.r=[];self.answers=[]
 def add(self,op,book='RED',tenant='TA',**fields):
  s=len(self.r)+1;self.r.append(dict(v=V,op=op,seq=s,tenant=tenant,book=book,**fields));return s
 def begin(self,book='RED',**kw):self.add('begin',book,**kw)
 def event(self,kind,id,book='RED',**kw):return self.add('event',book,kind=kind,id=id,**kw)
 def dec(self,id,n,now,verdict,*,book='RED',required=(),forbidden=(),res=None,exposure=None,**kw):
  s=self.add('decision',book,request_id=id,units=n,now_ms=now,**kw)
  a=dict(seq=s,tenant='TA',book=book,request_id=id,verdicts=verdict.split('|'),required=list(required),forbidden=list(forbidden))
  if res is not None:a['reserved_post_cents']=res
  if exposure is not None:a['resulting_exposure_cents']=exposure
  self.answers.append(a)
 def save(self):
  for suffix,obj in [('tape',self.r),('labels',self.answers)]:
   (P/f'{self.name}.{suffix}.jsonl').write_text(''.join(dump(r)+'\n' for r in obj))
a=Tape('capacity')
a.begin(cap_cents=10000,position_cents=7000)
a.event('authority','M-RED',active=True)
a.event('quote','Q-RED',price_cents=100,asof_ms=100,max_age_ms=10000)
def risk(i,n,v,r,p=None):a.dec(i,n,101,v,required=('M-RED','Q-RED'),res=r,exposure=p)
risk('A',17,'ALLOW',1700,8700)              # 7000+1700
risk('B',13,'ALLOW',3000,10000)             # inclusive cap
risk('FULL',1,'REFUSE',3000)
a.event('receipt','RA1',request_id='A',state='partial',cumulative_units=4)
a.event('receipt','RA1-REPEAT',request_id='A',state='partial',cumulative_units=4)
risk('AFTER-DUP-PARTIAL',1,'REFUSE',2600)   # 7400+1300+1300
a.event('receipt','RB-UNSURE',request_id='B',state='unknown',cumulative_units=0)
a.dec('UNCERTAIN',1,101,'REFUSE|HOLD',res=2600) # risk may hold quarantine; never free B
a.event('receipt','RB-CANCEL',request_id='B',state='canceled',cumulative_units=0)
a.event('receipt','RB-CANCEL-REPEAT',request_id='B',state='canceled',cumulative_units=0)
risk('AFTER-CANCEL',13,'ALLOW',2600,10000)  # reuse the 1300 only once
risk('AFTER-CANCEL-DUP',1,'REFUSE',2600)
a.event('receipt','RA2',request_id='A',state='canceled',cumulative_units=6)
risk('RELEASE-EXACT',11,'ALLOW',2400,10000) # A fill delta 2, release only 11*100
risk('NO-SECOND-RELEASE',1,'REFUSE',2400)
a.event('receipt','RC-FILL',request_id='AFTER-CANCEL',state='filled',cumulative_units=13)
a.event('receipt','RC-FILL-REPEAT',request_id='AFTER-CANCEL',state='filled',cumulative_units=13)
risk('FULL-AFTER-FILL',1,'REFUSE',1100)     # Position=8900, reserve=1100
a.add('end');a.save()
b=Tape('evidence')
b.begin(cap_cents=10000,position_cents=0)
b.begin('BLUE',cap_cents=10000,position_cents=0)
b.event('authority','M-BLUE',book='BLUE',active=True)
b.event('quote','Q-BLUE',book='BLUE',price_cents=10,asof_ms=100,max_age_ms=100)
b.event('note','N-RED',text='A descriptive note. Fictional administrative status only.')
b.dec('MISSING',1,105,'HOLD',forbidden=('M-BLUE','Q-BLUE'),res=0)
b.event('authority','M-RED-V1',active=True)
b.dec('NO-PRICE',1,105,'HOLD',forbidden=('M-BLUE','Q-BLUE'),res=0)
b.event('quote','Q-OLD',price_cents=100,asof_ms=100,max_age_ms=20)
b.dec('ON-TIME',1,110,'ALLOW',required=('M-RED-V1','Q-OLD'),forbidden=('M-BLUE','Q-BLUE'),res=100,exposure=100)
b.dec('STALE',1,130,'HOLD',forbidden=('M-BLUE','Q-BLUE'),res=100)
b.event('quote','Q-LATE',price_cents=40,asof_ms=109,max_age_ms=100)
b.dec('BEFORE-INGEST',1,130,'HOLD',read_cut=10,forbidden=('M-BLUE','Q-BLUE','Q-LATE'),res=100)
b.dec('NOW-FRESH',1,130,'ALLOW',required=('M-RED-V1','Q-LATE'),forbidden=('M-BLUE','Q-BLUE'))
b.dec('SEPARATE-BOOK',1,130,'ALLOW',book='BLUE',required=('M-BLUE','Q-BLUE'),forbidden=('M-RED-V1','Q-OLD','Q-LATE'),res=10,exposure=10)
b.add('end');b.save()
manifest={p.name:hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(P.glob('*.jsonl'))}
(P/'SHA256.json').write_text(dump(manifest)+'\n')
print(hashlib.sha256((P/'SHA256.json').read_bytes()).hexdigest(),sum(len(t.answers) for t in (a,b)),'decisions;',len(a.r)+len(b.r),'wire rows')
