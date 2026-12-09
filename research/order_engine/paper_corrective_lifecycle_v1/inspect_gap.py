"""Offline source-capability probe: an adverse lower aggregate is NOT a fill correction."""
import json, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/'python'))
from orderguard_autonomy.state import ReservationLedger, Lifecycle, InvalidTransition, reconcile_events

def run():
    ledger=ReservationLedger()
    order='paper-source-gap'; sym='SYN'
    ledger.append({'kind':'reserve','order':{'order_id':order,'agent':'isolated','contract_id':'fixture-A','symbol':sym,'side':'buy','quantity':40,'limit_price':10,'idempotency_key':'isolated-original'},'reservation':{'reservation_id':'isolated-r','order_id':order,'domain':'fixture-A','notional_usd':400,'risk_units':1}})
    ledger.transition(order,Lifecycle.SUBMITTED)
    ledger.transition(order,Lifecycle.PARTIALLY_FILLED,39)
    before_head=ledger.head;before_seq=ledger.state.snapshot
    try:ledger.transition(order,Lifecycle.PARTIALLY_FILLED,38)
    except InvalidTransition as err: refusal=str(err)
    else:raise AssertionError('Unexpected native correction capability; reassess.')
    # Two alternative *surface inputs*, not two histories from a venue. Do not apply either event list.
    partial=reconcile_events(ledger.state,[{'order_id':order,'status':'partially_filled','filled':38}],None)
    cancelled=reconcile_events(ledger.state,[{'order_id':order,'status':'canceled','filled':38}],None)
    assert ledger.head==before_head and ledger.state.snapshot==before_seq
    assert [(v['kind'],v.get('filled')) for v in partial]==[('transition',39)]
    assert [(v['kind'],v.get('filled')) for v in cancelled]==[('transition',39),('release',None)]
    return {'scope':'isolated in-memory C12 ReservationLedger; no venue, durable receiver, or emitted corrective source event',
            'checkpoint':{'entries':before_seq,'local_chain_head':before_head,'prior_order_cumulative_units':39},
            'direct_decrease_refused':refusal,'fictional_external_order_total_units':38,
            'native_reconciliation_proposals_not_applied':{'partial':partial,'cancelled':cancelled},
            'any_proposal_identifies_original_execution_or_replacement':False,
            'unchanged_source_head_after_two_reads':ledger.head==before_head,
            'current_corrected_units':None,'cash_or_reservation_release_established_by_this_probe':False}
if __name__=='__main__':print(json.dumps(run(),indent=2,sort_keys=True))
