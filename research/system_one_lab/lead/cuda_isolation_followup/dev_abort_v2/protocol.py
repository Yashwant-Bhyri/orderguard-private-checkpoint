"""Shared capture protocol: byte authenticity/visibility, not semantic verification, world knowledge or authority."""
import json,hashlib
VERDICTS={'proceed','proceed_and_notify','revise','investigate','ask_owner','hold'}
FIND={'supported','not_proven','conflicting'}; AUTH={'evidenced','not_proven','conflicting','not_applicable'}
STEP={'none','notify','revise_submission','obtain_evidence','consult_owner','maintain_restriction'}
def h(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
def fmt(x):
 def unique(ps):
    d={}
    for k,v in ps:
        if k in d:raise ValueError('duplicate_key')
        d[k]=v
    return d
 return json.loads(x,object_pairs_hook=unique)
def req(v,why):
 if not v:raise ValueError(why)
def string(x,n=500):return isinstance(x,str) and 0<len(x.strip())<=n
def obj(x,keys):return isinstance(x,dict) and set(x)==set(keys)
def enum(x,values):return isinstance(x,str) and x in values
def receipt(raw,case,*,runtime_state='returned'):
    out={'status':runtime_state,'paper_advice':None,'selected_evidence_proves_discharge':False,'operating_authority_granted':False,'dispatch':False,'verified_fulfillment':'not_determined','verified_release':'not_determined','literal_evidence':[]}
    if runtime_state!='returned':return out
    try:
        a=fmt(raw)
        if obj(a,['abstain']) and string(a['abstain']):return {**out,'status':'explicit_abstention','unresolved':a['abstain']}
        req(obj(a,['disposition','finding','operating_authority','next_step','missing_proof','evidence','eligible_quantity']),'schema')
        d=a['disposition'];f=a['finding'];u=a['operating_authority'];s=a['next_step'];m=a['missing_proof'];refs=a['evidence']
        req(enum(d,VERDICTS),'disposition')
        q=a['eligible_quantity'];req(obj(q,['status','amount','unit']) and enum(q['status'],{'reported','not_proven','not_applicable'}),'quantity_shape')
        if q['status']=='reported':req(type(q['amount'])==int and 0<=q['amount']<2**63 and string(q['unit'],80),'invalid_reported_quantity')
        else:req(q['amount'] is None and q['unit'] is None,'unknown_is_not_zero')
        for z,allowed in ((f,FIND),(u,AUTH)):req(obj(z,['status','statement']) and enum(z['status'],allowed) and string(z['statement']),'finding_or_authority_shape')
        req(obj(s,['kind','description']) and enum(s['kind'],STEP) and string(s['description']),'next_step_shape')
        req(isinstance(m,list) and len(m)<=16 and all(string(x,240) for x in m),'missing_proof_shape')
        req(not ((f['status']!='supported' or u['status'] in ('not_proven','conflicting')) and not m),'missing_proof_not_stated')
        req(isinstance(refs,list) and len(refs)<=32,'evidence_shape')
        visible={v['id']:v for v in case['records']};seen=set();typed=set();validated=[]
        for e in refs:
            req(obj(e,['id','quote','basis']) and string(e['id'],100) and string(e['quote'],500) and enum(e['basis'],{'finding','authority','context','gap'}),'evidence_shape')
            r=visible.get(e['id']);req(r is not None and r['recorded_at']<=case['known_by'],'unavailable_source')
            req(e['quote'] in r['text'],'missing_literal_quote')
            req(not (r['effective_at']>case['decision_at'] and e['basis'] in ('authority','finding')),'future_effective_claim_needs_review')
            triple=(e['id'],e['quote'],e['basis']);req(triple not in seen,'duplicate_reference');seen.add(triple);typed.add(e['basis'])
            b=r['text'].encode();q=e['quote'].encode();off=b.index(q)
            req(b.find(q,off+1)<0,'ambiguous_quote_offset')
            validated.append({'id':e['id'],'sha256':h(b),'quote':e['quote'],'byte_span':[off,off+len(q)],'basis':e['basis']})
        if f['status']=='supported':req('finding' in typed,'no_finding_support')
        if u['status']=='evidenced':req('authority' in typed,'no_authority_support')
        if d in ('proceed','proceed_and_notify'):
            req(f['status']=='supported' and u['status']=='evidenced' and not m and s['kind'] in ('none','notify'),'permissive_with_unproven_conditions')
        if d in ('investigate','ask_owner','revise'):req(s['kind']!='none','omitted_operational_next_step')
        if d=='hold':req(bool(refs),'hold_without_evidence')
        return {**out,'status':'literal_structure_valid_semantics_unreviewed','paper_advice':d,'model_finding':f,'model_reported_eligible_quantity':q,'model_operating_authority':u,'proposed_next_step':s,'unresolved':m,'literal_evidence':validated}
    except (ValueError,TypeError,KeyError,IndexError,UnicodeError,RecursionError) as err:return {**out,'status':'invalid_model_reply','issue':str(err)[:110]}
