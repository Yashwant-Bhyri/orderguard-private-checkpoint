"""Independent observation joins pinned native exports to the originally retained stage transcript.
This is a read-only test oracle; it is NOT the S0 implementation."""
import json,hashlib
from pathlib import Path
from materialize_exports import D,P,freeze,h
def run():
 m=freeze();n=D/'native_exports';mf=json.loads((n/'MANIFEST.json').read_text());audit={};src=json.loads((P/'result.json').read_text())['observations']
 for key,name in [('A','paper.sqlite'),('B','paper-b.sqlite')]:
  raw=(n/(key+'.json')).read_bytes();assert h(raw)==mf['exports'][key]
  x=json.loads(raw);pin=m['scope_data'][name];v=x['verification'];assert v['ok'] and v['problems']==[] and v['head']=={'seq':pin['seq'],'hash':pin['head']}
  assert x['meta']['mandate_id']==pin['mandate_id'] and len(x['orders'])==1;record=x['orders'][0];assert record['client_order_id']=='O1';fixed=record['trusted_price']
  assert (record['status'],record['notional_cents'],fixed)==(('cancelled',60000,100) if key=='A' else ('filled',40000,100))
  audit[key]={'status':record['status'],'scoped_order_id':record['order_id'],'inclusive_known_stamped_cents':record['notional_cents'],'trusted_price_value':fixed,'quote_freshness':'not established by observed scalar','actual_original_delivery':'not established','verified_source_head':v['head'],'event_sequence':[e['type'] for e in x['events']]}
 assert audit['A']['scoped_order_id']!=audit['B']['scoped_order_id']
 old=src['native_seed'];assert old['decisions']['held']['ledgerEffect'] is False and old['decisions']['held']['decision']=='held'
 assert old['usedUsd']==600 and old['orders'][0]['status']=='held' and old['orders'][0]['notionalUsd']==600
 assert old['events'][0]['hash']==json.loads((n/'A.json').read_text())['events'][0]['hash']
 assert old['decisions']['too_much']['decision']=='denied'
 audit['A_earlier_recorded_observation']=dict(held_usage_cents=60000,ledger_effect_flag=False,observed_stage='native_seed',snapshot_header='not a separate held-only DB',new_release_or_current_permission=False)
 print(json.dumps({'class':'PINNED_PRIOR_NATIVE_EVIDENCE_ONLY; NOT AN S0 READER PASS','scopes':audit},indent=2))
if __name__=='__main__':run()
