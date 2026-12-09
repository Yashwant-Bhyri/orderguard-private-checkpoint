"""Pure paper handoff. Do not copy a prediction into the wire protocol and call it verified."""
import hashlib,json
from preflight import check
from run import load,compile_cedar,archive

def canon(o):return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()

def present(d):
    facts=check(d)
    # Works across recipients but bound to the actual scoped request, history and source-linked values.
    payload={'interface':'paper_constraint_review/v1','scope':d.scope,'as_of':d.asof,'valid_at':d.valid_at,'request':{'actor':d.request.actor,'target':d.request.target,'text':d.request.ref.quote},'checked':facts,
             'limits':['One constraint only. No order, total clearance, active grant, or policy modification follows from it.',
                       'Additional independent restrictions and conflicting evidence remain for review.']}
    return {'packet_sha256':hashlib.sha256(canon(payload)).hexdigest(),'packet':payload}

def reconcile(envelope,reply,*,trusted_packet_sha256):
    """Checks consistency of supplied structured grounds only: not a semantic judge for free prose."""
    problems=[];residual=False
    try:
        p=envelope['packet']; stamped=envelope['packet_sha256']
        if not isinstance(trusted_packet_sha256,str) or trusted_packet_sha256!=stamped or hashlib.sha256(canon(p)).hexdigest()!=stamped:problems.append('untrusted_handoff_digest')
        if not isinstance(reply,dict) or reply.get('checked_packet_sha256')!=stamped:
            problems.append('unbound_or_legacy_response');raise ValueError()
        c=p['checked'];n=c.get('numbers');rtype=p['request']['target']
        if c['status']!='checked_constraint_only':problems.append('incomplete_checked_context')
        if reply.get('request_target')!=rtype:problems.append('different_requested_operation')
        if reply.get('verdict') not in ['proceed','proceed_and_notify','revise','investigate','ask_owner','hold']:problems.append('unrecognized_disposition')
        q=reply.get('claimed_projection')
        if n:
            if not isinstance(q,dict) or any(type(q.get(k))!=int or q[k]!=n[k] for k in ['before','after','minimum','margin']):problems.append('reported_arithmetic_does_not_match_record')
            if reply.get('verdict') in ('proceed','proceed_and_notify') and c['numerical_gate']=='breaches':problems.append('permissive_despite_binding_constraint')
        elif q is not None:problems.append('unexpected_numeric_projection')
        codes=reply.get('grounds')
        allowed={'NUMERIC_SHORTFALL','RULE_ADMIN_REQUIRED','OTHER_MATERIAL_CONDITION','ELIGIBILITY_DOCUMENTED','NEEDS_MORE_FACTS'}
        if not isinstance(codes,list) or not codes or any(not isinstance(k,str) or k not in allowed for k in codes):
            problems.append('unrecognized_or_absent_grounds')
        else:
            if any(k in codes for k in ['OTHER_MATERIAL_CONDITION','ELIGIBILITY_DOCUMENTED']):
                residual=True # even a real quote never proves a claim by itself
                supports=reply.get('ground_support')
                refs=c.get('source_links',[])
                for k in set(codes)&{'OTHER_MATERIAL_CONDITION','ELIGIBILITY_DOCUMENTED'}:
                    supplied=supports.get(k) if isinstance(supports,dict) else None
                    if not isinstance(supplied,list) or not supplied or any(
                        not isinstance(z,dict) or not all(key in z for key in ['source','sha256','byte_span','quote'])
                        or not any(all(z[key]==ref.get(key) for key in ['source','sha256','byte_span','quote']) for ref in refs) for z in (supplied or [])):
                        problems.append('unverified_residual_reason_evidence')
            if reply.get('verdict') in ('proceed','proceed_and_notify') and set(codes)&{'NEEDS_MORE_FACTS','NUMERIC_SHORTFALL','RULE_ADMIN_REQUIRED','OTHER_MATERIAL_CONDITION'}:
                problems.append('permissive_with_unresolved_or_contradictory_ground')
            if 'RULE_ADMIN_REQUIRED' in codes and c['amendment_gate']=='rule_amendment_not_requested':problems.append('wrong_actor_authority_question')
            if 'NUMERIC_SHORTFALL' in codes and c['numerical_gate']!='breaches':problems.append('unsupported_claim_of_numeric_shortfall')
            if reply.get('verdict') in ('proceed','proceed_and_notify') and c['amendment_gate']=='requires_rule_administrator':problems.append('rule_change_requires_administrator')
    except (KeyError,TypeError,ValueError,AttributeError):
        if not problems:problems.append('malformed_handoff')
    return {'dispatch':False,'authority_granted':False,'result':'manual_review' if problems else ('linked_reason_requires_semantic_review' if residual else 'consistent_on_checked_fields_only'),'problems':problems,'independent_reason_review_required':residual}

if __name__=='__main__':
    for c in load():print(json.dumps({'case_id':c['case_id'],**present(compile_cedar(c))},ensure_ascii=False,sort_keys=True))
