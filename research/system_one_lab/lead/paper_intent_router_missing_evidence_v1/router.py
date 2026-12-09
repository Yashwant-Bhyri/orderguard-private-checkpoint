"""Opt-in missing-evidence question route over the frozen offline four-ticket baseline."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,re,sys
from dataclasses import dataclass
from pathlib import Path

D=Path(__file__).resolve().parent
V1=D.parent/'paper_intent_router_baseline_v1'
def sh(data):return hashlib.sha256(data).hexdigest()
if sh((V1/'router.py').read_bytes())!='3ff9551acac58d1f54284169879b03259ecf5586ba9bbf1d1bab2c8f57d01d8b' or sh((V1/'evidence.py').read_bytes())!='bfa8d1b37fd196c5e567d5ca590fe25f2d5a71e2ee6987449b84e8223815464b':
    raise RuntimeError('Unregistered baseline')
_spec=importlib.util.spec_from_file_location("og_missing_proof_v1_baseline",V1/'router.py')
R=importlib.util.module_from_spec(_spec);sys.modules[_spec.name]=R;_spec.loader.exec_module(R)
@dataclass(frozen=True)
class State(R.State):
    gap_mode:bool=False
GAP_RE=re.compile(r"\b(?:leave(?:s)? out|left out|not establish(?:ed)?|doesn.t establish|does not (?:prove|show|establish|tell|confirm)|cannot (?:prove|tell|verify|confirm)|can.t (?:tell|verify|confirm)|(?:what|which facts?) (?:is |remains? |are |were |still )+(?:unverified|unproven)|(?:which|what) unknowns|leave(?:s)? unresolved|what can.t (?:i|we) infer|what.s missing|what is missing|what remains unknown|(?:which|what) (?:other |additional |extra )?(?:evidence|proof|record) (?:is |would be )?(?:missing|needed)|still need (?:to know|to see|proof|evidence)|(?:proof|evidence) (?:are we|am i) (?:still )?missing|evidence gaps?)\b")
def asks_gaps(q):
    try:n=R.norm(q)
    except ValueError:return False
    # A quoted label or the user's disavowal is not a request to diagnose missing evidence.
    n=re.sub(r'“[^”]*”|"[^"]*"', " ", n)
    hit=GAP_RE.search(n)
    return bool(hit and not re.search(r"(?:not asking|not interested in|don.t (?:ask|tell me))[^.!?]{0,32}$",n[:hit.start()]))

class MatchedRead(Exception):
    def __init__(self,ticket,cut,topic):
        self.ticket=ticket;self.cut=cut;self.topic=topic
def trap(*args):raise MatchedRead(*args)

# Public semantic vocabulary only. No data or values here. A new primitive cannot be
# published without defining its source-side representation and meaning below.
DETAIL={
 'original_reply':("Whether the original caller received an order acknowledgment","The original caller’s correlated acknowledgment or a retained exact reply."),
 'venue':("What happened at a venue","A venue-issued disposition or execution report for the same original."),
 'working':("How many units were still working","A scoped working-quantity statement from the responsible order source at the same cut."),
 'delivery':("Whether a report was delivered to its recipient","A delivery receipt bound to the intended recipient and exact report bytes; that still would not prove it was read."),
 'local':("What the local receiver recorded","A read of the same receiver, request and cut."),
 'cash':("How much cash was spendable","An independently scoped spendable-balance record for the relevant time."),
 'headroom':("How much of the shared limit remained","The applicable limit and a complete, scoped record of charges against it at that cut."),
 'settlement':("Whether the paper execution settled externally","Settlement evidence for the same occurrence from the responsible source."),
 'replacement':("Whether a later execution replaced this original","A separately authorized and accepted successor explicitly linked to the same occurrence and predecessor."),
 'booked':("Whether the proposal changed the booked total","An accepted native revision bound to the same occurrence, plus complete contributions for any new cumulative total."),
}
def load_scoped(t,cut):
    f,p=R.E.WIRE[(t,cut)];b=(R.E.BASE/f).read_bytes()
    if sh(b)!=p:raise ValueError('changed evidence')
    return json.loads(b)
def missing(t,cut,topic,load):
    doc=load(t,cut)
    if t=='maple':
        # Unconfirmed on original SDK return is a positive observation. External ACK history
        # is still unknown; never say "no acknowledgment exists" or "request was rejected."
        assert_scope=(doc['sdk_handback']['result']=='OutcomeUnconfirmed' and doc['sdk_handback']['original_order_receipt_in_this_return'] is False)
        if not assert_scope:raise ValueError()
        ends={'ack':['original_reply'],'local':['original_reply','venue','working'],'venue':['venue'],'cash':['cash']}
        if topic=='local' and doc['local_receiver'] is None:ends['local']=['local']+ends['local']
        # The retained original caller response IS known to lack an ACK. The need concerns an affirmative issuer/caller acknowledgment; not a claim that it exists.
        keys={'original_reply':'original_ack','venue':'venue_outcome','working':'remaining_working_units','local':'local_receiver'}
        if any(doc[keys[k]] is not None for k in ends[topic] if k in keys):raise ValueError()
        present='The original caller’s retained response contained no order acknowledgment.' if topic=='ack' else None
    elif t=='quill':
        ends={'local':['replacement','settlement','delivery'],'venue':['venue']}
        keys={'replacement':'replacement','settlement':'settlement','delivery':'owner_delivery','venue':'venue_execution'}
        if any(doc[keys[k]] is not None for k in ends[topic]) or doc['paper_original'] is None:raise ValueError()
        present=None
    elif t=='birch':
        ends={'budget':['headroom'],'cash':['cash'],'venue':['venue']}
        # Headroom is not part of this one-request scoped projection (rather than an explicit number/null).
        if 'remaining_headroom' in doc or doc['available_cash'] is not None or doc['venue_outcome'] is not None:raise ValueError()
        present=None
    elif t=='ash':
        ends={'local':['booked','venue'],'proposal':['booked'],'venue':['venue'],'cash':['cash']}
        if doc['updated_order_total'] is not None or doc['venue_state'] is not None or doc['buying_power'] is not None:raise ValueError()
        if topic=='proposal' and cut=='earlier':
            if doc['status']!='no_proposal_in_selected_shadow_cut' or doc['replacement_at_cut'] is not None:raise ValueError()
            present='The earlier named inbox contained no proposal. That is observed absence in that cut, not missing evidence about whether that cut contained one.'
        elif topic=='proposal':
            if doc['status']!='verified_source_proposal_only' or not doc['replacement_at_cut']:raise ValueError()
            present='The selected inbox does contain a source proposal; the question left open is whether anything was booked.'
        else:present=None
    else:raise ValueError()
    def name(k):
        # Wording matched to known absence on the actual original caller's return.
        if k=='original_reply':return ('An affirmative acknowledgment for this original request', 'A correlated acknowledgment for the original request; the retained SDK return is not one.')
        return DETAIL[k]
    result=[{'topic':k,'not_established':name(k)[0],'would_require':name(k)[1]} for k in ends[topic]]
    answer=('' if present is None else present+' ')+'This paper record leaves '+('one question' if len(result)==1 else 'these questions')+' open:'
    answer+=''.join('\n• '+z['not_established']+'. '+z['would_require'] for z in result)
    return R.outcome('scoped_evidence_gaps',answer,{'topic':'missing_evidence','selected_facet':topic,'cut':cut,'supported_boundary':present,'gaps':result})

def step(profile,state,question,*,audience='same_private_requester',load=load_scoped):
    try:n=R.norm(question)
    except ValueError:n=''
    # A purely temporal follow-up inherits the last actual missing-evidence topic. A new
    # substantive question does not. V1 still independently checks its original cut gates.
    temporal=bool(getattr(state,'gap_mode',False) and re.fullmatch(r"(?:and |what about |how about )?(?:earlier|later|now|the latest(?: cut)?|at first)[?!. ]*",n))
    if not asks_gaps(question) and not temporal:
        return R.step(profile,state,question,audience=audience)
    # The original v1 policy, named-ticket resolution, time handling, action/transfer refusals
    # and supported-source route must first reach precisely its own evidence-fetch boundary.
    # Intercept BEFORE any doc is read. Throw no data and admit no route on an ordinary refusal.
    try:
        st,reply=R.step(profile,state,question,trap,audience=audience)
    except MatchedRead as route:
        try:r=missing(route.ticket,route.cut,route.topic,load)
        except (OSError,KeyError,TypeError,IndexError,ValueError):r=R.outcome('unavailable','The scoped source could not be verified; I cannot say which evidence it contains.')
        return State(route.ticket,route.cut,route.topic,r["status"]=="scoped_evidence_gaps"),r
    # For an unnamed facet, or when more than one would be plausible, ask rather than fetching a broader source.
    return st,reply

def transcript(profile,questions,audience='same_private_requester'):
    out=[];state=State()
    for q in questions:
        state,r=step(profile,state,q,audience=audience);out.append(r)
    return out
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--profile',choices=tuple(R.GRANTS),default='desk')
    p.add_argument('--audience',choices=('same_private_requester','other_or_unverified'),default='same_private_requester')
    p.add_argument('questions',nargs='+')
    v=p.parse_args(); print(json.dumps(transcript(v.profile,v.questions,v.audience),indent=2,ensure_ascii=False))
