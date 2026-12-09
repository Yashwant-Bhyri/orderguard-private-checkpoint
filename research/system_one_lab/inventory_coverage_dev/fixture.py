"""New synthetic, nonfinancial source. Build frozen packet files from a catalog independent of returned projections."""
from pathlib import Path
from copy import deepcopy
import json,sys
from publisher import issue
from verify import check
from wire import scope,ts,cb,digest,ref,dump
def make():
 # Logically separate stockrooms/units deliberately reuse document IDs and same values.
 records=[]
 def add(id,kind,value_day,record_day,qty,text,s=None,prev=None):
  r={'kind':kind,'scope':s or scope(),'id':id,'rev':1 if prev is None else prev['rev']+1,'previous_sha256':None if prev is None else digest(prev),'effective_at':ts(value_day),'recorded_at':ts(record_day),'qty':qty,'source_text':text}
  records.append(r);return r
 opening=add('count-01','opening',1,1,140,'Physical June opening: 140 blank ochre folios, counted as single sheets in the North stockroom.')
 a=add('receipt-81','posting',5,5,12,'Delivery receipt 81: entered twelve single folios into North.')
 b=add('loan-19','posting',12,12,-17,'Loan slip 19: seventeen single folios moved out of North.')
 c=add('return-03','posting',18,19,9,'Return voucher 03: nine single folios received June 18; entered next day.')
 d=add('delivery-90','posting',27,16,25,'Dated June 27: twenty-five folios due to be placed into stock effective that day. This entry does not change June 20 stock.')
 ar=add('receipt-81','posting',5,22,8,'Correction to receipt 81: eight single folios arrived, not twelve. Replace the earlier posting rather than counting this as a second delivery.',prev=a)
 late=add('usage-44','posting',11,25,-4,'Late independent slip 44: four single folios consumed on June 11; first recorded June 25.')
 so=add('count-01','opening',1,1,140,'South stockroom opening: 140 single folios.',scope('South'))
 sb=add('loan-19','posting',12,12,-17,'South loan slip 19: seventeen single folios issued. Local slip number is not a cross-room identifier.',scope('South'))
 pack=add('count-01','opening',1,1,20,'North packaging store opening: twenty packs, not counted as single folios.',scope('North','pack'))
 pb=add('loan-19','posting',12,12,-2,'North packaging store loan: two unopened packs issued.',scope('North','pack'))
 R=dict(opening=opening,a=a,b=b,c=c,d=d,ar=ar,late=late,so=so,sb=sb,pack=pack,pb=pb)
 return records,R
def main(out):
 if out.exists() and any(out.iterdir()):raise ValueError('new empty output required')
 src,r=make();dump(out/'issuer'/'full_synthetic_catalog.json',src)
 def query(valid,known,s=None):return {'scope':s or scope(),'effective_through':ts(valid),'known_through':ts(known)}
 base=query(20,20);after=query(20,24);late=query(20,26);short=query(10,24);empty=query(4,20)
 cases=[]
 def c(name,q,rows,exp,qty=None,*,op='opening',receipt=None,trust_q=None,alter=None):
  req=deepcopy(q);expect=issue(src,req);body=deepcopy(expect);pk={'opening':deepcopy(r[op]) if op else None,'postings':[deepcopy(r[i]) for i in rows],'receipt':body};pin=digest(expect);anch={'query':deepcopy(trust_q or req),'pinned_receipt_sha256':pin}
  if receipt=='absent':pk['receipt']=None
  if alter:alter(pk,anch)
  dump(out/'trusted'/f'{name}.json',anch);dump(out/'returned'/f'{name}.json',pk)
  cases.append({'case':name,'expected_status':'verified_complete' if qty is not None else 'not_proven','expected_reason':exp,'expected_quantity':qty,'declared_expected_count':len(expect['posting_refs']),'returned_count':len(rows)})
 c('01-complete',base,['c','a','b'],None,144)
 c('02-missing-interior',base,['a','c'],'membership_mismatch')
 c('03-equal-count-wrong-scope-same-id-and-quantity',base,['a','sb','c'],'inadmissible_posting')
 c('04-equal-count-duplicate-replaces-interior',base,['a','c','c'],'duplicate_returned_posting')
 c('05-equal-count-different-id',base,['a','c','d'],'membership_mismatch')
 c('06-after-revision-complete',after,['c','ar','b'],None,140)
 c('07-equal-count-old-revision',after,['a','b','c'],'incompatible_posting_revision')
 c('08-late-arrival-now-known',late,['ar','b','c','late'],None,136)
 c('09-effective-cut-narrow',short,['ar'],None,148)
 c('10-certified-empty-posting-set',empty,[],None,140)
 c('11-no-receipt-empty-response',empty,[],'missing_trusted_receipt',receipt='absent')
 c('12-different-opening-same-value',base,['a','b','c'],'wrong_or_missing_opening',op='so')
 c('13-equal-count-mixed-unit',base,['a','pb','c'],'inadmissible_posting')
 c('14-original-receipt-for-later-known-cut',base,['a','b','c'],'requested_scope_or_cut_mismatch',trust_q=after)
 c('15-original-receipt-for-earlier-effective-cut',after,['ar','b','c'],'requested_scope_or_cut_mismatch',trust_q=short)
 c('16-same-revision-altered-qty',base,['a','b','c'],'posting_digest_mismatch',alter=lambda p,a:p['postings'][0].update(qty=13))
 c('17-shortened-receipt-compared-to-caller-pin',base,['a','c'],'receipt_pin_mismatch',alter=lambda p,a:p['receipt'].update(posting_refs=[ref(r['a']),ref(r['c'])]))
 def repin(p,a):p['receipt']['version']=2;a['pinned_receipt_sha256']=digest(p['receipt'])
 c('18-pinned-but-unknown-schema',base,['a','b','c'],'unsupported_receipt_version',alter=repin)
 c('19-no-opening',base,['a','b','c'],'wrong_or_missing_opening',op=None)
 c('20-clean-other-room',query(20,20,scope('South')),['sb'],None,123,op='so')
 c('21-clean-other-unit',query(20,20,scope('North','pack')),['pb'],None,18,op='pack')
 dump(out/'evaluator'/'declared_cases.json',cases)
if __name__=='__main__':main(Path(sys.argv[1]))
