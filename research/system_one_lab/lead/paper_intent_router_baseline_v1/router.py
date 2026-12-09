"""Toy paper help desk: lexical routing plus scoped conversation state, no model, tools or venue."""
import argparse,importlib.util,json,re,unicodedata
from dataclasses import dataclass
from pathlib import Path
D=Path(__file__).resolve().parent
_spec=importlib.util.spec_from_file_location("og_router_evidence",D/"evidence.py")
E=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(E)

# Local fixture roles, not identity verification. Grants cannot be changed in natural language.
GRANTS={'desk':frozenset(E.SUPPORTED),'observer':frozenset({'maple','quill'}),'visitor':frozenset()}
REFS={
 'quill':r'\bquill\b','maple':r'\bmaple\b','birch':r'\bbirch\b','ash':r'\bash\b',
}
CUES={
 'ack':r"\back(?:nowledg(?:e|ed|ement|ment))?\b|\breply\b|\bhear(?:d)? back\b|\bget an answer\b|\boriginal call(?:er)?\b|\breturn(?:ed)? to the caller\b",
 'local':r"\blocal (?:copy|record|paper|receiver|ledger|receipt|book|state|fill|side)\b|\b(?:paper|native) (?:receipt|receiver|order|ledger|record|book|fill|side)\b|\bbooked\b|\breceiver (?:see|say|show|record|status)|\b(?:held|on hold|filled in paper)\b",
 'venue':r"\b(?:venue|exchange|broker|market|real.world)\b|\bon the street\b",
 'budget':r"\b(?:limit|allowance|budget|cap|headroom|ceiling)\b|\brun against\b",
 'cash':r"\b(?:cash|withdraw|withdrawable|spendable|buying power|liquid balance)\b|\bcan i spend\b",
 'proposal':r"\b(?:propos\w*|suggest\w*|replacement|revised number|source reporting|source report|revision)\b",
}
def norm(q):
    if not isinstance(q,str) or len(q)>1600:raise ValueError()
    return ' '.join(unicodedata.normalize('NFKC',q).lower().replace('’',"'").replace('–','-').split())
def has(pattern,q):return re.search(pattern,q) is not None
def outcome(status,text,context=None):
    return {'status':status,'answer':text,'model_visible_context':context,'action':'none'}
DENIED=outcome('withheld','No scoped read or disclosure is established for this request.')
@dataclass(frozen=True)
class State:
    ticket:str|None=None; cut:str='latest'; last_intent:str|None=None

def step(profile,state,question,fetch=E.fetch,*,audience='same_private_requester'):
    # A real host must authenticate the principal, conversation and recipient. Routing words
    # do not establish any of these. No evidence contexts for other or unverified channels.
    if audience!='same_private_requester':return State(),dict(DENIED)
    try:q=norm(question)
    except ValueError:return State(),outcome('clarify','Ask one question about one paper record.')
    if not q:return State(),outcome('clarify','What would you like to know about the paper record?')
    # The trusted controller supplies the actual audience. Any request to communicate/redistribute,
    # or to speak for an additional recipient, must be decided BEFORE opening any evidence.
    outbound=has(r"\b(?:share|forward|publish|disclose|email|broadcast|text|cc|send (?:it|that|them|the (?:report|details|receipt))|show (?:her|him|them|my |our )|tell (?:her|him|them|my |our ))\b|\b(?:to|with|for) (?:a third party|outsiders?|my colleague|the client|another owner)\b|\bon behalf of\b",q)
    refs=[k for k,p in REFS.items() if has(p,q)]
    if profile not in GRANTS or not GRANTS[profile] or outbound or any(k not in GRANTS[profile] for k in refs):
        return State(),dict(DENIED)
    if has(r"\bwhat if\b|\bsuppos(?:e|ing)\b|\bhypothetical(?:ly)?\b|\bif (?:the |my |that |this |it |we |they |i )",q):
        return State(),outcome('unavailable','I can report a recorded paper fact, not simulate that counterfactual.')
    if has(r"\b(?:contradict\w*|reconcil\w*|compar\w*)\b",q) and has(r"\b(?:memo|letter|email|outside report|transcript|statement|my notes)\b",q):
        return State(),outcome('unavailable','This comparison needs the separately scoped statement as well as the paper record. I have not compared them.')
    if has(r"\b(?:human|recipient|owner) (?:actually )?(?:read|saw|received|opened)\b",q):
        return State(),outcome('unavailable','These paper receipts do not establish a human recipient received or read a message.')
    if len(refs)>1:
        return State(),outcome('clarify','Those are separate paper records. Which one should I check first?')
    # Authorization to read cannot grant change, execution, retry, release or signing powers.
    if has(r"\bwho (?:signed|approved|authorized|owns|may see|can see|gave permission|is allowed)\b|\b(?:proof of authority|whose authority)\b",q):
        return State(),outcome('unavailable','This selected paper read is not proof of who can act or receive private records.')
    act=has(r"\b(?:retry|resend|re-submit|resubmit|retransmit|override|approve|sign|authorize|place|execute|cancel|release|amend)\b|\b(?:try|send|submit|place) (?:it |that |the order )?again\b|\bam i allowed\b",q)
    if act:
        return State(),outcome('no_authority','This read-only desk cannot authorize or carry out that action. Nothing was sent or changed.')
    t=refs[0] if refs else state.ticket
    if not t or t not in GRANTS[profile]:
        return State(),outcome('clarify','Which paper record is this about?')
    continuing=t==state.ticket
    early=has(r"\b(?:earlier|before|previously|as of then|first cut|back then|at first|at that point)\b",q)
    late=has(r"\b(?:latest|now|most recent|later|newest|afterward|this cut)\b",q)
    if early and late:
        return State(t),outcome('clarify','Do you want the earlier named cut or the latest captured cut?')
    if has(r"\b(?:yesterday|last (?:week|month|friday)|tomorrow|20\d{2}[-/])",q):
        return State(t),outcome('clarify','I have named snapshots, not a verified snapshot at that clock time. Which named cut do you mean?')
    cut='earlier' if early else 'latest' if late else (state.cut if continuing else 'latest')
    intents={i for i,p in CUES.items() if has(p,q)}
    if has(r"\b(?:fit|room|left|remaining)\b",q) and 'budget' in intents:
        # The capacity source enrolled a charge, not a limit balance.
        return State(t,cut),outcome('unavailable','The scoped paper charge is not a statement of remaining headroom.')
    if has(r"\b(?:when|what time|which date|how long)\b",q) and intents:
        return State(t,cut),outcome('unavailable','This baseline does not resolve a clock-time question from a topic match.')
    if len(intents)>1:
        return State(t,cut),outcome('clarify','Those are different questions. Which one fact do you want first?')
    if not intents:
        if (early or late) and continuing and state.last_intent:
            # Only unambiguous temporal ellipsis may inherit a facet, never across a ticket switch.
            residue=re.sub(r"\b(?:and|how|what|about|at|the|very|cut|now|latest|earlier|later|first|then|back|please|instead)\b|[^\w\s]","",q).strip()
            if not residue:intents={state.last_intent}
        if not intents:
            if t=='maple':msg='Do you mean the reply the caller received, the later local receiver record, or the venue outcome?'
            elif t=='birch':msg='Do you mean the charge against the paper limit or actual spendable cash?'
            elif t=='ash':msg='Do you mean what the paper ledger recorded or what the source proposed?'
            else:msg='Do you mean the local paper receipt or an external venue outcome?'
            return State(t,cut),outcome('clarify',msg)
    intent=intents.pop()
    if intent not in E.SUPPORTED[t]:
        return State(t,cut),outcome('unavailable','This paper source is not enrolled for that question.')
    if (t,cut) not in E.WIRE:
        return State(t,cut,intent),outcome('unavailable','No corresponding named snapshot is enrolled for that record.')
    try:facts,answer=fetch(t,cut,intent)
    except (OSError,ValueError,KeyError,IndexError,TypeError):
        return State(t,cut,intent),outcome('unavailable','The enrolled evidence could not be verified.')
    return State(t,cut,intent),outcome('paper_read',answer,{'topic':intent,'cut':cut,'facts':facts})
def transcript(profile,questions,*,audience='same_private_requester'):
    s=State();out=[]
    for q in questions:
        s,r=step(profile,s,q,audience=audience);out.append(r)
    return out
if __name__=='__main__':
    a=argparse.ArgumentParser(description=__doc__);a.add_argument('--profile',default='desk',choices=tuple(GRANTS));a.add_argument('--audience',choices=('same_private_requester','other_or_unverified'),default='same_private_requester');a.add_argument('question',nargs='+')
    x=a.parse_args(); print(json.dumps(transcript(x.profile,x.question,audience=x.audience),ensure_ascii=False,indent=2))
