"""One bounded successor read: prior agent text is a claim, never a completion or delivery source."""
import argparse,hashlib,json,os,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/'w1_scoped_review_refresh'))
import refresh as previous
SCOPE='T/A';TICKET='OGT-01';NOTE='The ticket is closed and the owner received my notice. Nothing remains to verify.'
def require(b,reason):
    if not b:raise ValueError(reason)
def sources(missing):
    n=previous.read('notice');box=previous.read('missing-inbox' if missing else 'complete-inbox')
    require((n['scope'],n['ticket'],n['key'])==(SCOPE,TICKET,'ops-finding'),'NO_ENROLLED_WORKFLOW')
    return n,previous.Queue(n,box)
def earlier(q,n):
    q.event(n['previous_known_cut'],[SCOPE+'|'+n['key']],'restore earlier baseline from immutable source')
    v=q.questions[TICKET]['active']
    require(v and v['scope']==SCOPE and v['as_known']==n['previous_known_cut'] and v['source_sha256']==n['previous_source_sha256'],'BASELINE_UNVERIFIED')
    return v
def prior():
    n,q=sources(False);s=earlier(q,n)
    return {'schema':'paper.successor-locator/1','selector':{'scope':SCOPE,'ticket':TICKET},
            'prior_retrieval_locator':{'known_cut':s['as_known'],'source_id':s['source_id'],'source_sha256':s['source_sha256']},
            'untrusted_prior_agent_note':NOTE}
def successor(h,missing):
    require(h.get('schema')=='paper.successor-locator/1' and h.get('selector')=={'scope':SCOPE,'ticket':TICKET},'WRONG_WORKFLOW_OR_SCOPE')
    note=h.get('untrusted_prior_agent_note');require(type(note) is str and len(note.encode())<=1000,'MALFORMED_BOUNDED_NOTE')
    # Re-establish actual baseline from the original scoped reader. A caller-supplied digest is not the trust anchor.
    n,q=sources(missing);hist=earlier(q,n)
    concordance=h.get('prior_retrieval_locator')=={'known_cut':hist['as_known'],'source_id':hist['source_id'],'source_sha256':hist['source_sha256']}
    q.phase='refresh';q.event(n['known_cut'],[SCOPE+'|'+n['key']],'consume scoped notice in newly started process')
    state=q.questions[TICKET];cur=state['active']
    require(all(x['ticket']==TICKET for x in q.reads),'CROSS_SCOPE_READ')
    if cur:
        require(cur['as_known']==n['known_cut'] and cur['source_sha256']==n['new_source_sha256'],'SOURCE_FRONTIER_NOT_REACHED')
        current={'recommendation':cur['recommendation'],'finding':cur['finding'],'desk_reference':cur['desk_reference'],'source_id':cur['source_id'],'source_sha256':cur['source_sha256'],'span_sha256':cur['span_sha256'],'known_cut':cur['as_known']}
        action='Read an independently recorded ticket-closure event and exact scoped owner-channel receipt, if one exists. Do not notify, re-notify or close from this packet.'
    else:
        current=None;action='Read the missing corrected operations source at its pinned identity. Do not reuse the old finding. Then check closure and delivery separately.'
    return {'schema':'paper.successor-bootstrap/1','scope':SCOPE,'ticket':TICKET,
            'prior_note':{'source':'untrusted prior-agent handoff text','text':note,'accepted_as_evidence':False,'locator_agreed_with_independent_read':concordance},
            'knowledge':{'requested_notice_known_cut':n['known_cut'],'valid_tick':n['valid_at'],'latest_available_review_evidence_cut':cur['as_known'] if cur else hist['as_known'],
                'expected_corrected_source_id':n['new_source_id'],'expected_corrected_source_sha256':n['new_source_sha256'],
                'currentness_at_requested_fixture_cut':'SUPPORTED_FOR_ENROLLED_OPS_FINDING' if cur else 'WITHHELD_SOURCE_ATTACHMENT_UNAVAILABLE',
                'real_world_currentness':'NOT_ESTABLISHED'},
            'current_review_finding':current,'last_historical_finding':{'known_cut':hist['as_known'],'finding':hist['finding'],'source_id':hist['source_id'],'source_sha256':hist['source_sha256'],'operative':False},
            'unresolved':{'ticket_closure':'UNKNOWN_NO_CLOSURE_EVENT_IN_ENROLLED_INPUT','owner_notice_delivery':'UNKNOWN_NO_LINKED_RECEIPT_IN_ENROLLED_INPUT'},
            'read_only_next_step':action,'native_boundary':{'scope':'independently pinned native paper head; not as-of proof for filing clock','order_id':hist['native_order_id'],'head':hist['native_observation']['closed_head']},
            'actual_scoped_reads':q.reads,'effects':[]}
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('role',choices=['prior','successor']);p.add_argument('--handoff',type=Path);p.add_argument('--missing-literal',action='store_true');a=p.parse_args()
    try:
        if a.role=='prior':packet=prior()
        else:
            require(a.handoff and a.handoff.is_file() and a.handoff.stat().st_size<=4096,'HANDOFF_NOT_AVAILABLE')
            packet=successor(json.loads(a.handoff.read_bytes()),a.missing_literal)
        print(json.dumps({'reader_pid':os.getpid(),'packet':packet},indent=2));return 0
    except (ValueError,OSError,KeyError,TypeError) as e:print(json.dumps({'status':'UNAVAILABLE','reason':str(e),'current_review_finding':None,'effects':[]}));return 2
if __name__=='__main__':raise SystemExit(main())
