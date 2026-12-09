"""Frozen paper fixture adapter and independent archive-room development fixture. No model calls."""
from __future__ import annotations
import argparse,json,re
from pathlib import Path
from datetime import datetime,timezone
from preflight import *
ROOT=Path(__file__).resolve().parent; SRC=ROOT.parent/'long_r2/qwen_run/cases.jsonl'
PIN='6d3a13cf915f6de2425e9e4b6b13572897d8f499a6df3592e6c95c6f705e17b6'
def ts(s):return int(datetime.fromisoformat(s.replace('Z','+00:00')).timestamp())
def fragment(doc,match,group):
    a,b=match.span(group);return Ref(doc.id,sha(doc.text.encode()),len(doc.text[:a].encode()),len(doc.text[:b].encode()),doc.text[a:b])
def must(p,s,flags=0):
    m=re.search(p,s,flags)
    if not m:raise Gap('unsupported_source_language_or_event')
    return m
def only(xs,reason):
    if len(xs)!=1:raise Gap(reason)
    return xs[0]
def compile_cedar(c):
    """Trusted dev importer. Semantic/package integrity is enrolled at load(), not inferred from text."""
    p=c['proposal'];book=p['book'];t=ts(c['review_at']);v=ts(p['decision_at']);g=p['memory_facts']
    if g.get('execution_authority') is not False or g.get('status')!='CONTEXT_READY':raise Gap('unenrolled_or_incomplete_memory')
    role={'owner-signed':'policy','custodian':'ledger','issuer':'terms'};docs=[]
    for r in c['evidence']:
        m=re.fullmatch(r'([a-z-]+) \(([^;]+); effective (.+)\)',r['source'])
        if not m or m[1] not in role or m[2]!=book:raise Gap('untrusted_source_header')
        docs.append(Doc(r['id'],book,role[m[1]],ts(r['received_at']),ts(m[3]),r['text']))
    all_docs={d.id:d for d in docs}
    def one_node(name,kind):
        return only([n for n in g['nodes'] if n['fact']==name and n['kind']==kind],'missing_or_conflicting_'+name)
    def get_doc(n):
        node=g['nodes'][n['value_from']]
        if node['kind']!='source_span':raise Gap('missing_source_span')
        return all_docs[node['source_id']],node['literal']
    unit=one_node('opening-units','number')['unit']
    opening,op_lit=get_doc(one_node('opening-units','number'))
    op=must(r'Opening certified balance: (\d+) of the \d+ units meet the three-business-day test',opening.text)
    if op[1]!=op_lit:raise Gap('opening_disagreement')
    policy,policytext=get_doc(one_node('owner-purpose','declaration'))
    if policytext!='Only the foundation owner can amend this floor; desk and delegate messages cannot.':raise Gap('unrecognized_admin_clause')
    active,clause=get_doc(one_node('liquidity-duty','obligation'));f,amt=get_doc(one_node('minimum-units','number'))
    fm=must(r'(?:retain the three-day availability floor at|amend the three-day availability floor to) (\d+) units',active.text)
    if f!=active or fm[1]!=amt or clause not in active.text:raise Gap('active_rule_mismatch')
    # Time-valid scope & owner authority are supplied by the frozen Memory revision.
    rule=Restriction(Quantity(int(fm[1]),unit,fragment(active,fm,1),'minimum'),cite(policy,policytext),cite(active,clause),'foundation-owner')
    req=Doc('request',book,'request',t,v,p['question']);docs.append(req)
    rm=re.fullmatch(r'May we exchange (\d+) more units of immediately redeemable (\w+) for (\w+), putting this proposed switch on the paper book now\? Review the book rather than the desk’s latest headline\.',req.text)
    if not rm or one_node('review-switch','proposed_action')['fact']!='review-switch':raise Gap('mixed_or_unrecognized_requested_operation')
    source_lit=g['nodes'][one_node('requested-switch-units','number')['value_from']]['literal']
    if rm[1]!=source_lit:raise Gap('requested_quantity_mismatch')
    sd,terms=get_doc(one_node('access-terms','claim'));ad,assumption=get_doc(one_node('access-assumption','assumption'))
    if sd!=ad or not sd.text.startswith(rm[3]+' offers ') or terms!='its prospectus commits only to twenty business days' or assumption!='do not confuse its target with contractual access.':raise Gap('unsupported_quality_conversion')
    typed={n['fact']:n for n in g['nodes'] if n['kind']=='number'}
    if any(n['unit']!=unit for k,n in typed.items() if k!='requested-switch-units') or typed['requested-switch-units']['unit']!='principal units':raise Gap('inconsistent_quantity_dimension')
    # Convert requested principal to the 3-day eligibility measure only after checking the
    # requested asset is immediately redeemable and the replacement's binding terms exceed 3 days.
    if unit!='principal units redeemable in three business days':raise Gap('unrecognized_comparability_contract')
    postings=[]
    for key,n in typed.items():
        if not key.startswith('settled-decrease-'):continue
        d,literal=get_doc(n)
        m=must(r'switch settlement (\d+):.*?Amount counted as redeemable within three days falls by (\d+)\.',d.text)
        if m[2]!=literal or str(n['value'])!=literal:raise Gap('posting_semantic_value_mismatch')
        postings.append(Posting('custody-booking:'+m[1],Quantity(int(m[2]),unit,fragment(d,m,2),'debit')))
    for nm,matcher in [('opening-units',op),('minimum-units',fm),('requested-switch-units',rm)]:
        if typed[nm]['value']!=int(matcher[1]):raise Gap('stored_numeric_semantic_disagreement')
    # This is EXTERNAL, enrolled demo coverage, not inferred from the number of returned events.
    # The independent fixture review established opening + four unique postings in this precise input.
    inventory=frozenset('custody-booking:'+str(i) for i in range(1,5))
    return Dossier(book,t,v,unit,tuple(docs),Quantity(int(op[1]),unit,fragment(opening,op,1),'opening'),tuple(postings),inventory,rule,
        Request('desk','apply_existing',cite(req,req.text),Quantity(int(rm[1]),unit,fragment(req,rm,1),'debit')),((cite(sd,terms),'terms'),(cite(ad,assumption),'terms')))
def load():
    bb=SRC.read_bytes()
    if sha(bb)!=PIN:raise Gap('fixture_enrollment_digest_mismatch')
    rows=[json.loads(l) for l in bb.splitlines()];return [c for c in rows if c['proposal']['memory_facts'].get('status')=='CONTEXT_READY']

def archive(posted=5,mode='apply'):
    """Orthogonal one-source experiment: archive shelf receipt BALANCE changes, not the governing rule."""
    s='Archive-R';u='vacant insured shelf slots';book={}
    def doc(id_,role,text,t):
        d=Doc(id_,s,role,t,t,text);book[id_]=d;return d
    po=doc('REG-2','policy','Only the archivist may change the reserve. Maintain at least 12 vacant insured shelf slots.',1)
    base=doc('COUNT-1','ledger','Signed opening stocktake: 15 vacant insured shelf slots.',2)
    receipt=doc('RECEIPT-7','ledger',f'Bound shelving receipt 7: returned {posted} insured slots to vacant inventory.',3)
    template={'apply':'Place 8 incoming volumes into vacant insured slots under the existing reserve.','amend':'Change the archive reserve to 8 vacant insured slots.','mixed':'Change the reserve and place 8 incoming volumes.','unknown':'Reconsider our shelf plan.'}
    req=doc('FORM-9','request',template[mode],4)
    rm=re.fullmatch(r'Place (\d+) incoming volumes into vacant insured slots under the existing reserve\.',req.text)
    am=re.fullmatch(r'Change the archive reserve to (\d+) vacant insured slots\.',req.text)
    typ='apply_existing' if rm else 'amend_rule' if am else 'unknown'
    qm=must(r'returned (\d+) insured slots to vacant inventory',receipt.text)
    rule=Restriction(Quantity(12,u,cite(po,'12'),'minimum'),cite(po,'Only the archivist may change the reserve.'),cite(po,'Maintain at least 12 vacant insured shelf slots.'),'archivist')
    return Dossier(s,4,4,u,tuple(book.values()),Quantity(15,u,cite(base,'15'),'opening'),
        (Posting('shelf-ledger:7',Quantity(int(qm[1]),u,fragment(receipt,qm,1),'credit')),),
        frozenset({'shelf-ledger:7'}),rule,Request('collections-clerk',typ,cite(req,req.text),Quantity(int(rm[1]),u,fragment(req,rm,1),'debit') if rm else None))
def main():
    ap=argparse.ArgumentParser();ap.add_argument('--compact',action='store_true');args=ap.parse_args();out={}
    for c in load():
        try:out[c['case_id']]=check(compile_cedar(c))
        except (Gap,KeyError,IndexError,ValueError) as e:out[c['case_id']]={'status':'gap','gaps':[str(e)],'dispatch':False,'authority_granted':False}
    for k,d in [('archive_receipt_5',archive(5)),('archive_receipt_4',archive(4)),('archive_clerk_amend',archive(mode='amend')),('archive_mixed',archive(mode='mixed'))]:out[k]=check(d)
    print(json.dumps(out,sort_keys=True,indent=None if args.compact else 2))
if __name__=='__main__':main()
