"""One authorized paper fixture read with durable local budget; no networking, model or external actions."""
import argparse,copy,json,sqlite3,sys,tempfile
from pathlib import Path
D=Path(__file__).resolve().parent; LEAD=D.parent; IC1=LEAD.parent/'inventory_coverage_dev'
sys.path[:0]=[str(IC1),str(LEAD/'authority_math_adapter'),str(LEAD/'unsupported_handback_v1')]
from verify import check
from wire import ref
from handback import compile_handback,canon,sha
from evidence_display import inventory
ORIGINAL='inventory-cut/folio-north/2025-06-20T12:00:00Z'
PIN_T='1a5d1e0239e44830c5c5c1566e524e95223e8730118ab91adcba1e247cf4bc59'
PIN_R='487da5826752a984599b8c383b70d5bdf5ed0f490d7f22d36e56cc3af40d28e4'
PIN_H='a1c08cd6d030b0d4219181f6080992a3c9ff145acce16776f872552cd7cd47f0'
STORES={'enrolled':'0f0d2f105933eba9ad4ad1b439ad3fa2a1a7dcfc98d3b67d6a5da4b0dd51844a','wrong_scope':'ab04dc8e1d4f0f77d95c9e989a1434fa6c2eb0b15f723ea844da187de5fe11d9','repeated':'f8189cf0a23eff034eee3557c85c0fc074ac348a2f17363ec63d36fa25e8a837'}
def pinned(p,d):
    b=p.read_bytes()
    if sha(b)!=d: raise ValueError('fixture bytes do not match independent pin')
    return json.loads(b)
def stamp(x):return sha(canon(x))
def original():
    return pinned(IC1/'frozen/trusted/02-missing-interior.json',PIN_T),pinned(IC1/'frozen/returned/02-missing-interior.json',PIN_R)
def verify(a,p):
    q=a['query']; pin=a['pinned_receipt_sha256']
    obs=check(q,pin,p['receipt'],p['opening'],p['postings'])
    return obs,inventory(q,pin,obs)
def bound_handback(a,p,obs):
    q=a['query'];s=q['scope']
    event={'case':ORIGINAL,'scope':s['depot']+'/'+s['room'],'subject':s['sku'],'known_at':q['known_through'],'effective_at':q['effective_through'],'source_kind':'inventory_coverage','observation_sha256':stamp({'anchor':a,'original':p,'observation':obs}),'issues':[{'kind':'admission_refused','profile':'inventory_membership'}]}
    return compile_handback(event,trusted_event_sha256=stamp(event),authorized_scope=event['scope'],known_at=event['known_at'],effective_at=event['effective_at'])
def plan():
    a,p=original(); o,v=verify(a,p)
    if o['reason']!='membership_mismatch' or v['checked']['status']!='unavailable':raise ValueError('no enrolled unresolved membership issue')
    req=bound_handback(a,p,o);receipt=p['receipt']; got={i['id']:ref(i) for i in p['postings']}; want={i['id']:i for i in receipt['posting_refs']}; gap=sorted(set(want)-set(got))
    if len(gap)!=1 or any(k not in want or want[k]!=x for k,x in got.items()):raise ValueError('not one uniquely addressable missing record')
    loc={**a['query'],'scope':copy.deepcopy(a['query']['scope']),'receipt_sha256':a['pinned_receipt_sha256'],'epoch':receipt['epoch'],'source_ref':want[gap[0]]}
    return a,p,req,v,loc
def incoming(which):
    if which=='inventory':return plan()[2]
    return next(x['handback'] for x in pinned(LEAD/'unsupported_handback_v1/observed.json',PIN_H) if x['scenario']=={'runtime':'actual_runtime_unavailable','other_business_fact':'fictional_unproven_filing_and_delegation'}[which])
class FixedPaperStore:
    """Exact local lookup only. Delivery modes exercise bad replies to the same admissible query, not tools."""
    def __init__(self,mode):
        if mode not in (*STORES,'missing'):raise ValueError('unregistered store')
        self.mode=mode;self.calls=[]
    def read(self,loc):
        if self.calls:raise RuntimeError('second store read not admitted')
        enrolled={'scope':{'depot':'Cairn Archives','room':'North','sku':'Ochre blank folio','unit':'single-folio'},'effective_through':'2025-06-20T12:00:00Z','known_through':'2025-06-20T12:00:00Z','receipt_sha256':'5fa6fdd49b30466e355a440532e12d262bceb445b0207d1b164b374d7c939af6','epoch':'Cairn-folio-v1','source_ref':{'id':'loan-19','rev':1,'sha256':'5f68fce618e77e453dd18de82ae8bd69d267eb06ad0ea14a49fd7197bc1e0cab'}}
        if loc!=enrolled:raise ValueError('outside fixed fixture capability')
        self.calls.append(copy.deepcopy(loc))
        return None if self.mode=='missing' else pinned(D/'store'/(self.mode+'.json'),STORES[self.mode])
def end(status,detail,**kw):return {'schema':'og.dev.checked-handoff-loop/v1','status':status,'detail':detail,'lookup_budget':1,'lookup_calls_this_invocation':0,'substantive_decision':None,'fulfillment':'not_determined','authorization':'not_determined','executed_action':'none','external_contact':False,**kw}
def run(hb,store,db):
    # No source lookup or budget reservation on a blocked model, unknown or unrelated substantive reason.
    if not isinstance(hb,dict) or hb.get('source_kind')!='inventory_coverage':return end('not_routed','No matching enrolled inventory read. Preserve the original cause and unresolved facts.',original_handback=hb)
    a,p,allowed,v,loc=plan()
    if hb!=allowed:return end('not_routed','Handback does not match the complete enrolled request and original evidence.',original_handback=hb)
    request_id=stamp({'request':ORIGINAL,'anchor':a,'original_response':p,'handback':hb})
    base={'original_handback':hb,'request_id':request_id,'trusted_query':a,'before':v,'enrolled_locator':loc}
    db.execute('CREATE TABLE IF NOT EXISTS budget(request TEXT PRIMARY KEY, sealed TEXT)');db.commit()
    # Commit the single reservation before the lookup. Concurrent readers, including crash recovery,
    # cannot repeat it. A crash after reservation is not made good by secretly retrying.
    with db:
        won=db.execute('INSERT OR IGNORE INTO budget(request,sealed) VALUES (?,NULL)',(request_id,)).rowcount
    if not won:
        cached=db.execute('SELECT sealed FROM budget WHERE request=?',(request_id,)).fetchone()[0]
        if cached is None:return end('reserved_outcome_unknown','An attempt was reserved; absence of a durable result does not justify a second read.',transitions=['existing_reservation','stop_unknown'],**base)
        return end('replay_no_lookup','Return prior sealed result at its original cutoff; no new retrieval or verification claimed.',prior_result=json.loads(cached),**base)
    trail=['original_evidence_unavailable','one_exact_read_reserved'];receipt=None;newobs=None;after=v
    try: record=store.read(copy.deepcopy(loc));trail.append('one_local_read')
    except Exception:
        result=end('read_unavailable','Fixture read did not return usable evidence. Budget remains spent.',lookup_calls_this_invocation=len(store.calls),transitions=trail+['stop_unresolved'],after=v,**base)
    else:
        candidate=copy.deepcopy(p)
        if record is not None: candidate['postings'].append(record)
        # Re-run the actual IC1 verifier AND presenter on the original set plus returned bytes (even for None).
        newobs,after=verify(a,candidate);trail+=['same_request_reverified']
        verified=newobs.get('status')=='verified_complete' and after['checked']['status']=='observed'
        state='registry_balance_recovered' if verified else 'stopped_unresolved'
        detail=('One independently pinned missing posting completed the listed set. The registry-scoped balance is now reportable.' if verified else 'No usable progress on the original scoped request. No number, replacement request or second read.')
        receipt={'return':'not_found' if record is None else 'record_returned','row_sha256':None if record is None else stamp(record),'verifier_status':newobs['status'],'verifier_reason':newobs['reason']}
        result=end(state,detail,lookup_calls_this_invocation=len(store.calls),transitions=trail+[state],read_receipt=receipt,after=after,**base)
    with db:db.execute('UPDATE budget SET sealed=? WHERE request=? AND sealed IS NULL',(canon(result).decode(),request_id))
    return result
def demo():
    out={}
    for mode in (*STORES,'missing'):
        with tempfile.TemporaryDirectory() as t:
            filepath=Path(t)/'budget.sqlite'; db=sqlite3.connect(filepath)
            try:out[mode]=run(incoming('inventory'),FixedPaperStore(mode),db)
            finally:db.close()
            if mode=='enrolled':
                db=sqlite3.connect(filepath)
                try:out['reopened_replay']=run(incoming('inventory'),FixedPaperStore('wrong_scope'),db)
                finally:db.close()
    for name in ('runtime','other_business_fact'):
        db=sqlite3.connect(':memory:')
        try:out[name]=run(incoming(name),FixedPaperStore('enrolled'),db)
        finally:db.close()
    return out
if __name__=='__main__':
    x=argparse.ArgumentParser();x.add_argument('--demo',action='store_true');x.add_argument('--reason',choices=('inventory','runtime','other_business_fact'));x.add_argument('--paper-store',choices=(*STORES,'missing'));x.add_argument('--budget-db',type=Path);a=x.parse_args()
    if a.demo and not any([a.reason,a.paper_store,a.budget_db]):res=demo()
    elif not a.demo and all([a.reason,a.paper_store,a.budget_db]):
        db=sqlite3.connect(a.budget_db)
        try:res=run(incoming(a.reason),FixedPaperStore(a.paper_store),db)
        finally:db.close()
    else:x.error('use --demo or --reason --paper-store --budget-db <local journal>')
    print(json.dumps(res,ensure_ascii=False,sort_keys=True))
