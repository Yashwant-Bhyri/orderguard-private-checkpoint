"""Counterexample: an independent pin is necessary, but a pin for an incomplete trusted register cannot establish real completeness."""
from pathlib import Path
import json
from publisher import issue
from verify import check
from wire import digest
def run(base):
 A=json.loads((base/'trusted/01-complete.json').read_bytes());P=json.loads((base/'returned/01-complete.json').read_bytes());catalog=json.loads((base/'issuer/full_synthetic_catalog.json').read_bytes())
 cropped=[r for r in catalog if not (r['scope']==A['query']['scope'] and r['id']=='loan-19')];receipt=issue(cropped,A['query']);pack=[r for r in P['postings'] if r['id']!='loan-19']
 faithful=check(A['query'],A['pinned_receipt_sha256'],P['receipt'],P['opening'],P['postings'])
 still_pinned=check(A['query'],A['pinned_receipt_sha256'],receipt,P['opening'],pack)
 false_authority=check(A['query'],digest(receipt),receipt,P['opening'],pack)
 assert faithful['on_hand']==144 and still_pinned['on_hand'] is None and false_authority['on_hand']==161
 return {'full_source_and_true_pin':faithful['on_hand'],'omitted_source_original_pin':still_pinned['reason'],'omitted_source_if_caller_trusts_wrong_registry':false_authority['on_hand'],'omitted_delta':-17,'conclusion':'Matching a receipt proves membership as attested, not the independent truth or completeness of its issuer catalog.'}
if __name__=='__main__':print(json.dumps(run(Path(__file__).parent/'frozen'),indent=2))
