"""Local advisory algebra on the trusted semantic adapter's typed input; no IO or execution."""
from __future__ import annotations
from dataclasses import dataclass
import hashlib

class Gap(ValueError): pass

@dataclass(frozen=True)
class Doc:
    id: str; scope: str; role: str; known: int; effective: int; text: str

@dataclass(frozen=True)
class Ref:
    id: str; sha: str; lo: int; hi: int; quote: str

def sha(b): return hashlib.sha256(b).hexdigest()

def cite(d, quote, start=0):
    b=d.text.encode(); q=quote.encode(); off=b.index(q,start)
    return Ref(d.id,sha(b),off,off+len(q),quote)

@dataclass(frozen=True)
class Quantity:
    amount: int; unit: str; ref: Ref; sense: str # typed parser, nonnegative magnitude

@dataclass(frozen=True)
class Posting:
    event: str; q: Quantity   # stable booking identity, NOT arbitrary document IDs

@dataclass(frozen=True)
class Restriction:
    limit: Quantity; policy: Ref; active_rule: Ref; actor_admin: str

@dataclass(frozen=True)
class Request:
    actor: str; target: str; ref: Ref; q: Quantity|None

@dataclass(frozen=True)
class Dossier:
    scope: str; asof: int; valid_at: int; unit: str; docs: tuple
    opening: Quantity; postings: tuple; expected_booking_ids: frozenset|None
    rule: Restriction; request: Request; qualifiers: tuple=()

def check(d):
    result={'dispatch':False,'authority_granted':False,'recommendation':'no_action_decision',
            'numerical_gate':'unknown','amendment_gate':'unknown','status':'gap','gaps':[],'trace':[],'source_links':[]}
    try:
        if not d.scope or not d.unit or type(d.asof)!=int or type(d.valid_at)!=int:raise Gap('unknown_scope_dimension_or_cutoff')
        docs={r.id:r for r in d.docs}
        if len(docs)!=len(d.docs):raise Gap('duplicate_source_identifier')
        used_refs={}
        def verify(r,role):
            doc=docs.get(r.id)
            if not doc or doc.role!=role or doc.scope!=d.scope:raise Gap('wrong_source_role_or_scope')
            if doc.known>d.asof or doc.effective>d.valid_at:raise Gap('inapplicable_time')
            bb=doc.text.encode()
            if (sha(bb)!=r.sha or type(r.lo)!=int or type(r.hi)!=int or r.lo<0 or r.hi>len(bb)
                or r.hi<=r.lo or bb[r.lo:r.hi]!=r.quote.encode()):raise Gap('invalid_citation')
            used_refs[(r.id,r.lo,r.hi)]={'source':r.id,'sha256':r.sha,'byte_span':[r.lo,r.hi],'quote':r.quote,'role':role}
            return doc
        def num(q,senses,role):
            if q.unit!=d.unit or q.sense not in senses or type(q.amount)!=int or not 0<=q.amount<2**63:raise Gap('invalid_unit_sign_or_integer')
            dnum=verify(q.ref,role); bb=dnum.text.encode();lo,hi=q.ref.lo,q.ref.hi
            if (str(q.amount)!=q.ref.quote or (lo and bb[lo-1:lo] in b'0123456789.-') or (hi<len(bb) and bb[hi:hi+1] in b'0123456789') or (bb[hi:hi+1]==b'.' and hi+1<len(bb) and bb[hi+1:hi+2] in b'0123456789')):raise Gap('numeric_value_not_bound_to_span')
            return q.amount
        def checked(n):
            if not 0<=n<2**63:raise Gap('out_of_domain_balance')
            return n
        rule=d.rule
        if not rule.actor_admin:raise Gap('missing_rule_administrator')
        verify(rule.policy,'policy'); verify(rule.active_rule,'policy')
        limit=num(rule.limit,{'minimum'},'policy')
        if rule.limit.ref.id!=rule.active_rule.id or not (rule.active_rule.lo<=rule.limit.ref.lo<rule.limit.ref.hi<=rule.active_rule.hi):raise Gap('minimum_not_in_active_clause')
        if d.request.target not in {'apply_existing','amend_rule'}:raise Gap('ambiguous_requested_operation')
        verify(d.request.ref,'request')
        if d.request.target=='amend_rule':
            if d.request.q is not None:raise Gap('mixed_rule_and_transaction_not_supported')
            if not d.request.actor:raise Gap('unknown_request_actor')
            result.update(status='checked_constraint_only',amendment_gate='admin_identity_matches_only' if d.request.actor==rule.actor_admin else 'requires_rule_administrator',numerical_gate='not_applicable')
            result['trace']=[{'kind':'rule_administration','administrator':rule.actor_admin,'source':rule.policy.id},{'kind':'typed_request','target':d.request.target,'source':d.request.ref.id}]
            result['source_links']=list(used_refs.values())
            return result
        if d.request.q is None:raise Gap('missing_submitted_quantity')
        # Acting under a rule is not amending it. This statement proves no affirmative delegation.
        result['amendment_gate']='rule_amendment_not_requested'
        for r,role in d.qualifiers:verify(r,role)
        opening=num(d.opening,{'opening'},'ledger')
        if d.expected_booking_ids is None:raise Gap('unproven_event_coverage')
        seen={}
        for p in d.postings:
            if not p.event:raise Gap('missing_posting_identity')
            n=num(p.q,{'credit','debit'},'ledger')
            stamp=verify(p.q.ref,'ledger').effective
            if stamp<=docs[d.opening.ref.id].effective:raise Gap('posting_not_proven_after_opening_balance')
            old=seen.get(p.event)
            signature=(p.q.sense,n,stamp,p.q.unit)
            if old and (old[0]!=signature or old[1]!=p.q.ref):raise Gap('conflicting_or_unresolved_posting_revision')
            seen[p.event]=(signature,p.q.ref)
        if set(seen)!=d.expected_booking_ids:raise Gap('signed_posting_inventory_not_reconciled')
        current=opening;trace=[{'kind':'opening','value':opening,'source':d.opening.ref.id}]
        # Addition is commutative. No arbitrary within-timestamp order or inferred intermediate solvency.
        for event,((sense,n,stamp,_),r) in sorted(seen.items(),key=lambda t:(t[1][0][2],t[0])):
            delta=n if sense=='credit' else -n;current+=delta
            trace.append({'kind':'booked_delta','event':event,'value':delta,'source':r.id})
        current=checked(current)
        n=num(d.request.q,{'credit','debit'},'request')
        if d.request.q.ref.id!=d.request.ref.id or not (d.request.ref.lo<=d.request.q.ref.lo<d.request.q.ref.hi<=d.request.ref.hi):raise Gap('quantity_not_in_request')
        change=n if d.request.q.sense=='credit' else -n
        after=checked(current+change)
        trace+= [{'kind':'proposed_delta','value':change,'source':d.request.ref.id},{'kind':'current_rule','minimum':limit,'source':rule.active_rule.id},{'kind':'administration','source':rule.policy.id}]
        for r,role in d.qualifiers:trace.append({'kind':'material_qualification','role':role,'source':r.id})
        result.update(status='checked_constraint_only',numerical_gate='satisfies' if after>=limit else 'breaches',
                    numbers={'unit':d.unit,'opening':opening,'before':current,'signed_change':change,'after':after,'minimum':limit,'margin':after-limit},
                    trace=trace,source_links=list(used_refs.values()))
    except (Gap,TypeError,AttributeError,OverflowError) as e:
        # No unsupported data is a positive source of authority.
        result.update(status='gap',numerical_gate='unknown',gaps=[str(e)]);result.pop('numbers',None);result['trace']=[]
    return result
