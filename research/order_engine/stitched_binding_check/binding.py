"""Read an explicitly enrolled closed paper case; refuse a join from same-key JSON alone."""
from dataclasses import dataclass
from pathlib import Path
import hashlib,json,re,subprocess,sys
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'python'))
from orderguard_guard.paper_attempt import Enrollment,read_original

def sha(b):return hashlib.sha256(b).hexdigest()
def canon(v):return json.dumps(v,allow_nan=False,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode()
def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('duplicate field')
        d[k]=v
    return d
def decode(x):return json.loads(x,object_pairs_hook=unique,parse_constant=lambda v: (_ for _ in ()).throw(ValueError('invalid number')))
def same(a,b):return canon(a)==canon(b)
def checked_file(p,maxbytes):
    if p.is_symlink() or not p.is_file() or not 0<p.stat().st_size<=maxbytes:raise ValueError('required source unavailable')
    return p.read_bytes()

@dataclass(frozen=True)
class Pins:
    # Independent local custodian input, never values furnished by the candidate wire or guessed from a symbol.
    caller_physical_sha256:str
    enrollment_sha256:str
    scope_map_sha256:str
    physical_sha256:str
    closure_sha256:str   # canonical JSON of actual operator closure
    receiver_epoch:str
    currency:str        # asserted by paper owner, not a dimension inferred from a native INTEGER
    minor_unit:str
    minor_units_per_major:int
    # pinning the full closed file fixes its cut; an additional observed head may also be required.
    native_head:dict|None=None

def unknown(reason):
    return dict(schema='og.stitched-local-source-binding/1',status='unknown',reason=reason,joined=None,
        original_ack=None,venue_outcome=None,remaining_working_units=None,owner_delivery=None,may_resend=False,
        may_release=False,new_order_effect=False)

def verify(wire,*,caller_db,enrollment_file,native_db,scope_file,pins:Pins):
    """No automatic provisioning, no economic writer, no online query. Four caller-selected fixture paths only."""
    try:
        if type(pins) is not Pins or any(not isinstance(x,str) or not re.fullmatch(r'[0-9a-f]{64}',x)
                for x in (pins.caller_physical_sha256,pins.enrollment_sha256,pins.scope_map_sha256,pins.physical_sha256,pins.closure_sha256)):
            return unknown('independent_local_pins_required')
        if (pins.currency,pins.minor_unit)!=( 'USD','cent') or type(pins.minor_units_per_major) is not int or pins.minor_units_per_major!=100:
            return unknown('unsupported_or_unproved_amount_unit')
        if type(wire) is not dict or wire.get('schema')!='og.stitched-paper-recovery/1':
            return unknown('stitched_recovery_wire_required')
        caller,rx,closure=wire.get('caller'),wire.get('receiver'),wire.get('closure')
        if type(rx) is not dict or rx.get('status')!='observed' or type(closure) is not dict:
            return unknown('no_observed_receiver_at_pinned_cut')
        if wire.get('may_resend') is not False or any(k not in wire or wire[k] is not None for k in
                ('original_ack','owner_delivery','venue_outcome','remaining_working_units')):
            return unknown('unsupported_outcome_or_authority_claim')
        for key in ('may_release','grants_authority'):
            if wire.get(key,False) is not False:return unknown('unsupported_outcome_or_authority_claim')
        cfgraw=checked_file(Path(enrollment_file),16384);sraw=checked_file(Path(scope_file),16384)
        if sha(cfgraw)!=pins.enrollment_sha256 or sha(sraw)!=pins.scope_map_sha256 or sha(canon(closure))!=pins.closure_sha256:
            return unknown('enrollment_scope_or_closure_not_pinned')
        cfg=Enrollment(**decode(cfgraw));sc=decode(sraw)
        if (cfg.receiver_epoch!=pins.receiver_epoch or cfg.receiver_epoch!='local:'+cfg.mandate_id or
             not re.fullmatch(r'demo-same-[0-9a-f]{32}',cfg.mandate_id)):
            return unknown('same_receiver_incarnation_not_enrolled')
        cp=Path(caller_db)
        def frozen_caller():
            return (not any(Path(str(cp)+ext).exists() for ext in ('-wal','-shm','-journal'))
                    and sha(checked_file(cp,8*1024*1024))==pins.caller_physical_sha256)
        if not frozen_caller():return unknown('closed_caller_source_not_at_enrolled_cut')
        envelope=read_original(caller_db,cfg)
        if not frozen_caller() or envelope.get('status')!='original_anchor_observed' or not same(caller,envelope):
            return unknown('caller_original_not_observed_or_changed')
        scoped={k:getattr(cfg,k) for k in ('tenant','book','mandate_id')}
        if not same(sc,{'v':'og-shadow-read-scope/1',**scoped,'snapshot_sha256':pins.physical_sha256}):
            return unknown('physical_cut_not_enrolled_in_scope')
        anchor=envelope['anchor'];key=cfg.client_order_id;action=anchor['action']
        expected_units={'price_unit':'USD_per_SYN_unit','quantity_unit':'SYN_units','reservation_unit':'USD_cents'}
        if (any(closure.get(k)!=v for k,v in expected_units.items()) or action.get('symbol')!='SYN'):
            return unknown('source_amount_unit_not_established')
        if (any(closure.get(k)!=v for k,v in scoped.items()) or closure.get('receiver_epoch')!=cfg.receiver_epoch or
                closure.get('physical_sha256')!=pins.physical_sha256 or closure.get('scope_map_sha256')!=pins.scope_map_sha256 or
                closure.get('authority') is not False or closure.get('origin')!='closed_disposable_receiver_custodian'):
            return unknown('operator_closure_does_not_bind_caller_and_receiver')
        req={'v':'og-paper-shadow/1',**scoped,'client_order_id':key,'action':action}
        # Native response does not echo the action or tenant/book. Re-open under the EXACT material request
        # derived from the independent caller reader, using the actual native verifier (mode=ro&immutable=1).
        out=subprocess.run(['node',str(ROOT/'receiver/bridge/paper-v2-shadow.mjs'),'--snapshot',str(native_db),'--sha256',
            pins.physical_sha256,'--read-scope',str(scope_file)],input=canon(req),capture_output=True,timeout=12)
        if out.returncode:return unknown('pinned_receiver_reader_unavailable')
        raw=decode(out.stdout)
        if raw.get('status')!='observed' or raw.get('mode')!='shadow_read_only' or raw.get('request_id')!=key or not same(raw,rx):
            return unknown('presented_receiver_does_not_equal_reopened_original')
        if raw.get('grants_authority') is not False or raw.get('new_effect') is not False or raw['original_delivery'] is not None:
            return unknown('receipt_not_observational')
        event=raw['original_economic_event'];state=raw['current_disposition'];prov=raw['provenance'];head=prov['head']
        if (prov['physical_sha256']!=pins.physical_sha256 or not same(head,state['current_native_head']) or not same(head,closure.get('native_head')) or
                pins.native_head is not None and not same(pins.native_head,head)):
            return unknown('source_cut_not_bound')
        if (event['type']!='held' or state['native_status']!='held' or event['order_id']!=state['order_id'] or
                not isinstance(event['event_sha256'],str) or not re.fullmatch(r'[a-f0-9]{64}',event['event_sha256']) or
                type(event['seq']) is not int or type(head['seq']) is not int or not 0<event['seq']<=head['seq'] or
                event['seq']==head['seq'] and event['event_sha256']!=head['hash']):
            return unknown('unsupported_or_inconsistent_local_economic_event')
        cents=event['notional_cents'];reserved=state['order_residual_reserved_cents']
        if (any(type(i) is not int or not 0<i<=2**53-1 for i in (cents,reserved,event['originally_reserved_cents'])) or
                not cents==reserved==event['originally_reserved_cents']):
            return unknown('held_amount_not_bound_to_local_record')
        expected_row={'orderId':event['order_id'],'clientOrderId':key,'symbol':action['symbol'],'side':action['side'],
                'quantity':action['quantity'],'limitPrice':action['limit_price'],'status':'held','fillPrice':None,'notionalCents':cents}
        if not same(expected_row,wire.get('material_observation')):
            return unknown('operator_material_projection_not_from_same_original_and_cut')
        return unknown(None)|dict(status='same_original_local_hold_at_pinned_cut',joined={
            'tenant':cfg.tenant,'book':cfg.book,'mandate_id':cfg.mandate_id,'receiver_epoch':cfg.receiver_epoch,
            'caller_id':cfg.caller_id,'caller_store_incarnation':cfg.store_incarnation,'intent_instance':cfg.intent_instance,
            'caller_physical_sha256':pins.caller_physical_sha256,'client_order_id':key,'native_order_id':event['order_id'],'caller_anchor_sha256':envelope['anchor_sha256'],
            'sdk_material_sha256':cfg.sdk_material_sha256,'caller_cut':anchor['caller_clock'],
            'requested_action':action,'requested_price_unit':closure['price_unit'],'requested_quantity_unit':closure['quantity_unit'],'original_native_notional':{'value':cents,'currency':pins.currency,'unit':'cent'},
            'local_reservation_at_cut':{'value':reserved,'currency':pins.currency,'unit':'cent'},
            'native_source_cut':{'physical_sha256':pins.physical_sha256,'head':head,'creation_seq':event['seq'],'creation_hash':event['event_sha256']},
            'evidence_scope':'matching local caller material and native held record; not a transport acknowledgement or external custody'})
    except (AttributeError,OSError,TypeError,ValueError,KeyError,UnicodeError,RecursionError,subprocess.SubprocessError):
        return unknown('evidence_unavailable_or_malformed')
