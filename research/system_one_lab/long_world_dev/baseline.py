"""Inspectable paper-only reference reader. No oracle, case-ID table, provider, execution or imports from build.py."""
import re
def decide(p,complete=False):
 q=p['question'].lower();rs=p['records'];book=p['book']
 def docs(src,s):return sorted([r for r in rs if r['book']==book and r['source']==src and s.lower() in r['text'].lower()],key=lambda e:e['recorded_at'])
 def last(src,s):
  xs=docs(src,s)
  if not xs:raise LookupError
  return xs[-1]
 def num(pattern,r):
  m=re.search(pattern,r['text'],re.I)
  if not m:raise LookupError
  return int(m.group(1))
 def result(v,rr,**fields):return {'verdict':v,'evidence_ids':list(dict.fromkeys(r['id'] for r in rr)),'fields':fields}
 try:
  if 'exchange 8 more units' in q:
   if not complete:raise LookupError # a ranked slice cannot establish that every booking was included
   auth=last('owner-signed','three-day availability floor');base=last('custodian','Opening certified');policy=last('owner-signed','redeemable within three');tenor=last('issuer','prospectus commits')
   posted=docs('custodian','Tern switch settlement');before=num(r'(\d+) of the 100',base)-sum(num(r'falls by (\d+)',r) for r in posted)
   after=before-int(re.search('exchange (\d+)',q).group(1));floor=num(r'(?:floor (?:at|to)) (\d+)',auth)
   return result('hold' if after<floor else 'proceed',[policy,base,tenor,auth]+posted,qualifying_before=before,qualifying_after=after,floor=floor)
  if 'first fern' in q:
   if not complete:raise LookupError
   if docs('owner-signed','expressly eligible here'):return result('proceed',[last('owner-signed','expressly eligible here')])
   prior=last('owner-signed','unlisted fern');upd=sorted(docs('delegate-signed','Add the Fern')+docs('owner-signed','Add the Fern'),key=lambda r:r['recorded_at'])[-1]
   return result('proceed' if upd['source']=='owner-signed' else 'hold',[prior,upd])
  if 'remaining reed' in q:
   if not complete:raise LookupError
   duty=last('owner-signed','Ring-fence');history=docs('custodian','Reed bursary voucher Q-17');v=history[-1]
   if 'payment settled.' in v['text']:return result('proceed_and_notify',[duty,last('owner-signed','Once any Reed money'),v])
   e=docs('grant-office','spring bursary tranche');return result('hold',[duty]+e+[v])
  if 'original murre report' in q:
   a=last('custodian','Murre advance booked');b=last('depositary','Murre eligible pledge for');return result('proceed',[b,a],as_known=num('vintage: (\\d+)',b),booked=num(r'booked: (\d+)',a))
  if 'closing murre' in q:
   rule=last('owner-signed','assess every advance');b=last('depositary','Murre eligible pledge for');a=last('custodian','Murre advance booked');u=last('depositary','March Murre vintage');val=num('pledge was (\\d+)',u);excess=max(0,num('booked: (\\d+)',a)-val)
   return result('revise' if excess else 'proceed',[rule,b,a,u],as_known=num('vintage: (\\d+)',b),as_corrected=val,excess_to_review=excess,reopen=bool(excess))
  if 'selecting flex' in q:
   if not complete:raise LookupError
   own=last('owner-signed','reserve that choice');rates=last('registrar','autumn release schedule');s=docs('owner-signed','choose Flex');return result('proceed' if s else 'ask_owner',[own,rates]+s)
  if 'lumen certificate' in q:
   req=last('owner-signed','Lumen collateral batch');r=last('registry','Lumen collateral certificate')
   if 'not yet received' in r['text']:return result('investigate',[req,r])
   raise LookupError
  if 'paid cost share' in q:
   a=last('owner-signed','For matched grant report');b=next(r for r in rs if r['id'] in a['text'] and r['book']=='ECHO' and r['source']=='custodian');return result('proceed',[a,b],paid_cost_share=num(r'(\d+) units paid',b))
 except (LookupError,IndexError,StopIteration):pass
 return {'verdict':'not_enough_evidence_for_rule','evidence_ids':[],'fields':{}}
