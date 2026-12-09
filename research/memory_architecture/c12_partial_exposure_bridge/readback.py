"""Observe a native paper hold and a separately attributable execution tape. No change in liability is derived."""
import argparse,hashlib,json,subprocess,sys
from dataclasses import fields
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT/'python'))
from orderguard_autonomy.state import WorkingOrder,Reservation
LIFE=HERE.parent/'w1_paper_order_lifecycle';C12=HERE.parent/'c12_pending_exposure_view'
CASES=('partial','cancel-confirmed','corrected','conflict')
def need(v,e):
    if not v:raise ValueError(e)
def run_cli(command):
    p=subprocess.run([sys.executable,'-B',*map(str,command)],capture_output=True,text=True,timeout=15)
    if p.returncode:raise ValueError('UPSTREAM_READ_UNAVAILABLE')
    return json.loads(p.stdout)
def readback(case,expected_inc='sim-order/1'):
    need(case in CASES,'UNSUPPORTED_CASE')
    life=run_cli([LIFE/'inspect_order.py','--case',case,'--json'])
    c12=run_cli([C12/'view.py','--scope','shared','--json'])
    n=life['native_read_at_unknown_ack'];b=life['scope'];v=life['current'];ev=n['creation_event']
    need((b['native_order_id'],b['client_order_id'],b['native_action_sha256'],b['native_creation_sha256'])==
         (n['native_order_id'],n['client_order_id'],n['canonical_action_sha256'],ev['event_sha256']) and
         (n['snapshot_sha256'],b['tenant'],b['book'],b['mandate_id'])==
         ('6f8a7ecd2da55d44e108cd9a0a4724cb81f900f7f6bb098c51198b96fb078f34','DEMO','A','demo-lifecycle-A'),
         'NATIVE_READ_SCOPE_OR_INTENT_MISMATCH')
    need(not life['authorizes_trade'] and life['applied_ledger_mutations']==life['new_submissions']==life['new_cancellations']==0,'NOT_A_READ_ONLY_OBSERVATION')
    owned={'authority':'native receiver, only its own closed paper ledger at its verified event head','scope':{'tenant':b['tenant'],'book':b['book'],'mandate':b['mandate_id']},
           'order_id':n['native_order_id'],'client_key':n['client_order_id'],'action_sha256':n['canonical_action_sha256'],'creation_sha256':ev['event_sha256'],
           'snapshot_sha256':n['snapshot_sha256'],'owner_event_head':n['local_verified_head'],'status':n['local_status'],'owner_reported_held_USD_cents':n['local_reserved_cents'],
           'actual_original_acknowledgement':n['original_reply_or_delivery']}
    side=None
    if b['fixture_order_incarnation']!=expected_inc:
        link='SIDECAR_REQUESTED_INCARNATION_MISMATCH'
    else:
        link='MATCHED_FOR_OBSERVATION_ONLY'
        current=life['history'][-1]
        side={'receiver':b['fixture_receiver'],'fixture_order_incarnation':b['fixture_order_incarnation'],'tape_sha256':life['tape_sha256'],
              'enrollment':'fictional reports explicitly bind native action/creation hashes and scoped order; not a venue authentication',
              'known_seq':life['as_known_through_seq'],'evidence':current['source_evidence'],'state':v['state'],'accepted_units':v['accepted_units'],
              'executed_units':v['executed_units'],'cancelled_units':v['explicitly_cancelled_units'],'unclassified_units':v['unclassified_units'],
              'venue_executed_units':v['actual_venue_executed_units'],'settlement':v['settlement_status']}
    need(c12['result']=='PAPER_PENDING_VIEW','NO_NATIVE_AUTONOMY_READ')
    # Deliberately nominate the tempting same-quantity counterpart by its own FULL enrolled identity.
    # It is an adverse example, not a cross-system discovery or matching rule.
    alternatives=[o for o in c12['retained_working_originals'] if o['id']==['paper-stream/shared/inc-001','O2'] and o['reservation_id']=='firm/A/blue#1:O2']
    need(len(alternatives)==1,'NOMINATED_C12_OWNER_EVIDENCE_MISSING')
    o=alternatives[0]
    foreign={'owner':'Autonomy state replay of separately enrolled synthetic C12 stream','scope':c12['scope'],'head':c12['cut'],'order':o['id'],
             'reservation_id':o['reservation_id'],'original_key':o['original_idempotency_key'],'escrow_node':o['node'],'native_state':o['native_state'],
             'reported_reserved_USD_major':o['native_reserved_major_USD'],'remaining_order_units':o['native_remaining_units'],
             'relation':'NOT_AN_OWNER_OF_THE_RECEIVER_ROW; do not add, subtract or transfer these recorded amounts'}
    return {'schema':'c12.partial-exposure-read/1','cut':case,'native_local_owner':owned,'sidecar_display_binding':link,'sidecar_observation':side,
            'separate_c12_owner':foreign,'join':{'status':'NO_OWNER_BACKED_RESERVATION_EFFECT_BINDING','amount_releasable_USD_cents':None,
                   'shared_cap_headroom_USD_cents':None,'applied_reservation_effect':None,'may_admit_new_exposure':False,
                   'why':'receiver has no matching C12 original order key/reservation domain/incarnation and no owner-committed applied effect or revision; a fixture execution link is not that record'},
            'checked_native_record_types':{'WorkingOrder':[f.name for f in fields(WorkingOrder)],'Reservation':[f.name for f in fields(Reservation)]}}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--case',choices=CASES,default='corrected');p.add_argument('--expected-incarnation',default='sim-order/1');p.add_argument('--json',action='store_true')
    a=p.parse_args()
    try:r=readback(a.case,a.expected_incarnation)
    except (ValueError,OSError,KeyError,subprocess.SubprocessError) as e:print(json.dumps({'status':'UNAVAILABLE','reason':str(e),'headroom':None}));raise SystemExit(2)
    if a.json:print(json.dumps(r,indent=2))
    else:
        n=r['native_local_owner'];s=r['sidecar_observation'];print(f"Native paper order {n['client_key']}: {n['status']}, USD cents {n['owner_reported_held_USD_cents']} held at its recorded head.")
        if s: print(f"Fictional reports at cut {s['known_seq']}: {s['executed_units']} executed, {s['cancelled_units']} explicitly cancelled, {s['unclassified_units']} unclassified (None = unknown).")
        else:print('Fictional receipt withheld: wrong requested order incarnation.')
        print('C12 reservation linkage absent: no releasable dollars or spending headroom can be inferred.')
    raise SystemExit(0 if r['sidecar_display_binding']=='MATCHED_FOR_OBSERVATION_ONLY' else 2)
