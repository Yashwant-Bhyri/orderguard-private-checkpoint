"""Pure receipt consumer. The caller's pinned digest is NOT taken from the submitted receipt or fetched rows."""
from wire import cb,digest,ref,valid_time
import re
def check(q,trusted_receipt_sha256,receipt,opening,postings):
 def refuse(why):return {'status':'not_proven','reason':why,'on_hand':None,'opening_qty':None,'net_posted':None,'returned_rows':len(postings) if type(postings) is list else None}
 try:
  if type(receipt)!=dict or trusted_receipt_sha256 is None:return refuse('missing_trusted_receipt')
  if digest(receipt)!=trusted_receipt_sha256:return refuse('receipt_pin_mismatch')
  if receipt['schema']!='og.inventory.coverage' or type(receipt['version']) is not int or receipt['version']!=1:return refuse('unsupported_receipt_version')
  if receipt['issuer']!='fixture/CairnStockRegistry' or receipt['epoch']!='Cairn-folio-v1' or receipt['policy']!='latest-contiguous-revision-known; opening-exclusive, effective-inclusive, recorded-inclusive':return refuse('unsupported_issuer_epoch_or_semantics')
  if any(q[k]!=receipt[k] for k in ('scope','effective_through','known_through')):return refuse('requested_scope_or_cut_mismatch')
  if not valid_time(q['effective_through']) or not valid_time(q['known_through']) or q['effective_through']>q['known_through']:return refuse('invalid_cut')
  if type(opening)!=dict or opening['kind']!='opening' or ref(opening)!=receipt['opening'] or opening['effective_at']!=receipt['opening_effective_at']:return refuse('wrong_or_missing_opening')
  def scope_ok(r):
   return r['scope']==q['scope'] and valid_time(r['effective_at']) and valid_time(r['recorded_at']) and r['recorded_at']<=q['known_through'] and r['effective_at']<=q['effective_through'] and type(r['qty']) is int and type(r['rev']) is int and r['rev']>=1
  if not scope_ok(opening) or opening['qty']<0:return refuse('opening_not_admissible')
  targets=receipt['posting_refs'];want={r['id']:r for r in targets}
  if len(want)!=len(targets) or any((type(r['rev']) is not int or r['rev']<1 or not re.fullmatch(r'[0-9a-f]{64}',r['sha256'])) for r in targets):return refuse('invalid_expected_membership')
  if type(postings) is not list:return refuse('invalid_returned_input')
  got={r['id']:r for r in postings}
  if len(got)!=len(postings):return refuse('duplicate_returned_posting')
  if set(got)!=set(want):return refuse('membership_mismatch')
  for i,r in got.items():
   if r['kind']!='posting' or not scope_ok(r) or r['effective_at']<=opening['effective_at']:return refuse('inadmissible_posting')
   if r['rev']!=want[i]['rev']:return refuse('incompatible_posting_revision')
   if ref(r)!=want[i]:return refuse('posting_digest_mismatch')
  net=sum(r['qty'] for r in postings)
  return {'status':'verified_complete','reason':None,'on_hand':opening['qty']+net,'opening_qty':opening['qty'],'net_posted':net,'returned_rows':len(postings),'scope':q['scope'],'effective_through':q['effective_through'],'known_through':q['known_through'],'receipt_sha256':trusted_receipt_sha256}
 except (KeyError,TypeError,ValueError,AttributeError):return refuse('malformed_input')
if __name__=='__main__':
 import argparse,json
 from pathlib import Path
 ap=argparse.ArgumentParser();ap.add_argument('--trusted-query',required=True,type=Path);ap.add_argument('--returned',required=True,type=Path);a=ap.parse_args()
 anchor=json.loads(a.trusted_query.read_text());p=json.loads(a.returned.read_text());res=check(anchor['query'],anchor['pinned_receipt_sha256'],p.get('receipt'),p.get('opening'),p.get('postings'));print(json.dumps(res,sort_keys=True));raise SystemExit(0 if res['status']=='verified_complete' else 2)
