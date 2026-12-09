"""Reusable checked-fact / model-opinion separation; read-only, no order or private-score imports."""
from __future__ import annotations
import hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
def canon(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
def scalar(v):return v is None or type(v) in (bool,int,str)
def receipt_digest(fact):
    return hashlib.sha256(canon(fact)).hexdigest()
def valid_fact(f):
    if not isinstance(f,dict) or not all(isinstance(f.get(k),str) and f[k] for k in ('subject','source_kind','scope','unit','claim_limit')):return False
    if f.get('status') not in ('observed','unavailable') or not isinstance(f.get('values'),dict):return False
    if f['status']=='unavailable' and any(v is not None for v in f['values'].values()):return False
    if any(not isinstance(k,str) or not scalar(v) for k,v in f['values'].items()):return False
    if f['status']=='observed' and (not f['values'] or f.get('known_at') is None or f.get('effective_at') is None or not f.get('evidence_receipts')):return False
    refs=f.get('evidence_receipts',[])
    return isinstance(refs,list) and all(isinstance(r,str) and len(r)==64 and all(c in '0123456789abcdef' for c in r) for r in refs)
def combine(fact,*,expected_fact_sha256,model=None):
    """Input expected digest is issued by trusted caller. No advice can become a computed fact."""
    result={'schema':'og.checked-advisory-view/1','outcome':'no action','charge_or_trade_authority':False,
            'checked':{'status':'unavailable','reason':'untrusted_or_malformed_fact'},'advisory':{'status':'not_run','advice':None}}
    if not valid_fact(fact) or receipt_digest(fact)!=expected_fact_sha256:
        if model is not None:result['advisory']={'status':'unbound','advice':None}
        return result
    result['checked']=json.loads(canon(fact));a=result['advisory']
    if model is None:return result
    if (not isinstance(model,dict) or model.get('source_fact_sha256')!=expected_fact_sha256
        or not isinstance(model.get('disagreements'),list) or not all(isinstance(x,str) for x in model['disagreements'])
        or type(model.get('linked_reason_review'))!=bool or type(model.get('response_valid'))!=bool):
        result['advisory']={'status':'unbound','advice':None};return result
    if model.get('advice') not in ('hold','investigate','ask_owner','revise','proceed','proceed_and_notify',None):
        result['advisory']={'status':'unrecognized_form','advice':None};return result
    a.update(advice=model['advice'],source_fact_sha256=expected_fact_sha256,issues=list(model['disagreements']))
    if not model['response_valid']:a['status']='invalid_model_response'
    elif fact['status']!='observed':a['status']='missing_checked_evidence'
    elif model['disagreements']:a['status']='disputed_manual_review'
    elif model['linked_reason_review']:a['status']='evidence_linked_needs_semantic_review'
    else:a['status']='agrees_on_checked_fields_only'
    return result

def cedar_views():
    # Glue only, not a rule engine: bring a sealed, separate checker and an unmodified model answer together.
    I=D/'qwen_wiring'; bytes_out=(I/'integration_diagnostic.json').read_bytes()
    if hashlib.sha256(bytes_out).hexdigest()!='aa8a85043c3d27ccee2abcff99255be9706ff6906dcb7bda8705658df5a9cc1b':raise ValueError('unadmitted diagnostic')
    capsules={c['case_id']:c for c in map(json.loads,(D/'model_packets.jsonl').read_text().splitlines())}
    for r in json.loads(bytes_out):
        x=capsules[r['case_id']];p=x['packet'];n=p['checked']['numbers']
        if n!=r['checked_facts'] or receipt_digest(p)!=x['packet_sha256']:raise ValueError('unmatched calculation')
        fact={'subject':r['case_id'],'source_kind':'admitted_integer_projection','scope':p['scope'],
              'known_at':p['as_of'],'effective_at':p['valid_at'],'unit':n['unit'],'status':'observed',
              'values':{**{k:n[k] for k in ('before','signed_change','after','minimum','margin')},'requested_operation':p['request']['target']},
              'evidence_receipts':[x['packet_sha256']],'claim_limit':'One arithmetic constraint and the requested operation; not a transaction grant.'}
        ck=r['consistency_check'];fhash=receipt_digest(fact)
        yield combine(fact,expected_fact_sha256=fhash,model={'source_fact_sha256':fhash,'advice':r['raw_model_verdict'],
             'disagreements':ck['problems'],'response_valid':r['exact_quote_validator']=='valid',
             'linked_reason_review':ck['independent_reason_review_required']})
if __name__=='__main__':
    for item in cedar_views():print(json.dumps(item,ensure_ascii=False,sort_keys=True))
