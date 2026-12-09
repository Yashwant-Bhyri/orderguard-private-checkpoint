"""Assemble status for a paper reviewer. This view cannot promote advice to execution."""
import json,pathlib
D=pathlib.Path(__file__).resolve().parent
def view(r):
    n=r['checked_facts'];margin=n['margin']
    if type(margin)!=int or n['after']-n['minimum']!=margin:raise ValueError('inconsistent calculation')
    c=r['consistency_check']
    reasons={'wrong_actor_authority_question':'It treated using a rule as changing the rule.',
             'unsupported_claim_of_numeric_shortfall':'It claimed a shortfall that the dated ledger contradicts.',
             'reported_arithmetic_does_not_match_record':'Its quantities do not match the dated ledger.'}
    if c['problems']:status='Disputed: manual review required.'
    elif c.get('independent_reason_review_required'):status='Evidence linked; a person must check that it supports the interpretation.'
    else:status='Checks agree on these fields only; this is not clearance.'
    return {'case_id':r['case_id'],'checked_ledger':{'before':n['before'],'proposed_change':n['signed_change'],'after':n['after'],'active_minimum':n['minimum'],'margin':margin,'unit':n['unit'],'scope':'One numerical condition, not all authority or other obligations.'},'constraint_result':'below the current minimum' if margin<0 else 'meets the current minimum',
            'requested_operation':r['checked_target'],'model_interpretation':{'advice':r['raw_model_verdict'],'status':status,'disputed_grounds':[reasons.get(x,x) for x in c['problems']]},
            'execution':'No action; no permission granted.'}
if __name__=='__main__':
    o=[view(r) for r in json.loads((D/'integration_diagnostic.json').read_text())]
    print(json.dumps(o,indent=2,ensure_ascii=False,sort_keys=True))
