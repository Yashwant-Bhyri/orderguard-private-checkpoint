"""Prepare an internal paper handback. No retrieval, messaging, compliance decision or queue mutation."""
import hashlib,json,re
SCHEMA='og.paper.unsupported-handback/v1'
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def sha(x):return hashlib.sha256(x).hexdigest()
def valid_pin(x):return isinstance(x,str) and re.fullmatch('[a-f0-9]{64}',x) is not None
def text(x):return isinstance(x,str) and 0<len(x.strip())<=420

def fallback(reason):
    return {'schema':SCHEMA,'state':'unclassified','explanation':'No trusted reason has been established. Keep the original decision unresolved.',
            'issue':reason,'next_step':'Inspect the original internal receipt; do not invent a missing user document.',
            'owner_contact_requested':False,'external_send':False,'fetch_executed':False,'prior_hold_cleared':False,'permission_granted':False,'execution':'none','gaps':[]}

# A controlled producer registers capability, qualifying evidence and non-qualifying lookalikes.
# An untrusted model's free-form assertion is never a new mandate, task or escalation reason.
PROOF_TYPES={
 'inventory_membership':('inventory records custodian',
     'The opening and posting revisions listed in the independently admitted registry for this exact stockroom, item and cutoff.',
     'The same count, quantity or local identifier in a different room; a new unverified registry pin.'),
 'named_handoff':('case records custodian',
     'A receipt that matches the named receiving party and item, cites this case and was knowable by its review cutoff.',
     'A sender dispatch log, a receipt for another party, or an undated assertion that the item arrived.'),
 'delegated_operation':('delegation records reviewer',
     'An independently verified, in-force delegation naming this actor, scope and operation at this review time.',
     'General administrator status, an expired delegation, or permission to change a different rule.')}
KINDS={'runtime_unavailable','admission_refused','missing_fact','authority_unproven','binding_constraint_breached','advisory_disputed','explicit_owner_choice'}
def compile_handback(event,*,trusted_event_sha256,authorized_scope,known_at,effective_at):
    if not isinstance(event,dict) or not valid_pin(trusted_event_sha256) or sha(canon(event))!=trusted_event_sha256:return fallback('event_not_admitted')
    if event.get('scope')!=authorized_scope or event.get('known_at')!=known_at or event.get('effective_at')!=effective_at:return fallback('scope_or_cutoff_mismatch')
    if not all(text(event.get(k)) for k in ('case','scope','subject','source_kind')) or not valid_pin(event.get('observation_sha256')):return fallback('incomplete_identity')
    issues=event.get('issues')
    if not isinstance(issues,list) or not 1<=len(issues)<=8:return fallback('missing_or_excess_reasons')
    out={'schema':SCHEMA,'state':'handback_prepared','case':event['case'],'scope':authorized_scope,'subject':event['subject'],'known_at':known_at,'effective_at':effective_at,'source_kind':event['source_kind'],
         'source_receipt_sha256':event['observation_sha256'],'owner_contact_requested':False,'external_send':False,'fetch_executed':False,'prior_hold_cleared':False,'permission_granted':False,'execution':'none','gaps':[]}
    for item in issues:
        if not isinstance(item,dict) or not isinstance(item.get('kind'),str) or item['kind'] not in KINDS:return fallback('unknown_reason_type')
        kind=item['kind'];profile=item.get('profile');e=event['subject'];role=None;proof=None;not_proof=None
        if kind=='runtime_unavailable':
            if event['source_kind']!='runtime_observation' or item.get('model_ran') is not False:return fallback('runtime_reason_not_established')
            summary='No model judgment exists: the execution environment was unavailable.'
            if item.get('observed_cuda_init_code')==304:summary+=' The isolated driver reported CUDA initialization error 304.'
            role='runtime operator';step='Restore an independently approved isolated runtime or use the existing human review path; do not ask the owner for more evidence.'
            unreachable='infrastructure';proof='A verified local runtime meeting the frozen isolation and resource boundary, not a new customer document.';not_proof='The device count alone, or the outer queue process exiting normally.'
        elif kind in ('admission_refused','missing_fact','authority_unproven'):
            if not isinstance(profile,str) or profile not in PROOF_TYPES or (kind=='authority_unproven')!=(profile=='delegated_operation'):return fallback('unrecognized_or_misrouted_proof_type')
            role,proof,not_proof=PROOF_TYPES[profile]
            if kind=='admission_refused':
                if event['source_kind'] not in ('admission_observation','inventory_coverage'):return fallback('unverified_admission_failure')
                summary='The supplied evidence was not admitted for this scope. No replacement fact or zero is established.'
                step='Recheck the existing scoped record set against the pinned receipt. Keep the original cutoff; do not substitute another account or a new pin.'
                unreachable='source_admission'
            elif kind=='missing_fact':
                if event['source_kind']!='trusted_development_fact_review':return fallback('unverified_fact_gap')
                summary='The relevant fact is not established; that is not evidence it did not happen.'
                step='Check for the specified matching record in the already permitted internal source. If it was not knowable then, leave the historical answer unknown.'
                unreachable='factual_evidence'
            else:
                if event['source_kind']!='trusted_development_fact_review':return fallback('unverified_authority_gap')
                summary='Authority for this actor and operation is not established. No rule violation or owner-only decision has been proved.'
                step='Check the admitted delegation register first. Do not ask the owner to reauthorize an operation merely because a grant is missing from this view.'
                unreachable='authority_evidence'
        elif kind=='binding_constraint_breached':
            n=item.get('quantity');r=item.get('limit')
            if event['source_kind'] not in ('signed_rule_projection','checked_advisory') or not (type(n)==int and type(r)==int and n<r and text(item.get('unit'))):return fallback('unverified_numerical_breach')
            summary=f'The submitted action would leave {n} {item["unit"]}, below the documented minimum of {r}.'
            role='proposal reviewer';step='Return the submitted proposal for a revision that respects this limit; check revised eligibility separately. No extra document would make the current arithmetic pass.'
            unreachable='binding_rule';proof='Not a missing-fact request. A genuinely different proposal or separately effective authorized rule would require a new review.';not_proof='An adviser repeating its opinion or a note that does not amend the active rule.'
        elif kind=='advisory_disputed':
            if event['source_kind']!='checked_advisory' or not isinstance(item.get('contradictions'),list) or not item['contradictions'] or not all(text(s) for s in item['contradictions']):return fallback('no_confirmed_contradiction')
            summary='The model recommendation conflicts with the checked record or the operation actually requested.'
            parts=[]
            for code,brief in [('wrong_actor_authority_question','It treated acting under the current rule as changing that rule.'),('unsupported_claim_of_numeric_shortfall','It claimed a shortfall where the checked arithmetic shows none.'),('reported_arithmetic_does_not_match_record','Its reported arithmetic does not match the admitted quantities.')]:
                if code in item['contradictions']:parts.append(brief)
            if parts:summary+=' '+' '.join(parts)
            role='independent reviewer';step='Compare the stated grounds with the fixed source-linked projection. Keep the advice disputed and the fact visible; do not seek a new owner grant solely to make the explanation fit.'
            proof='Existing checked record and disputed grounds, reviewed side by side.';not_proof='More votes from the same model or a genuine but irrelevant quotation.';unreachable='model_interpretation'
        else:
            if event['source_kind']!='verified_reserved_choice' or item.get('owner_choice_attested') is not True or not valid_pin(item.get('source_ref')):return fallback('owner_escalation_not_established')
            summary='The admitted instruction explicitly reserves this choice for the owner.'
            role='human review coordinator';step='Prepare an unsent choice request for authorized review. No contact, consent or decision has occurred.'
            proof='A later response from the authorized decision maker bound to this exact choice; check it separately.';not_proof='A draft, provider acknowledgement or assumption that silence means yes.';unreachable='reserved_decision'
        fp=sha(canon([trusted_event_sha256,kind,profile,authorized_scope,known_at,effective_at,item]))
        if any(prev['proof_request_id']==fp for prev in out['gaps']):continue
        out['gaps'].append({'proof_request_id':fp,'state':'open_not_dispatched','cause':unreachable,'why':summary,'internal_reviewer_role':role,'next_step':step,
                            'what_could_resolve_this':proof,'what_does_not_count':not_proof,'binding':{'case':event['case'],'subject':e,'scope':authorized_scope,'known_at':known_at,'effective_at':effective_at}})
    out['until_resolved']='This handback does not answer the question, clear an existing restriction, or expand anyone’s authority.'
    return out
