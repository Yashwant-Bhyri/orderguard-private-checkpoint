"""Read-only integration seam for frozen public paper-recovery receipts. No transport/DB imports."""
from __future__ import annotations
import hashlib
import json
from pathlib import Path
import sys

D=Path(__file__).resolve().parent
SOURCE=D.parents[2]/"order_engine/paper_same_receiver_v1/readbacks"
sys.path.insert(0,str(D.parent/"authority_math_adapter"))
from checked_view import combine,receipt_digest

def sha(b):return hashlib.sha256(b).hexdigest()
def req(c):
    if not c: raise ValueError("unadmitted")
def unique(items):
    d={}
    for k,v in items:
        if k in d:raise ValueError("duplicate")
        d[k]=v
    return d
def admitted(raw,pin):
    req(type(raw) is bytes and 0<len(raw)<=64*1024 and sha(raw)==pin)
    r=json.loads(raw.decode("utf-8"),object_pairs_hook=unique)
    req(type(r) is dict and r["schema"]=="og.stitched-paper-recovery/1")
    req(r["may_resend"] is False and all(r[k] is None for k in ("original_ack","venue_outcome","owner_delivery","remaining_working_units")))
    return r
def checked(subject,scope,refs,values,limit,known_at):
    fact={"subject":subject,"scope":scope,"source_kind":"native closed stitched paper recovery",
          "unit":"caller record and local receiver observation","effective_at":"local recovery cut only; not venue time",
          "known_at":known_at,"status":"observed","values":values,"evidence_receipts":refs,"claim_limit":limit}
    return combine(fact,expected_fact_sha256=receipt_digest(fact))
def gap(reason):
    return {"schema":"og.operator.stitched-paper-read/v1","status":"unavailable","basis":reason,
            "caller_intent":None,"local_receiver":None,"original_ack":None,"venue_outcome":None,
            "owner_delivery":None,"remaining_working_units":None,"permission":False,"may_resend":False,"performed_lookup":False,
            "operator_note":"No eligible joined record was established for this read. Do not infer non-submission, reuse an ID, or retry."}

def caller_intent(r):
    c=r['caller'];a=c['anchor'];e=a['enrollment'];act=a['action']
    req(c['status']=='original_anchor_observed' and c['original_delivery'] is None and
        c['retry_authorized'] is False and c['venue_outcome'] is None and a['phase']=='original_outcome_unconfirmed' and
        sha(json.dumps(a,sort_keys=True,separators=(',',':')).encode())==c['anchor_sha256'])
    req(e['receiver_epoch']=='local:'+e['mandate_id'] and e['version']=='og.paper-caller-slot/1' and
        all(isinstance(e[k],str) and e[k] for k in ('caller_id','tenant','book','client_order_id','intent_instance','store_incarnation','sdk_material_sha256')))
    return {'client_order_id':e['client_order_id'],'caller_id':e['caller_id'],'tenant':e['tenant'],'book':e['book'],
            'mandate_id':e['mandate_id'],'receiver_epoch':e['receiver_epoch'],'store_incarnation':e['store_incarnation'],
            'intent_instance':e['intent_instance'],'sdk_material_sha256':e['sdk_material_sha256'],'action':act,
            'anchor_sha256':c['anchor_sha256']}
def bound_paper_hold(r, intent):
    receiver=r['receiver'];cl=r['closure'];row=r['material_observation']
    p=receiver['provenance'];state=receiver['current_disposition'];event=receiver['original_economic_event']
    act=intent['action']; req(all(cl[k]==intent[k] for k in ('tenant','book','mandate_id','receiver_epoch')))
    req(cl['authority'] is False and cl['origin']=='closed_disposable_receiver_custodian' and
        receiver['mode']=='shadow_read_only' and receiver['status']=='observed' and receiver['new_effect'] is False and
        receiver['grants_authority'] is False and receiver['original_delivery'] is None and
        receiver['request_id']==row['clientOrderId']==intent['client_order_id'] and
        p['physical_sha256']==cl['physical_sha256'] and p['head']==state['current_native_head']==cl['native_head'] and
        row['orderId']==state['order_id']==event['order_id'] and row['symbol']==act['symbol'] and
        row['side'].lower()==act['side'] and row['quantity']==act['quantity'] and row['limitPrice']==act['limit_price'] and
        row['status'].lower()==state['native_status']=='held' and event['type']=='held' and row['fillPrice'] is None and
        cl['reservation_unit']=='USD_cents' and type(state['order_residual_reserved_cents']) is int)
    return {'source_kind':'same closed paper receiver','status_at_cut':'held','local_order_id':state['order_id'],
            'native_head':cl['native_head'],'physical_sha256':cl['physical_sha256'],'reservation_in_usd_cents':state['order_residual_reserved_cents'],
            'limit':'Local reserve for this paper order only, not spendable cash or a venue fill.'}
