"""Explicit/enrolled time-bound paper reads; never infer "latest" from a missing cut."""
from __future__ import annotations
import argparse,hashlib,importlib.util,json,re,sys
from dataclasses import dataclass
from pathlib import Path
D=Path(__file__).resolve().parent
P=D.parent/'paper_intent_router_missing_evidence_v1/router.py'
if hashlib.sha256(P.read_bytes()).hexdigest()!='baed8809f09d8512fbe02c2de4cdbf36cacd02da77cc6427387c68509d8e2a1b':raise RuntimeError('unknown deterministic predecessor')
sp=importlib.util.spec_from_file_location('og_temporal_baseline',P);G=importlib.util.module_from_spec(sp);sys.modules[sp.name]=G;sp.loader.exec_module(G);R=G.R

@dataclass(frozen=True)
class State:
    ticket:str|None=None
    topic:str|None=None
    cut:str|None=None
    mode:str='fact'
    reader:tuple|None=None

# Relations name registered *knowledge* snapshots. No unrestricted date parser, business-event
# chronology or inference that earlier means globally first. A relative request needs a named anchor.
EARLY=r"\b(?:earliest|oldest|earlier|initial|originally|first (?:recorded |available |named |enrolled |captured )?(?:inbox|snapshot|cut|view|reading)|at first|back then|before(?:[ -](?:cut|snapshot|view))?)\b"
LATE=r"\b(?:latest|newest|current(?:ly)?|last (?:recorded |available |named |enrolled |captured )?(?:inbox|snapshot|cut|view|reading)|later|now|most recent|after(?:[ -](?:cut|snapshot|view))?)\b"
CLOCK=r"\b(?:yesterday|tomorrow|(?:last|next) (?:week|month|year|monday|tuesday|wednesday|thursday|friday|saturday|sunday)|20\d\d(?:[-/]\d{1,2})?|\d{1,2}:\d{2}|as of (?:the )?(?:meeting|call|email)|whenever|second[- ](?:most recent|oldest)|previous trading day|at settlement|when (?:it|the order) executed|effective date)\b"
EVENT=r"\b(?:before|after) (?!cut\b|snapshot\b|view\b|and\b|versus\b|vs\b|or\b|now\b|then\b)(?:the |my |her |his |our |an? )?(?:proposal|notice|message|approval|trade|fill|order|email|delivery|market|execution|amendment|receipt|deadline|release|rejection|owner|publication|decision|signing|close|payment|correction)\b"
PAIR=r"\b(?:compare|comparison|contrast|versus|vs\.?|difference|differ(?:ent)?|changed? between|from .{0,60} to|both (?:named |recorded )?(?:cuts|snapshots|inboxes|views)|side.by.side)\b"
DIM=r"\b(?:inbox(?:es)?|snapshots?|cuts?|views?|readings?|as of|as-of|as known|timeline|when|time|historical|history)\b"
def has(p,q):return bool(re.search(p,q))
def assess(q):
    if has(CLOCK,q) or has(EVENT,q) or has(r'\b(?:as of|as-of|before|after) (?:the )?\d|\b\d+ (?:days?|hours?|weeks?) ago\b',q):return 'unresolved'
    # A before/after relation is not itself an event-to-inbox mapping. Named before/after
    # cuts are supported; open-ended event-relative or calendar expressions never inherit latest.
    if has(r'\b(?:before|after)\b',q):
        cleaned=re.sub(r'\b(?:before|after)[ -](?:cut|snapshot|view|inbox)\b','',q)
        if has(r'\b(?:before|after)\b',cleaned):return 'unresolved'
    if has(r'\b(?:monday|tuesday|wednesday|thursday|friday|saturday|sunday|january|february|march|april|june|july|august|september|october|november|december|noon|midnight|ago|next|yesterday|tomorrow|during|until|prior to|since|last quarter|last night|last year|first thing|second|penultimate|ytd)\b|\bcut\s*[#:]?\s*\d|\bas[- ]of (?!the (?:earliest|latest|oldest|newest)|(?:earliest|latest|oldest|newest))',q):
        return 'unresolved'
    e,l=has(EARLY,q),has(LATE,q)
    # "A or B" is a non-resolved choice; don't collapse it to one reading.
    if e and l:return 'compare' if has(PAIR,q) and not has(r'\bearl\w*.{0,40}\bor\b.{0,30}\blat\w*|\blat\w*.{0,40}\bor\b.{0,30}\bearl\w*',q) else 'unresolved'
    if has(PAIR,q) and has(DIM,q):return 'compare' if has(r'\b(?:both|two) (?:named |recorded |available |enrolled |captured )?(?:cuts|inboxes|snapshots|views)\b',q) else 'unresolved'
    same=has(r'\b(?:same|identical) (?:named |recorded |enrolled )?(?:cut|snapshot|view|inbox|time)\b',q)
    if same and (e or l):return 'unresolved'
    if same:return 'same'
    if e:return 'earlier'
    if l:return 'latest'
    # Do not map an unrecognized "as of ..." or "at that time" to an inherited/latest value.
    if has(r"\bas[- ]of\b|\b(?:that|some|a different) (?:time|point|date|cut)\b|\bprevious\b|\bwhen\b",q):return 'unresolved'
    return None

def resolve_record_ticket(profile,q,state):
    refs=[t for t,p in R.REFS.items() if has(p,q)]
    if refs:return refs[0] if len(refs)==1 and refs[0] in R.GRANTS.get(profile,()) else None
    return state.ticket if state.ticket in R.GRANTS.get(profile,()) else None

class GateRead(Exception):
    def __init__(self,t,c,f):self.args3=(t,c,f)
def deny_read(t,c,f):raise GateRead(t,c,f)
def probe(profile,state,q,audience):
    try:st,r=R.step(profile,state,q,deny_read,audience=audience);return None,st,r
    except GateRead as z:
        t,c,f=z.args3;return f,R.State(t,c,f),None
def out(status,text):return R.outcome(status,text)
def perspective(data,t):
    if t=='ash':
        o=data['original_at_cut'];return ('shadow inbox',o['source_generation'],o['occurrence_id'],o['original_receipt_sha256'])
    if t=='maple':
        o=data['caller_intent'];return ('paper receiver availability',o['anchor_sha256'],o['receiver_epoch'],o['intent_instance'])
    return None
def cutoff(t,c,data):
    _,pin=R.E.WIRE[(t,c)]
    r={'enrolled_cut':('earliest' if c=='earlier' else 'latest'),'scoped_source_sha256':pin}
    if t=='ash':
        h=data['review_cut'];r.update(clock='known to the finite shadow inbox',through_inbox_seq=h['throughSeq'],as_known_at_ms=h['asKnownAtMs'],review_head=h['head'])
        if (c=='earlier')!=(h['throughSeq']==0):raise ValueError()
    elif t=='maple':r['clock']='availability of this receiver readout, not venue time'
    else:r['clock']='one enrolled local paper capture; not live time'
    return r
def facts(t,c,topic,mode,data):
    if mode=='gaps':return G.missing(t,c,topic,lambda _t,_c:data)
    # Consume the already pinned buffer, not a later reread of the underlying file.
    if t=='ash' and topic=='proposal':
        p=data['replacement_at_cut']
        if p is None and data['status']=='no_proposal_in_selected_shadow_cut':
            return R.outcome('paper_read','No proposal was present in this named inbox cut.',{'facts':{'proposal_in_named_cut':False}})
        if p is None or p['kind']!='proposed_absolute_replacement_not_booked':raise ValueError()
        return R.outcome('paper_read',f"The source had proposed {p['proposed_units']} units, not a booked change.",{'facts':{'proposed_replacement_units':p['proposed_units'],'booked_change':None}})
    # Render only the already bound buffer. The same admitted bytes supply both the displayed
    # cut and its answer; there is no later fetch that could replace one side of a comparison.
    if topic=='venue':
        if data.get('venue_outcome',data.get('venue_state',data.get('venue_execution'))) is not None:raise ValueError()
        f={'venue_outcome':None};text='This local paper read does not establish a venue outcome.'
    elif topic=='cash':
        if data.get('available_cash',data.get('buying_power')) is not None:raise ValueError()
        f={'spendable_cash':None};text='This paper read does not establish spendable cash.'
    elif t=='maple' and topic=='ack':
        if data['sdk_handback']['result']!='OutcomeUnconfirmed' or data['sdk_handback']['original_order_receipt_in_this_return'] is not False:raise ValueError()
        f={'original_call_result':'unconfirmed','original_ack_observed':False};text='The original caller did not receive an order acknowledgment in this return.'
    elif t=='maple' and topic=='local':
        status=None if data['local_receiver'] is None else data['local_receiver']['status_at_cut']
        if status not in (None,'held'):raise ValueError()
        f={'local_state':status};text='The local receiver read was unavailable.' if status is None else 'The same paper receiver showed HELD, not filled.'
    elif t=='quill' and topic=='local':
        o=data['paper_original'];f={'local_effect':'original paper execution','units':o['units_of_this_occurrence'],'symbol':o['symbol']}
        text=f"The receipt records an original paper execution of {f['units']} {f['symbol']}."
    elif t=='birch' and topic=='budget':
        m=data['local_amount_charged_at_cut']
        if m['currency']!='USD' or type(m['minor_units']) is not int:raise ValueError()
        f={'daily_paper_capacity_charge_minor_usd':m['minor_units']};text=f"The daily paper capacity charge was USD {m['minor_units']/100:.2f}, not available cash."
    elif t=='ash' and topic=='local':
        n=data['original_at_cut']['original_units'];f={'native_original_units':n};text=f'The closed paper receiver original was {n} units, independent of a shadow proposal.'
    else:raise ValueError()
    return R.outcome('paper_read',text,{'facts':f})

def step(profile,state,question,*,audience='same_private_requester',principal='paper-demo',session='temporal-desk',load=G.load_scoped):
    who=(profile,audience,principal,session)
    if state.reader!=who:state=State(reader=who)
    try:q=R.norm(question)
    except ValueError:return State(),out('clarify','Please specify a record, topic and time.')
    # Frozen authority and disclaimer checks run before any source read, even if time is vague.
    prior=R.State(state.ticket,state.cut or 'latest',state.topic)
    f,st,bar=probe(profile,prior,q,audience)
    if bar and bar['status'] in ('withheld','no_authority'):return State(),bar
    if bar and bar['status']=='unavailable' and 'clock-time' not in bar['answer']:return State(reader=who),bar
    t=resolve_record_ticket(profile,q,state)
    if not t:return State(reader=who),bar or out('clarify','Which single paper record is this about?')
    same=state.ticket==t
    h=assess(q)
    # Disallow multiple subjects/semantic facets and any gate other than the pre-existing
    # temporal, single-topic, or single-record clarification. No sibling disclosure on refusal.
    cues={k for k,p in R.CUES.items() if has(p,q)}
    if len(cues)>1:return State(t,reader=who),out('clarify','Which single question should I compare at the requested time?')
    if f is None and len(cues)==1:f=next(iter(cues))
    # A specifically named shadow inbox's contents means source reports, not booked native units.
    if f is None and t=='ash' and has(r'\binbox\b',q):f='proposal'
    if f is None and same and h is not None:f=state.topic
    mode='gaps' if G.asks_gaps(question) else (state.mode if same and state.topic==f and not cues and h else 'fact')
    if f is None or f not in R.E.SUPPORTED[t]:
        return State(t,reader=who),out('clarify','Which scoped paper fact do you want at that time?')
    known_cuts=('earlier','latest') if (t,'earlier') in R.E.WIRE else ('latest',)
    # No silent inheritance for arbitrary new language: a conversation's last answer
    # is not a time binding. Reuse only on an explicit same-cut request.
    selected=(state.cut if same else None) if h=='same' else h
    if selected is None or selected=='unresolved':
        prompt='Choose the earliest enrolled snapshot, the latest captured snapshot, or explicitly request both.' if len(known_cuts)==2 else 'Only one captured snapshot is enrolled. Do you want that latest captured view?'
        return State(t,f,None,mode,who),out('clarify',prompt)
    cuts=known_cuts if selected=='compare' and len(known_cuts)==2 else (selected,)
    if not all(c in known_cuts for c in cuts):return State(t,f,None,mode,who),out('unavailable','The requested cut or comparison is not enrolled for this record.')
    terms={'local':'local record','ack':'original caller reply','venue':'venue','budget':'budget','cash':'cash','proposal':'proposal'}
    # Reauthorize every member of the exact requested set before opening ANY source.
    for c in cuts:
        facet,approved,_=probe(profile,R.State(),f'{t} {terms[f]} {c}?',audience)
        if facet!=f or approved.ticket!=t or approved.cut!=c:return State(reader=who),out('withheld','The exact reads are not authorized.')
    try:
        data=[load(t,c) for c in cuts]
        if len(data)==2:
            if perspective(data[0],t) is None or perspective(data[0],t)!=perspective(data[1],t):raise ValueError()
            if t=='ash' and not data[0]['review_cut']['asKnownAtMs']<data[1]['review_cut']['asKnownAtMs']:raise ValueError()
        views=[]
        for c,doc in zip(cuts,data):
            read=facts(t,c,f,mode,doc);views.append({'source_time':cutoff(t,c,doc),'answer':read['answer'],'context':read['model_visible_context']})
    except (OSError,KeyError,TypeError,ValueError,IndexError):
        return State(t,f,None,mode,who),out('unavailable','The complete requested cut or pair could not be verified; no partial evidence was returned.')
    body='\n'.join(x['source_time']['enrolled_cut'].capitalize()+' enrolled cut: '+x['answer'] for x in views)
    # A pair does not create one implicit latest continuation.
    return State(t,f,cuts[0] if len(cuts)==1 else None,mode,who),R.outcome('verified_paper_time_read',body,{'topic':f,'views':views})
def run(questions,profile='desk',audience='same_private_requester'):
    s=State();rows=[]
    for q in questions:s,r=step(profile,s,q,audience=audience);rows.append(r)
    return rows
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--profile',choices=tuple(R.GRANTS),default='desk');p.add_argument('--audience',choices=('same_private_requester','other_or_unverified'),default='same_private_requester');p.add_argument('questions',nargs='+')
    a=p.parse_args();print(json.dumps(run(a.questions,a.profile,a.audience),indent=2,ensure_ascii=False))
