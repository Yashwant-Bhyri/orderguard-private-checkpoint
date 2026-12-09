"""A read-only card over one nominated closed paper risk-domain cut. Never submit or reserve."""
import argparse,hashlib,json,sys
from collections import Counter,defaultdict
from pathlib import Path
HERE=Path(__file__).resolve().parent;sys.path.insert(0,str(HERE.parents[2]/'python'))
from orderguard_autonomy.state import verify_log,replay,Lifecycle,InvalidTransition
from orderguard_autonomy.admission import _bounds_all
PIN='953f9e3edb74ecae68f529b98a48903288ff322b9cdb48340b6883632c4a5fd6'
PERIOD='point_in_time_open_reservations'
def need(v,e):
    if not v:raise ValueError(e)
def measure(value):
    need(type(value) in {int,float} and float(value).is_integer() and 0<=value<2**53,'UNSUPPORTED_RESERVATION_PRECISION')
    return int(value)
def _card(reg,obs,name):
    need(reg['format']=='c12-local-pending-enrollment/1' and obs['format']=='c12-pending-observations/1','UNSUPPORTED_INPUT')
    d=reg['domains'][name]
    need({k for k,v in obs['streams'].items() if v.get('scope')==d['scope']}=={d['stream']},'UNENROLLED_OR_MISSING_DOMAIN_STREAM')
    need(d['declared_roster_complete'] is True and d['members'] and sum(x['stream']==d['stream'] for x in reg['domains'].values())==1,'SCOPE_MEMBERSHIP_UNPROVED')
    stream=obs['streams'].get(d['stream']);need(stream is not None,'MISSING_ENROLLED_STREAM')
    need(stream['scope']==d['scope'] and stream['cut_label']==d['cut_label'],'SCOPE_OR_CUT_MISMATCH')
    need(d['currency']==stream['currency']=='USD','CURRENCY_MISMATCH')
    need(d['period']==stream['period']==PERIOD,'PERIOD_OR_MEASURE_MISMATCH')
    agents=[m['agent'] for m in d['members']];members={(m['agent'],m['contract_id'],m['escrow_node']) for m in d['members']}
    need(len(agents)==len(set(agents)) and len(members)==len(agents),'AMBIGUOUS_MEMBERSHIP')
    seen={}; deliveries=stream['deliveries'];need(0<len(deliveries)<=2048,'UNSUPPORTED_DELIVERY_COUNT')
    for e in deliveries:
        n=e['seq'];need(type(n) is int and n>0,'INVALID_EVENT_SEQUENCE')
        need(n not in seen or seen[n]==e,'CONFLICTING_REDELIVERY')
        seen[n]=e
    rows=[seen[k] for k in sorted(seen)];head=d['head']
    need(type(head['seq']) is int and [r['seq'] for r in rows]==list(range(1,len(rows)+1)) and len(rows)==head['seq'] and rows[-1]['hash']==head['hash'],'PINNED_STREAM_FRONTIER_INCOMPLETE_OR_CHANGED')
    need(not verify_log(rows,[],set()),'NATIVE_LOG_INTEGRITY_FAILED') # no signature claimed
    # Native pure in-memory fold. Reject lost or multiply assigned original identities, even if an event can be folded.
    reserves=[e['event'] for e in rows if e['event']['kind']=='reserve']
    for key,part in [('order_id','order'),('idempotency_key','order'),('reservation_id','reservation')]:
        vals=[r[part][key] for r in reserves];need(all(isinstance(x,str) and x for x in vals) and len(vals)==len(set(vals)),'AMBIGUOUS_NATIVE_IDENTITY')
    need(all(r['order']['order_id']==r['reservation']['order_id'] and (r['order']['agent'],r['order']['contract_id'],r['reservation']['domain']) in members for r in reserves),'RESERVATION_OR_SCOPE_MAPPING_INCOMPLETE')
    state=replay(rows)
    working=state.working_orders();by_order=defaultdict(list)
    for r in state.reservations.values():by_order[r.order_id].append(r)
    need(set(by_order)=={o.order_id for o in working} and all(len(v)==1 for v in by_order.values()),'MISSING_OR_UNRESOLVED_WORKING_RESERVATION')
    # Avoid interpreting an unchanged reservation grant as an exact residual after fill, or as remaining account headroom.
    need(not any(state.positions.values()) and all(o.filled==0 for o in working),'PARTIAL_OR_FILLED_EXPOSURE_OUTSIDE_COMPARISON')
    items=[];per=Counter({a:0 for a in agents})
    for o in sorted(working,key=lambda x:x.order_id):
        r=by_order[o.order_id][0];need(state.by_key.get(o.idempotency_key)==o.order_id,'ORIGINAL_IDEMPOTENCY_BINDING_UNPROVED')
        amount=measure(r.notional_usd);per[o.agent]+=amount
        items.append({'id':[d['stream'],o.order_id],'reservation_id':r.reservation_id,'original_idempotency_key':o.idempotency_key,'agent':o.agent,'node':r.domain,
                      'native_state':o.state.value,'native_remaining_units':o.remaining,'native_reserved_major_USD':amount,'unknown_ack':o.state is Lifecycle.UNCERTAIN})
    cap=measure(d['comparison_cap_major_USD']);total=sum(per.values());extra=d['what_if_extra_major_USD']
    need(set(extra)<=set(agents) and all(type(v) is int and v>=0 for v in extra.values()),'SCENARIO_DOMAIN_OR_AMOUNT_MISMATCH')
    return {'result':'PAPER_PENDING_VIEW','scope':d['scope'],'cut':{'fixture_clock':d['cut_label'],'enrolled_stream':d['stream'],'seq':head['seq'],'hash':head['hash']},'coverage':'closed enrolled fixture only; no production or source completeness',
            'delivery_count':len(deliveries),'deduplicated_observations':len(deliveries)-len(rows),'unique_native_events':len(rows),
            'retained_working_originals':items,'per_agent_reserved_major_USD':dict(per),'pending_reserved_major_USD':total,
            'native_pending_position_bounds_by_symbol_in_shares':_bounds_all(state), 'comparison_cap_major_USD':cap,
            'scenario_only':{'extra_by_agent_major_USD':extra,'each_agent_if_considered_alone':{k:per[k]+v for k,v in extra.items()},'shared_committed_plus_one':{k:total+v for k,v in extra.items()},
                             'shared_committed_plus_all':total+sum(extra.values()),'over_comparison_cap_by':max(0,total+sum(extra.values())-cap)},
            'admission_or_release':'NONE; comparison only; no reservation created'}
def card(reg,obs,name):
    try:return _card(reg,obs,name)
    except (ValueError,KeyError,TypeError,OverflowError,RuntimeError,InvalidTransition) as e:return {'result':'UNAVAILABLE','reason':str(e),'pending_reserved_major_USD':None,'admission_or_release':'NONE'}
def read(regfile,obsfile,pin):
    b=Path(regfile).read_bytes()
    need(hashlib.sha256(b).hexdigest()==pin,'UNTRUSTED_ENROLLMENT')
    need(Path(obsfile).stat().st_size<=1024*1024,'INPUT_TOO_LARGE')
    return json.loads(b),json.loads(Path(obsfile).read_bytes())
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--scope',default='shared');p.add_argument('--json',action='store_true')
    p.add_argument('--observations',type=Path,default=HERE/'observations.json');p.add_argument('--enrollment',type=Path,default=HERE/'enrollment.json');p.add_argument('--trusted-enrollment-sha256',default=PIN)
    a=p.parse_args()
    try:r=card(*read(a.enrollment,a.observations,a.trusted_enrollment_sha256),a.scope)
    except (ValueError,OSError) as e:r={'result':'UNAVAILABLE','reason':str(e),'pending_reserved_major_USD':None}
    if a.json or r['result']!='PAPER_PENDING_VIEW':print(json.dumps(r,indent=2))
    else:
        w=r['scenario_only'];print(f"{r['scope']}: USD {r['pending_reserved_major_USD']} already reserved in {len(r['retained_working_originals'])} distinct orders; comparison cap USD {r['comparison_cap_major_USD']}.")
        for x in r['retained_working_originals']: print(f"  {x['agent']}: {x['id'][1]}, USD {x['native_reserved_major_USD']}, {x['native_state']}"+(" (missing ACK, still counted)" if x['unknown_ack'] else ""))
        if w['extra_by_agent_major_USD']:print(f"  Scenario only: {w['extra_by_agent_major_USD']}; jointly USD {w['shared_committed_plus_all']}, over comparison cap by USD {w['over_comparison_cap_by']}.")
        print(f"  {r['deduplicated_observations']} repeat observations ignored; no admission, booking or release.")
    raise SystemExit(0 if r['result']=='PAPER_PENDING_VIEW' else 2)
