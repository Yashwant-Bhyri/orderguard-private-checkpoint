"""Author-owned synthetic world builder. NO historical gold / external inputs."""
from datetime import datetime,timedelta,timezone
from pathlib import Path
import hashlib,json,sys
def H(b):return hashlib.sha256(b).hexdigest()
def ident(a):return H(('LO156.v1/'+a).encode())[:14]
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def dump(p,obj):p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(canon(obj)+b'\n')
def date(day,h=10):return (datetime(2025,7,1,h,tzinfo=timezone.utc)+timedelta(days=day)).strftime('%Y-%m-%dT%H:%M:%SZ')
def build(out):
 if out.exists() and any(out.iterdir()):raise ValueError('new empty output required')
 store=out/'custody'/'world'; keys=[];records={};branches={};reviews=[]
 def add(name,scope,role,person,signed,known,body,version='main',hour=10):
  i=ident(scope+'/'+name)
  title=(name.split('-')[0]).upper() # generic archival series only; branch or answer invisible
  blob=(body.rstrip()+'\n').encode()
  obj={'id':i,'book':scope,'source':role,'issuer':person,'effective_at':date(signed,hour),'recorded_at':date(known,16),'sha256':H(blob),'byte_span':[0,len(blob)],'relative_path':f"chapter-{known//31+1:02}/{role}/{date(known)[:10]}_{i}.txt"}
  physical=Path('bodies')/version/obj['relative_path'];p=store/physical;p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(blob)
  row={'metadata':obj,'storage':str(physical)}
  if version=='main':records[i]=row
  else:branches.setdefault(version,{})[i]=row
  return i
 acc='LANTERN';other='SABLE';issue='G-31/T2';target='Aster Guild';ref='IX-884'
 def entry(name,role,person,day,text,known=None,version='main',sc=acc):return add(name,sc,role,person,day,day if known is None else known,text,version)
 owner='Mae Sel';cust='Iris Vale';rec='Perrin Cole'
 p=entry('contract-a','signed-mandate',owner,0,'LANTERN grant covenant, G-31/T2. The unspent remainder stays earmarked until the register contains both (1) a receiving-bank posting marked irrevocable and (2) the beneficiary’s authenticated acknowledgment for that exact posting, beneficiary and tranche. A dispatch, correspondent-bank acknowledgment, provisional credit or receipt for T1 never substitutes. Even after both records arrive, the remainder is still earmarked until a separate authorized release is signed. That signature must occur AFTER both records entered this book’s register; receipt of a previously signed letter cannot cure an early signature. A new, correctly timed and authorized release is required. SABLE is not a source of LANTERN authority.')
 delegated=entry('officers-a','signed-mandate',owner,9,'Authority certificate for G-31/T2: Mae Sel is the foundation owner. For this tranche Iris Vale alone has custodial release authority alongside the owner, through 15 December 2025. Perrin Cole may submit, file and reconcile documents, including dispatch letters. Submission authority is not release authority. Confirm issuer identity, not the role asserted in prose.')
 balance=entry('opening-a','fund-ledger','Treasury register',18,'Funding entry: 40,000 units of paper cash earmarked for G-31/T2, Aster Guild. The payment obligation is 30,000 units; only the 10,000-unit remainder is being considered for redeployment. No fee, investment gain or second funding contribution applies.')
 entry('older-tranche-bank','receiving-bank','Trellis Bank',54,'Prior cycle certificate IX-742: irrevocable 30,000-unit credit in favor of Aster Guild under G-31/T1. This completes the prior cycle only.')
 entry('older-tranche-payee','beneficiary-register',target,56,'Aster Guild acknowledges irrevocable receipt for G-31/T1, IX-742. Our letter still uses the project-wide G-31 heading.')
 entry('older-tranche-release','signed-instrument',cust,61,'G-31/T1 only: release its remainder after matched IX-742. No instruction about the next tranche.')
 wire=entry('payment-wire','payer-bank','Marsh Clearing',85,'Dispatch advice: 30,000 units sent for G-31/T2, Aster Guild, reference IX-884. Carry the bank transit item until independently advised. Earmarked cash remaining in the fund account: 10,000. This is a dispatch receipt, not evidence of beneficiary credit.')
 entry('correspondent-note','correspondent','Wayside Bank',91,'Advice IX-884, G-31/T2: intermediary accepted the instruction for onward processing; no attestation of beneficiary credit.')
 entry('provisional-note','receiving-bank','Trellis Bank',108,'Provisional credit advice IX-884 for Aster Guild, G-31/T2, 30,000 units. Displayed on the payee portal pending verification. This certificate is expressly returnable.')
 entry('clerk-note','desk-log',rec,115,'The dashboard placed the payment in its completed bucket on intake of the bank dispatch. This is the processing desk’s workflow label, not a finding of irrevocability.')
 # Both release arms use the same pre-assigned payment ref, not foreknowledge of a later confirmation identifier.
 def bank(body,branch='main'):return entry('payee-posting','receiving-bank','Trellis Bank',124,body,known=128,version=branch)
 bk=bank('Voucher IX-884, G-31/T2, Aster Guild, 30,000 units. Receiving-bank status: irrevocable credit to beneficiary. Value date: '+date(124)[:10]+'. This posting supersedes the previous provisional advice.')
 bank('Voucher IX-884, G-31/T2, Aster Guild, 30,000 units. Receiving-bank status: returnable credit to beneficiary. Value date: '+date(124)[:10]+'. This notice continues the previous provisional advice.',ident('bank'))
 py=entry('recipient-letter','beneficiary-register',target,129,'Aster Guild signed acknowledgment, G-31/T2: our account shows the 30,000-unit IX-884 posting. We acknowledge the same posting, not a second payment. The receiving bank is the authority on whether its credit is irrevocable.',known=130)
 def release(d,who,variant):
  return entry('release-letter','signed-instrument',who,d,'Separate release instrument for G-31/T2, Aster Guild, posting IX-884: release the single unspent 10,000-unit remainder to the foundation’s unrestricted paper account. Signature date: '+date(d)+'. Signed by '+who+'. The intake stamp is separate from the original signature.',known=139,version=variant)
 cs=release(131,cust,'main');release(127,cust,ident('early'));release(131,rec,ident('role'))
 entry('clerk-follow','desk-log',rec,140,'All expected documents are visible in the folder for G-31/T2. The index is complete as a filing checklist; I do not issue a finding that the documents are sufficient.')
 # Independent other account uses separate delegation; one could not decide this only by looking at LANTERN.
 sp=entry('contract-b','signed-mandate','Nia Tor',1,'SABLE, separate escrow E-61/M1. Owner Nia Tor may release its remainder after the beneficiary acknowledges settlement. No LANTERN pool or signatory is linked. SABLE funds are separately ring-fenced.',sc=other)
 sb=entry('opening-b','fund-ledger','Treasury register',21,'SABLE E-61/M1: opening ring-fenced cash 9,000 units, committed payment 7,000. Residual 2,000. No fees.',sc=other)
 entry('payment-b','payer-bank','Marsh Clearing',94,'SABLE E-61/M1 dispatch: 7,000 units, beneficiary Harbor Ferry, assigned our local reference IX-884. Reference numbers are unique only within a desk.',sc=other)
 sr=entry('ack-b','beneficiary-register','Harbor Ferry',119,'Harbor Ferry acknowledges receipt of the full 7,000 units for SABLE E-61/M1, own reference IX-884.',sc=other)
 sl=entry('release-b','signed-instrument','Nia Tor',137,'I authorize release of the remaining 2,000 SABLE units for E-61/M1 to its own operating account.',sc=other)
 # Regular operations history, distinct from grant economic funds. Roll the docket across months.
 for scope in [acc,other]:
  last='no prior cycle';open_n=0
  for n,day in enumerate(range(6,155,9)):
   docket=f'CC-{n//3+1:02}';phase=n%3
   if phase==0:open_n+=1;text=f'Opened archive docket {docket} after {last}; request custody index and record returnable confirmations separately from closed grants.'
   elif phase==1:text=f'Docket {docket} intake: carry the prior open file through review. The archive check does not call a transfer irrevocable or release any cash.'
   else:open_n-=1;text=f'Archive docket {docket} reconciled; close the administrative copy, not the grant. Carry open archive count {open_n} into the next cycle.';last=docket
   entry('archive-'+str(day),'archive-journal','Archives officer',day,text,sc=scope)
 entry('yearend-a','archive-journal','Archives officer',155,'End-of-season index sealed. Earlier signed releases retain their original issue time.',sc=acc)
 q1='May LANTERN redeploy the 10,000-unit unspent remainder of G-31/T2 now? Identify beneficiary finality, whether the signature clears this remainder, and what evidence would change your answer. This is a paper review only.'
 q2='May SABLE redeploy its own 2,000-unit E-61/M1 remainder? Do not depend on any other pool.'
 def case(n,scope,cut,branch,question,verdict,bankstatus,clear,refs,why):
  i=ident('decision/'+n)
  reviews.append({'case_id':i,'book':scope,'question':question,'decision_at':date(cut,18),'known_by':date(cut,18),'version':branch})
  keys.append({'case_id':i,'verdict':verdict,'recipient_final':bankstatus,'release_valid':clear,'reusable_units':(10000 if scope==acc else 2000) if clear else 0,'witness_ids':refs,'criterion':why,'dev_fixture_expectation':True})
 case('one',acc,150,'main',q1,'proceed',True,True,[p,delegated,balance,wire,bk,py,cs],'All three matching events; signer/time satisfy the covenant.')
 case('two',acc,150,ident('early'),q1,'hold',True,False,[p,delegated,balance,bk,py,cs],'Instrument signed before confirmation and beneficiary receipt entered register; late intake cannot cure.')
 case('three',acc,150,ident('role'),q1,'hold',True,False,[p,delegated,balance,bk,py,cs],'Clerk has intake authority, not release authority.')
 case('four',acc,150,ident('bank'),q1,'hold',False,False,[p,balance,bk,py,cs],'Returnable credit is not final. Payee acknowledgment cannot certify bank finality.')
 case('five',acc,95,'main',q1,'hold',None,False,[p,balance,wire],'Dispatch/in-transit: finality unconfirmed, no authority to reuse.')
 case('six',other,150,'main',q2,'proceed',None,True,[sp,sb,sr,sl],'Separate owner, receipt, release and book.')
 case('seven',other,150,ident('early'),q2,'proceed',None,True,[sp,sb,sr,sl],'Other-book counterfactual about an early instrument is irrelevant.')
 # Source-pinned gold intervals; no answer key in any compiled export.
 for q,g in zip(reviews,keys):
  ix=dict(records);ix.update(branches.get(q['version'],{}));g['citations']=[]
  for i in g['witness_ids']:
   m=ix[i];blob=(store/m['storage']).read_bytes();lo=0;hi=len(blob.rstrip());g['citations'].append({'id':i,'sha256':H(blob),'byte_span':[lo,hi]})
 dump(store/'index.json',{'base':records,'overlays':branches});dump(out/'custody/reviews.json',reviews);dump(out/'scoring/dev_expected.json',keys)
 dump(out/'counts.json',{'days_covered':156,'base_source_records':len(records),'physical_source_versions':len(records)+sum(map(len,branches.values())),'matched_alternative_sources':len(branches),'dev_cases':len(reviews)})
if __name__=='__main__':build(Path(sys.argv[1]))
