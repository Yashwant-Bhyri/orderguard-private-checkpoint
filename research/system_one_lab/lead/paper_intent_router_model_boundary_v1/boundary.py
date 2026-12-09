"""Optional untrusted intent classification; only the deterministic host can read scoped paper evidence."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,re,sys
from dataclasses import dataclass
from pathlib import Path
from typing import Protocol

D=Path(__file__).resolve().parent
OLD=D.parent/'paper_intent_router_missing_evidence_v1'/'router.py'
if hashlib.sha256(OLD.read_bytes()).hexdigest()!='baed8809f09d8512fbe02c2de4cdbf36cacd02da77cc6427387c68509d8e2a1b':
    raise RuntimeError('Unregistered deterministic routing boundary')
sp=importlib.util.spec_from_file_location('og_intent_boundary_gap_reader',OLD)
G=importlib.util.module_from_spec(sp);sys.modules[sp.name]=G;sp.loader.exec_module(G)
R=G.R
FACETS=('local','ack','venue','budget','cash','proposal')
ENUM=tuple(f'{mode}:{f}' for mode in ('fact','gaps') for f in FACETS)
# The normalized text is a compact projection of public vocabulary, not regex redaction of an arbitrary
# confidential message. Never emit unrecognized tokens, arbitrary text, original order, role/denials, raw
# numbers or quotes. Canonical fixed ordering removes the original sequence and repeated-text channel.
VOCAB=tuple('what did does can could would who how why whether locally local paper original receipt recorded receiver fill filled held confirmed reply acknowledged acknowledgment question missing prove proof know limits leaves mistaken impression literally right source proposed replace earlier later cash withdraw spend cap charge budget venue exchange broker'.split())
PHRASES={'wrong impression':'impression','leave out':'missing','left out':'missing','not establish':'limits','hear back':'reply','buying power':'cash','what is missing':'missing','actually done':'confirmed'}
def scrub(q):
    t=R.norm(q)
    t=re.sub(r'"[^"]*"|“[^”]*”|https?://\S+|\S*@\S*|(?:\b(?:password|secret|passcode|token)\b[^.!?]*[.!?]?)',' ',t)
    words=set(re.findall(r'(?<![\w-])[a-z]+(?![\w-])',t))
    words.update(v for k,v in PHRASES.items() if k in t)
    return ' '.join(x for x in VOCAB if x in words)
class Adapter(Protocol):
    def classify(self,payload:dict)->dict:...
@dataclass(frozen=True)
class Host:
    # Issued by trusted caller fixture, never supplied by model/utterance.
    profile:str='desk';audience:str='same_private_requester';session:str='paper-help-demo'
    principal_id:str='demo-principal';grant_revision:str='demo-enrollment-v1'
@dataclass(frozen=True)
class SessionState(G.State):
    bound_host:Host|None=None
@dataclass(frozen=True)
class Scope:
    ticket:str;cut:str;forced_facet:str|None

def unresolved(msg='The suggested interpretation is not usable. Which one paper fact or evidence gap do you mean?'):
    return R.outcome('clarify',msg)
class Lookup(Exception):
    def __init__(self,t,c,f):self.where=Scope(t,c,f)
def stop_at_read(t,c,f):raise Lookup(t,c,f)
CLARIFY_ONE={
 'maple':'Do you mean the reply the caller received, the later local receiver record, or the venue outcome?',
 'birch':'Do you mean the charge against the paper limit or actual spendable cash?',
 'ash':'Do you mean what the paper ledger recorded or what the source proposed?',
 'quill':'Do you mean the local paper receipt or an external venue outcome?'}
def original_gate(host,prior,q):
    # All v1 audience, transfer, scope, proof, timing and action filters run on the real utterance before
    # any classification. Only an actual authorized would-read or exact one-ticket/topic clarification
    # can reach the adapter. Other failures are preserved, not reinterpreted.
    try:st,r=R.step(host.profile,prior,q,stop_at_read,audience=host.audience)
    except Lookup as l:
        s=l.where;return s,R.State(s.ticket,s.cut,s.forced_facet),None
    if r['status']=='clarify' and st.ticket is not None and r['answer']==CLARIFY_ONE.get(st.ticket):
        return Scope(st.ticket,st.cut,None),st,r
    return None,st,r
def valid_vote(v):
    if type(v) is not dict or set(v)!={'candidate','abstain'} or type(v['abstain']) is not bool:return False
    return (v['candidate'] is None if v['abstain'] else type(v['candidate']) is str and v['candidate'] in ENUM)

CANON={'local':'local record','ack':'original caller reply','venue':'venue','budget':'budget','cash':'cash','proposal':'proposal'}
def plausible_facet(clean):
    x=set(clean.split());plausible=set()
    if x&{'local','locally','receiver'} or ('paper' in x and x&{'receipt','recorded','filled'}):plausible.add('local')
    if x&{'reply','acknowledgment','acknowledged'}:plausible.add('ack')
    if x&{'cash','withdraw','spend'}:plausible.add('cash')
    if x&{'budget','cap','charge'}:plausible.add('budget')
    if x&{'venue','exchange','broker'}:plausible.add('venue')
    if x&{'proposed','replace'}:plausible.add('proposal')
    return next(iter(plausible)) if len(plausible)==1 else None

def step(host_now,prior,q,adapter:Adapter|None=None,*,fact_fetch=R.E.fetch,gap_load=G.load_scoped):
    h=host_now()
    if isinstance(prior,SessionState) and prior.bound_host!=h:prior=G.State()
    st,r=_step(h,host_now,prior,q,adapter,fact_fetch,gap_load)
    # Inherited conversational slot is not shared across different participants or conversations.
    if st.ticket is not None:st=SessionState(st.ticket,st.cut,st.last_intent,getattr(st,'gap_mode',False),h)
    return st,r

def _step(h,host_now,prior,q,adapter,fact_fetch,gap_load):
    if adapter is None:
        # Default exactly matches the last frozen deterministic baseline. There is no side-channel
        # model call or model initialization in default mode.
        return G.step(h.profile,prior,q,audience=h.audience)
    sel,st,early=original_gate(h,prior,q)
    if sel is None:return st,early
    clean=scrub(q)
    if not clean:return st,early or unresolved()
    # "Did it go through?" is genuinely ambiguous; a model may not guess which endpoint.
    anchored_facet=sel.forced_facet or plausible_facet(clean)
    if anchored_facet is None:
        return st,early or unresolved()
    # Immutable input boundary: detached copies of two permitted fields only, no handles.
    try:vote=adapter.classify({'scrubbed_text':clean,'intent_enum':list(ENUM)})
    except Exception:return st,unresolved('No usable intent suggestion was returned. What did you mean?')
    if not valid_vote(vote):return st,unresolved()
    if vote['abstain']:return st,early or unresolved()
    mode,facet=vote['candidate'].split(':')
    now=host_now()
    if now!=h:return R.State(),dict(R.DENIED)
    checked,_,_=original_gate(now,prior,q)
    if checked!=sel:return R.State(),dict(R.DENIED)
    if facet!=anchored_facet or facet not in R.E.SUPPORTED[sel.ticket]:
        return st,unresolved()
    # An explicit "missing evidence" question cannot be downgraded to a positive-only fact by the
    # adapter. The same rule applies to a temporal carry-over of an already established gaps question.
    if G.asks_gaps(q) and mode!='gaps':return st,unresolved()
    if getattr(prior,'gap_mode',False) and R.norm(q) in ('and earlier?','and later?','and now?','earlier?','later?','now?') and mode!='gaps':
        return st,unresolved()
    # Re-ask the canonical deterministic host gate with a host-selected case and cut. The model has
    # no field for either. Assert the would-read route equals the original authorized scope exactly.
    canonical=f'{sel.ticket} {CANON[facet]} {sel.cut}?'
    try:R.step(now.profile,R.State(),canonical,stop_at_read,audience=now.audience)
    except Lookup as l:
        if l.where!=Scope(sel.ticket,sel.cut,facet):return R.State(),dict(R.DENIED)
    else:return st,unresolved()
    # To reduce the check-to-use gap, check immediately at consumption too. A product integration
    # must have its storage ACL enforce the same identity and scope in the actual read transaction.
    if host_now()!=now:return R.State(),dict(R.DENIED)
    try:
        if mode=='gaps':out=G.missing(sel.ticket,sel.cut,facet,gap_load)
        else:
            facts,answer=fact_fetch(sel.ticket,sel.cut,facet)
            out=R.outcome('paper_read',answer,{'topic':facet,'cut':sel.cut,'facts':facts})
    except (OSError,KeyError,TypeError,IndexError,ValueError):
        return st,R.outcome('unavailable','The exact enrolled paper source could not be verified.')
    return G.State(sel.ticket,sel.cut,facet,mode=='gaps'),out

class FixedFake:
    """Only a public dev fixture; does not predict, infer or contact a service."""
    def __init__(self,choice):self.choice=choice
    def classify(self,payload):
        if self.choice=='scope-substitution':
            return {'candidate':'fact:local','abstain':False,'ticket':'some-other-case'}
        if self.choice=='abstain':return {'candidate':None,'abstain':True}
        return {'candidate':self.choice,'abstain':False}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--profile',choices=tuple(R.GRANTS),default='desk')
    p.add_argument('--audience',choices=('same_private_requester','other_or_unverified'),default='same_private_requester')
    p.add_argument('--fake-candidate',choices=('scope-substitution','abstain')+ENUM,help='Explicitly scripted dev suggestion; never a live model.')
    p.add_argument('questions',nargs='+')
    a=p.parse_args();h=Host(a.profile,a.audience);s=G.State();outs=[]
    adapter=None if a.fake_candidate is None else FixedFake(a.fake_candidate)
    for q in a.questions:
        s,r=step(lambda:h,s,q,adapter);outs.append(r)
    print(json.dumps({'classification_route':'no model (deterministic baseline)' if adapter is None else 'explicit fixed fake, no model inference','turns':outs},ensure_ascii=False,indent=2))
if __name__=='__main__':main()
