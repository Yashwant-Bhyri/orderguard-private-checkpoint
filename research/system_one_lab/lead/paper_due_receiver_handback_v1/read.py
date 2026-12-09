"""Unsent owner view of one private paper review duty, a separate notice duty, and their recorded cuts."""
import argparse,hashlib,json
from datetime import datetime,date
from pathlib import Path
D=Path(__file__).resolve().parent
SRC=D.parents[2]/'order_engine/paper_due_after_receiver_gap_v1'
PIN='1c91ed57360e4b7438f3825c47a4e727db414c8b29ad5940df842f5ce665a4c0'
PIN_ORIG='a33e3d543f783d70b8f47ca1d897e45b5f0be0fe61232620d0d8115c31e31724'
BOOK='isolated-tenant/paper-book';ORIGINAL='paper-sim-approval'
def ck(x):
    if not x:raise ValueError('missing evidence')
def pin(p,h):
    b=p.read_bytes();ck(hashlib.sha256(b).hexdigest()==h);return json.loads(b)
def blank():
    return {'schema':'og.operator.paper-due-receiver/1','status':'unavailable','as_of':None,'review':None,
            'paper_source_evidence':None,'owner_notice_bookkeeping':None,'owner_delivery':None,
            'venue_execution':None,'economic_discharge':None,'action':'none','draft':'These records do not establish this review or its outcome.'}
def read(phase,expected_book=None,expected_original=None,expected_duty=None):
    if phase not in {'due','overdue','other-receipt','recovered','replay'} or expected_book not in (None,BOOK) or expected_original not in (None,ORIGINAL) or expected_duty not in (None,'B1'):return blank()
    names={'due':'due_gap','overdue':'overdue_gap','other-receipt':'wrong','recovered':'restored','replay':'replay'}
    try:
        d=pin(SRC/'observed.json',PIN);e=d['steps'][names[phase]]
        before=pin(SRC/'before.accountability.json',d['initial_bookkeeping_sha256'])
        after=pin(SRC/'after.accountability.json',d['final_bookkeeping_sha256'])
        old={r['id']:r for r in before['items']};now={r['id']:r for r in after['items']}
        ck(old['B2']==now['B2'] and old['B2']['status']=='open' and old['B1']['status']=='open' and now['B1']['status']=='closed')
        ck(e['owner_notification_duty']=='open' and e['delivery_or_economic_discharge']=='not_established' and e['public_fulfillment_status']=='not_established_by_this_read')
        day=date.fromisoformat(old['B1']['due']);at=datetime.fromisoformat(e['at']);late=(at.date()-day).days
        v=blank();v.update(status='observed_local_review',as_of=at.isoformat(),owner_notice_bookkeeping='open',
                           review={'id':'B1','recorded_due_date':day.isoformat(),'calendar_days_since_due':late,
                                   'bookkeeping_before':e['review_before'],'bookkeeping_after':e['review_after'],
                                   'bookkeeping_closures_in_step':e['bookkeeping_closures_in_step']})
        if phase in ('due','overdue'):
            ck(e['public_agenda']['open_orders'] is None and e['open_order_lookup']=='unavailable' and
               e['public_agenda']['account_read']['status']=='unavailable' and e['review_after']=='open' and
               e['selected_receipt'] is None and e['bookkeeping_closures_in_step']==0)
            desc='due today' if late==0 else f'{late} day overdue'
            v.update(paper_source_evidence={'status':'receiver_unavailable','original_effect':None},
                     draft=f"The review was {desc} and still open. The paper receiver could not be read; the order outcome was unknown. The separate duty to notify the owner was still open.")
        elif phase=='other-receipt':
            ck(e['selected_receipt']=='verified_local_original' and e['same_typed_review_requirement'] is False and
               e['review_after']=='open' and e['bookkeeping_closures_in_step']==0)
            v.update(paper_source_evidence={'status':'receipt_not_for_this_request','original_effect':None},
                     draft='The available receipt did not match this request, so it did not close the overdue review. The owner-notification duty remained open.')
        else:
            ori=pin(D.parent/'paper_original_effect_handback_v1/after-approval.json',PIN_ORIG)
            fact=ori['paper_original'];r=ori['read_evidence'];recovered=d['steps']['restored']
            ck(r['scope']==BOOK and r['original']==ORIGINAL and ori['status']=='verified_original_paper_occurrence' and
               recovered['event_hash']==fact['local_event_hash'] and recovered['reviewed_units']==fact['units_of_this_occurrence'] and
               recovered['native_effect_sequence']==fact['local_event_seq'] and e['same_typed_review_requirement'] is True and
               e['selected_receipt']=='verified_local_original' and e['review_after']=='closed' and
               e['bookkeeping_closures_in_step']==(phase=='recovered') and e['live_source_at_this_reviewer_step']=='pinned_local_snapshot_only')
            v.update(paper_source_evidence={'status':'matched_original_paper_receipt','occurrence_units':fact['units_of_this_occurrence'],'symbol':fact['symbol'],
                      'original_event_hash':fact['local_event_hash'],'issuer_reported_at_ms':recovered['source_reported_at_ms']})
            v['draft']=(f"At this review time the archived receiver record verified the same request's original {fact['units_of_this_occurrence']}-unit paper execution. "
                        +('Only the review was marked closed. ' if phase=='recovered' else 'The review was already closed; replay closed nothing else. ')
                        +'This is when the receipt was reviewed, not when the order executed. The owner-notification duty stayed open; delivery is unverified.')
        return v
    except (ValueError,KeyError,TypeError,OSError,IndexError):return blank()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('phase');p.add_argument('--expected-book');p.add_argument('--expected-original');p.add_argument('--expected-duty')
    print(json.dumps(read(**vars(p.parse_args())),indent=2,sort_keys=True))
