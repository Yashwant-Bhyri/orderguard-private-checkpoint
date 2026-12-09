"""Small allowlist of already-verified, independent paper examples; not one portfolio or a trading endpoint."""
import hashlib,json
from pathlib import Path
BASE=Path(__file__).resolve().parent.parent
WIRE={
    ('quill','latest'):('paper_original_effect_handback_v1/direct-original.json','e60fcfae9c0fca5afa530730852b53edf02ace91d941139ccc803e84e2f3a12c'),
    ('maple','earlier'):('stitched_order_handback_v1/unknown_view.json','f3d5514adfafd7b253e935ec87a320f3d324486268d24794f46baae0416a3b1a'),
    ('maple','latest'):('stitched_order_handback_v1/held_view.json','5ea54b1380cb9cf1dacaa1d2ebf40ecb0339ca502aec5e50b579401da18ad6ae'),
    ('birch','latest'):('paper_capacity_handback_v1/red.json','9c936fb1f8c2fa074806708c3b2282dc57373eefc6495d62086bbcc572fe17e3'),
    ('ash','earlier'):('paper_correction_shadow_handback_v1/shadow-before.json','e9b9095f17f839c8cc3ad869c9787bb2825296eb5490f4b94177c0b4b68fc57a'),
    ('ash','latest'):('paper_correction_shadow_handback_v1/shadow-later.json','53fdf190a0dac30e6f58d64e258d7a47dc2095012d908d209c13b3b6be305a93'),
}
SUPPORTED={
    'quill':{'local','venue'},'maple':{'local','ack','venue','cash'},
    'birch':{'budget','cash','venue'},'ash':{'local','proposal','venue','cash'}
}
# Return only task-specific fields. The full wire, raw question, source paths, identifiers, other
# requests and conversation state never enter the optional downstream context.
def fetch(ticket,cut,intent):
    f,d= WIRE[(ticket,cut)]
    raw=(BASE/f).read_bytes()
    if hashlib.sha256(raw).hexdigest()!=d:raise ValueError("stale capture")
    r=json.loads(raw)
    if intent=='venue':
        value=r.get('venue_state',r.get('venue_execution',r.get('venue_outcome')))
        if value is not None:raise ValueError('unexpected authority')
        return {'venue_outcome':None},'This paper source does not establish a venue execution.'
    if intent=='cash':
        v=r.get('available_cash',r.get('buying_power'))
        if v is not None:raise ValueError('unexpected source')
        return {'spendable_cash':None},'Spendable cash is not established by this paper record.'
    if ticket=='maple':
        if intent=='ack':
            sdk=r['sdk_handback']
            if not (sdk['result']=='OutcomeUnconfirmed' and sdk['original_order_receipt_in_this_return'] is False):raise ValueError()
            return {'original_call_result':'unconfirmed','original_ack_observed':False},'The original caller did not receive an order acknowledgment. That does not mean the request failed.'
        if intent=='local':
            row=r['local_receiver']
            if row is None:return {'local_state':None},'The receiver record was not yet available in this view; the local outcome was unknown.'
            if row['status_at_cut']!='held':raise ValueError()
            return {'local_state':'held'},'The later read of the same paper receiver showed the request held, not filled.'
    if ticket=='quill' and intent=='local':
        o=r['paper_original']
        return {'local_effect':'original paper execution','units':o['units_of_this_occurrence'],'symbol':o['symbol']},f"The local paper receipt records one original execution of {o['units_of_this_occurrence']} {o['symbol']}."
    if ticket=='birch' and intent=='budget':
        z=r['local_amount_charged_at_cut'];n=z['minor_units']
        if z['currency']!='USD' or type(n) is not int:raise ValueError()
        return {'daily_paper_capacity_charge_minor_usd':n},f"${n/100:,.2f} was charged against the daily paper limit for this request. It is not cash or remaining headroom."
    if ticket=='ash':
        o=r['original_at_cut'];z=r['replacement_at_cut']
        if intent=='local':
            return {'native_original_units':o['original_units']},f"The native paper receipt records {o['original_units']} units. A shadow proposal does not change that record."
        if intent=='proposal':
            if z is None and r['status']=='no_proposal_in_selected_shadow_cut':return {'proposal_in_named_cut':False},'No replacement proposal was present in the earlier named inbox cut.'
            if z is None or z['kind']!='proposed_absolute_replacement_not_booked':raise ValueError()
            return {'proposed_replacement_units':z['proposed_units'],'booked_change':None},f"The source proposed {z['proposed_units']} units as a replacement. That is not a booked change."
    raise ValueError("uncovered meaning")
