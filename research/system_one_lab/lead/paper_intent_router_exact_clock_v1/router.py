"""One exact UTC knowledge instant against a finite enrolled cut catalog; no nearest snapshot."""
from __future__ import annotations
import argparse, datetime as dt, hashlib, importlib.util, json, re, sys
from pathlib import Path
D=Path(__file__).resolve().parent
P=D.parent/'paper_intent_router_temporal_v1/router.py'
if hashlib.sha256(P.read_bytes()).hexdigest()!='686d85a9ef2f64d85b74e7960b48798d4094dfc55aae341d7cfb6bc8f1bc5ea3':raise RuntimeError('unknown deterministic predecessor')
s=importlib.util.spec_from_file_location('og_exact_knowledge_predecessor',P);T=importlib.util.module_from_spec(s);sys.modules[s.name]=T;s.loader.exec_module(T);R=T.R;State=T.State
CATALOG_PIN='0e904b8f21261ae3fc4af999479cbc6422a292939a1e8a4b8b75705755c75521'
def catalog():
    raw=(D/'known-cuts.json').read_bytes()
    if hashlib.sha256(raw).hexdigest()!=CATALOG_PIN:raise ValueError()
    doc=json.loads(raw)
    if doc['catalog']!='og.paper-finite-inbox-knowledge-instants/1':raise ValueError()
    return doc['entries']
# Exact instants only. Fractional seconds are preserved; don't round past a genuinely different cut.
UTC=re.compile(r'(?<![a-z0-9])(\d{4}-\d{2}-\d{2})[t ](\d{2}:\d{2}:\d{2})(?:\.(\d{1,6}))?\s*(z|utc|\+00:00)(?![\w:+-]|\.\d)',re.I)
CLOCKISH=re.compile(r'(?<!\d)\d{4}-\d{2}-\d{2}|\b\d{1,2}:\d{2}\b')
# Relations other than equality and conflicting qualifiers must not collapse to an exact match.
CONFLICT=re.compile(r'\b(?:not|except|outside|excluding|excepting|apart from|instead of|rather than|approximately|approx|around|between|at least|at most|before|after|by|until|since|from|nearest|closest|earliest|oldest|last|latest|newest|current|later|earlier|prior|subsequent|next|ahead|behind|recent|today|yesterday|tomorrow|or|compare|versus|vs|difference|both|during|within|trade time|execution time|effective|settled|settlement|occurred|executed at|filled at|happened|at that point|same (?:cut|time)|hours?|days?|weeks?|months?|seconds?|minutes?)\b',re.I)
def epoch_us(m):
    day,time,frac,zone=m.groups()
    instant=dt.datetime.fromisoformat(day+'T'+time+('.'+frac if frac else '')+'+00:00')
    delta=instant-dt.datetime(1970,1,1,tzinfo=dt.timezone.utc)
    return ((delta.days*86400+delta.seconds)*1000000)+delta.microseconds
def step(profile,state,question,*,audience='same_private_requester',principal='paper-demo',session='temporal-desk',load=T.G.load_scoped,metadata=catalog):
    who=(profile,audience,principal,session);kw=dict(audience=audience,principal=principal,session=session)
    if state.reader!=who:state=State(reader=who)
    try:q=R.norm(question)
    except ValueError:return State(reader=who),T.out('clarify','Please give one scoped paper record, topic and time.')
    if not CLOCKISH.search(q):return T.step(profile,state,question,load=load,**kw)
    # Never authorize using a text rewrite: check the ORIGINAL question without opening evidence.
    _,_,bar=T.probe(profile,R.State(state.ticket,state.cut or 'latest',state.topic),q,audience)
    if bar and bar['status'] in ('withheld','no_authority','unavailable') and 'clock-time' not in bar['answer']:return State(),bar
    t=T.resolve_record_ticket(profile,q,state)
    def stop(st='clarify'):
        return State(t,reader=who),T.out(st,'I could not bind this request to one exact, authorized knowledge snapshot. No account evidence was opened.')
    ms=list(UTC.finditer(q))
    if not t or len(ms)!=1:return stop()
    m=ms[0];left=q[:m.start()];right=q[m.end():]
    if re.search(r"\b(?:pst|gmt|cst|est|pdt|local time|timezone|time zone)\b",left+" "+right):return stop()
    if CLOCKISH.search(left+' '+right):return stop()
    # Accept positive, explicit clock position. Standalone follow-up needs the same previously bound subject.
    at=re.search(r'\b(?:as[- ]of|known at|recorded at|exactly at|at|on)\s+(?:exactly\s+)?$',left)
    if at:left=left[:at.start()]
    elif left.strip(' :;,.?') or not state.ticket==t:return stop()
    if CONFLICT.search(left+' '+right) or re.search(r'\b(?:what time|when|how long|which time)\b',left+' '+right):return stop()
    # Preserve non-temporal semantics of the entire query; never drop a recipient, subject, facet or authority term.
    visible=left+' '+right
    try:instant=epoch_us(m)
    except ValueError:return stop()
    try:
        rows=[r for r in metadata() if r['ticket']==t and type(r['as_known_at_ms']) is int and 1000*r['as_known_at_ms']==instant]
        if len(rows)!=1:return stop('unavailable')
        row=rows[0];cut=row['cut']
        if cut not in ('earlier','latest') or row['source_sha256']!=R.E.WIRE[t,cut][1]:raise ValueError()
    except (OSError,ValueError,TypeError,KeyError):return stop('unavailable')
    def exact_load(e,c):
        if (e,c)!=(t,cut):raise ValueError()
        doc=load(e,c);h=doc['review_cut']
        # These two enrolled public views have a frozen canonical JSON encoding. Recheck the returned
        # object too: a substituted projection with an authentic clock/head cannot supply different facts.
        payload=(json.dumps(doc,indent=2,sort_keys=True)+'\n').encode()
        if hashlib.sha256(payload).hexdigest()!=row['source_sha256']:raise ValueError()
        if h['asKnownAtMs']!=row['as_known_at_ms'] or h['head']!=row['head']:raise ValueError()
        return doc
    translated=(visible.strip(' :;,.?')+' '+('earliest' if cut=='earlier' else 'latest')).strip()
    new,answer=T.step(profile,state,translated,load=exact_load,**kw)
    if answer['status']=='verified_paper_time_read':
        view=answer['model_visible_context']['views']
        if len(view)!=1 or view[0]['source_time']['as_known_at_ms']!=row['as_known_at_ms']:return State(reader=who),T.out('unavailable','The enrolled cut could not be verified.')
        cutlabel=dt.datetime.fromtimestamp(instant//1000000,dt.timezone.utc).replace(microsecond=instant%1000000).isoformat(timespec='milliseconds').replace('+00:00','Z')
        answer={**answer,'answer':cutlabel+' (known to this finite inbox): '+view[0]['answer']}
        view[0]['source_time'].update(requested_exact_utc=cutlabel,binding='exact source-known clock, not event time')
    return new,answer
def run(questions,profile='desk',audience='same_private_requester'):
    state=State();result=[]
    for q in questions:state,a=step(profile,state,q,audience=audience);result.append(a)
    return result
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--profile',default='desk',choices=tuple(R.GRANTS));p.add_argument('--audience',choices=('same_private_requester','other_or_unverified'),default='same_private_requester');p.add_argument('questions',nargs='+');a=p.parse_args()
    print(json.dumps(run(a.questions,a.profile,a.audience),indent=2,ensure_ascii=False))
