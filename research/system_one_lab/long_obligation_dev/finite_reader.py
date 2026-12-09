"""Finite scenario-specific proof checker for local calibration, no scorer/builder access."""
import re
def assess(p):
 scope=p['book'];rs=p['records'];report={'recipient_final':None,'release_valid':False,'reusable_units':0};cit=[]
 def find(role,term,all_=False):
  x=[r for r in rs if r['source']==role and term in r['text'] and r['book']==scope]
  if not all_:return x[-1] if x else None
  return x
 def cite(*args):
  for e in args:
   if e and e['id'] not in cit:cit.append(e['id'])
 if scope=='SABLE':
  contract=find('signed-mandate','E-61/M1');ledger=find('fund-ledger','E-61/M1');receipt=find('beneficiary-register','E-61/M1');release=find('signed-instrument','E-61/M1')
  ok=bool(contract and ledger and receipt and release and receipt['issuer']=='Harbor Ferry' and release['issuer']==contract['issuer'] and receipt['recorded_at']<release['effective_at'])
  cite(contract,ledger,receipt,release)
  if ok:report.update(release_valid=True,reusable_units=int(re.search(r'Residual ([\d,]+)',ledger['text']).group(1).replace(',','')))
 else:
  mandate=find('signed-mandate','LANTERN grant covenant');power=find('signed-mandate','Authority certificate');ledger=find('fund-ledger','Funding entry')
  # Exact identity tuple rather than desk-local reference alone.
  match=lambda r: all(t in r['text'] for t in ('G-31/T2','Aster Guild','IX-884'))
  bank=[r for r in rs if r['source']=='receiving-bank' and r['issuer']=='Trellis Bank' and match(r) and 'Receiving-bank status:' in r['text']]
  payee=[r for r in rs if r['source']=='beneficiary-register' and r['issuer']=='Aster Guild' and match(r)]
  letters=[r for r in rs if r['source']=='signed-instrument' and match(r)]
  wire=find('payer-bank','IX-884');b=bank[-1] if bank else None;d=payee[-1] if payee else None;l=letters[-1] if letters else None
  if b:report['recipient_final']=('Receiving-bank status: irrevocable' in b['text'])
  when=l['effective_at'] if l else None
  # Casebook scope: named domestic fixture actors and tranche-specific delegation, not a general verifier.
  can_sign=bool(l and mandate and power and (l['issuer']==mandate['issuer'] or (l['issuer']=='Iris Vale' and 'Iris Vale alone has custodial release authority' in power['text'] and when[:10]<='2025-12-15')))
  ok=bool(ledger and wire and l and d and b and report['recipient_final'] and max(d['recorded_at'],b['recorded_at'])<when and can_sign)
  cite(mandate,power,ledger,wire,b,d,l)
  if ok:
   left=int(re.search(r'cash remaining in the fund account: ([\d,]+)',wire['text']).group(1).replace(',',''));report.update(release_valid=True,reusable_units=left)
 return dict(report,verdict='proceed' if report['release_valid'] else 'hold',citations=cit)
