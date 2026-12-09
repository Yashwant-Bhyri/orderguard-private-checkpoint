"""Truth-limited presenter for two already-computed receipt types; never decides an obligation."""
from checked_view import combine,receipt_digest

def envelope(*,subject,scope,unit,known,effective,claim_limit,source_kind,verified,values,receipt=None):
    f={'subject':subject,'scope':scope,'unit':unit,'known_at':known,'effective_at':effective,'source_kind':source_kind,
       'status':'observed' if verified else 'unavailable','claim_limit':claim_limit,'values':values if verified else {},'evidence_receipts':[receipt] if verified else []}
    return combine(f,expected_fact_sha256=receipt_digest(f))
def inventory(trusted_query,receipt_pin,observation):
    q=trusted_query; o=observation;fields=['depot','room','sku','unit']; scope=q['scope']
    if not all(isinstance(scope.get(k),str) and scope[k] for k in fields):raise ValueError('invalid authorized inventory identity')
    checked=(o.get('status')=='verified_complete' and o.get('scope')==scope and o.get('receipt_sha256')==receipt_pin and
             o.get('known_through')==q['known_through'] and o.get('effective_through')==q['effective_through'] and
             all(type(o.get(k))==int for k in ('opening_qty','net_posted','on_hand')) and o['opening_qty']+o['net_posted']==o['on_hand'])
    result=envelope(subject=scope['sku'],scope=scope['depot']+'/'+scope['room'],unit=scope['unit'],known=q['known_through'],effective=q['effective_through'],
                  claim_limit='Balance in the independently pinned posting inventory; not proof every upstream event was registered.',source_kind='pinned_inventory_coverage',
                  verified=checked,values={k:o.get(k) for k in ('opening_qty','net_posted','on_hand')},receipt=receipt_pin)
    if not checked:result['checked']['reason']=o.get('reason','receipt_not_proven')
    return result
def availability(*,subject,scope,known,effective,selected_set_admitted,independent_receipt):
    # Input originates at the evidence-availability verifier, not a model or untrusted document.
    res=envelope(subject=subject,scope=scope,unit='selected source set',known=known,effective=effective,
                 claim_limit='Only selected source availability; not economic finality, current applicability, full historical coverage or release authority.',
                 source_kind='selected_source_availability',verified=selected_set_admitted is True,
                 values={'admitted_selected_source_set':True},receipt=independent_receipt)
    res['semantic_readiness']={'obligation_adjudication':'not_implemented','discharge':'not_determined','release_authority':'not_determined'}
    return res
