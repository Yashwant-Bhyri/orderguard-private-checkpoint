"""Public wire admission. Caller trust comes from a separately admitted source, never from JSON itself."""
import hashlib,json
from dataclasses import asdict
from preflight import Doc,Ref,Quantity,Posting,Restriction,Request,Dossier,check
from handoff import canon,present
FAMILY='integer_minimum/v1'
def encode(d):
    data=asdict(d);data['expected_booking_ids']=sorted(d.expected_booking_ids) if d.expected_booking_ids is not None else None
    return canon({'schema':'paper_admission/v1','family':FAMILY,'dossier':data})
def admit(bb,*,admitted_sha256,authorized_scope,asof,valid_at):
    base={'dispatch':False,'authority_granted':False,'admission':'unsupported','packet':None}
    if not isinstance(bb,bytes) or len(bb)>262144:return {**base,'issue':'input_budget_or_type'}
    if not isinstance(admitted_sha256,str) or hashlib.sha256(bb).hexdigest()!=admitted_sha256:return {**base,'admission':'gap','issue':'untrusted_ingress_digest'}
    try:
        obj=json.loads(bb)
        if not isinstance(obj,dict) or obj.get('schema')!='paper_admission/v1' or obj.get('family')!=FAMILY:return {**base,'issue':'no_verified_semantic_adapter'}
        if set(obj)!= {'schema','family','dossier'}:raise ValueError('unexpected_wire_fields')
        d=obj['dossier']
        if set(d)!=set(Dossier.__dataclass_fields__):raise ValueError('invalid_dossier_fields')
        if not authorized_scope or d['scope']!=authorized_scope or type(d['asof'])!=int or type(d['valid_at'])!=int or (asof,valid_at)!=(d['asof'],d['valid_at']):raise ValueError('untrusted_scope_or_cutoff')
        if not isinstance(d['docs'],list) or len(d['docs'])>256 or not isinstance(d['postings'],list) or len(d['postings'])>1024:raise ValueError('packet_budget')
        def qty(q):return Quantity(q['amount'],q['unit'],Ref(**q['ref']),q['sense'])
        w=d['rule'];r=d['request'];expected=d['expected_booking_ids']
        if expected is not None and (not isinstance(expected,list) or any(not isinstance(i,str) for i in expected) or len(set(expected))!=len(expected)):raise ValueError('malformed_coverage_receipt')
        view=Dossier(d['scope'],d['asof'],d['valid_at'],d['unit'],tuple(Doc(**z) for z in d['docs']),qty(d['opening']),
                     tuple(Posting(z['event'],qty(z['q'])) for z in d['postings']),None if expected is None else frozenset(expected),
                     Restriction(qty(w['limit']),Ref(**w['policy']),Ref(**w['active_rule']),w['actor_admin']),
                     Request(r['actor'],r['target'],Ref(**r['ref']),qty(r['q']) if r['q'] is not None else None),tuple((Ref(**ref),role) for ref,role in d['qualifiers']))
        packet=present(view)
        if packet['packet']['checked']['status']!='checked_constraint_only':
            return {**base,'admission':'gap','issue':'incomplete_or_invalid_evidence','packet':packet}
        return {**base,'admission':'admitted_to_advisory_comparison_only','issue':None,'packet':packet}
    except (ValueError,IndexError,TypeError,KeyError,AttributeError,UnicodeError,OverflowError):return {**base,'admission':'gap','issue':'malformed_typed_input'}
