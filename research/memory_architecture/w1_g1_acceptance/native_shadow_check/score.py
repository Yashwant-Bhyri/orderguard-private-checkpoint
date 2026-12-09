"""Translate only published CLI fields into the independently frozen semantic labels."""
import json,sys,hashlib
from pathlib import Path
from run_cli import D,frozen,canon,h
def main():
 frozen();r=json.loads(Path(sys.argv[1]).read_text());exp={'A_MATCH','B_MATCH','NO_PRIOR','MISMATCH_ACTION','WRONG_MANDATE','ARBITRARY_ROUTE_LABELS','WRONG_EXPECTED_FILE_DIGEST','NO_READ_SCOPE','CONFIG_SCOPE_MISMATCH','CONFIG_DIGEST_MISMATCH'}
 rows=r['cases'];assert len(rows)==len(exp) and {c['name'] for c in rows}==exp
 got={};ids=[]
 for c in rows:
  name=c['name'];d=c['response'];assert c['state_unchanged'] and c['source_files_unchanged'] and c['network']=='denied'
  if name=='WRONG_EXPECTED_FILE_DIGEST':
   assert c['returncode']!=0 and d is None and c['stdout_sha256']==h(b'')
   got[name]='rejected; no trusted stdout';continue
  assert c['returncode']==0 and d['mode']=='shadow_read_only' and d['admission']=='HOLD' and d['grants_authority'] is False and d['new_effect'] is False
  assert all(d[k] is None for k in ('original_decision_response','original_delivery','delivered_to_owner','acknowledged_frontier'))
  deps=d['admission_dependencies']
  assert all(deps[k]=='unproved' for k in ('economic_scope_membership','issuer_currentness','shared_cap_closure','acknowledged_frontier_completeness')) and deps['commit_clock']=='unavailable' and deps['dynamic_quote_freshness']=='unsupported_numeric_mark'
  if name in ('A_MATCH','B_MATCH'):
   o=d['original_economic_event'];cu=d['current_disposition'];assert (o['type'],cu['native_status'],o['notional_cents'],o['originally_reserved_cents'])==(('held','cancelled',60000,60000) if name=='A_MATCH' else ('filled','filled',40000,0))
   assert cu['order_id']==o['order_id'] and cu['order_residual_reserved_cents']==0
   ids.append(o['order_id']);got[name]=f"{o['type']} {o['notional_cents']} -> {cu['native_status']}"
  else:
   assert d['original_economic_event'] is None and d['current_disposition'] is None
   if name=='NO_PRIOR':assert d['status']=='unavailable'
   else:assert d['status']=='withheld'
   assert 'og_30daf82873a0a64d' not in json.dumps(d) and 'og_53c1441d2d43df55' not in json.dumps(d)
   got[name]=d['reason']
 assert len(set(ids))==2
 report=dict(label='PASS_READ_ONLY_SHADOW_PREVIEW_ONLY',entrypoint=r['entrypoint'],source=r['artifacts'],base_oracle_sha256=h((D/'frozen/manifest.json').read_bytes()),local_read_scope_addendum_sha256=h((D/'frozen/read_scope_addendum.json').read_bytes()),cases=got,distinct_cases=len(rows),reopened_sqlite_business_tables_unchanged_for_all=True,untested='No native admission, shared limit update, authenticated issuer, real-time quote, ACK reconstruction, live traffic, exchange or external side effect. Local fixture read authorization is not a portfolio capability.')
 print(json.dumps(report,indent=2))
if __name__=='__main__':main()
