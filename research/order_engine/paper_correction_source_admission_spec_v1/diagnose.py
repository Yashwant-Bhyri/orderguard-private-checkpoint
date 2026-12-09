"""Runnable design vectors. Only actual source input is an existing original, never a corrected receipt."""
import hashlib
import json
from dataclasses import replace
from pathlib import Path
from oracle import Cut, Node, Proposal, Seen, Target, compatible, tag_hash

BASE=Path(__file__).resolve().parent
AUTH=BASE.parent/'paper_corrective_lifecycle_v1/original-v1'
WIT=BASE.parent/'paper_original_effect_acceptance_v1/witness.json'
def digest(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def need(cond,msg):
    if not cond: raise ValueError(msg)
def replay():
    need(digest(BASE/'CONTRACT.md')=='8cd2180c9120654e9eecbf3cfeab005c8f2cb466ec331559d5c5f3a67a39533d','contract changed')
    need(digest(WIT)=='42faff52d75fe69a1abce0b2803beccb17b069154662d76fd9af7e7fcb1d3535','original witness changed')
    w=json.loads(WIT.read_bytes()); f=AUTH/'verified-original.json'
    need(digest(f)=='275e6747a6fbcae6c5e3401ae141088a2ca8969344b4f834f2faf97ff9eeae53','original capture mismatch')
    rec=json.loads(f.read_bytes())['receipt']; b=rec['body']; other=w['after_approval_original']
    need(b['executionOccurrenceId']==w['direct_original']['occurrence_id']!=other['occurrence_id'],'distinct controls')
    db=AUTH/'paper.sqlite'; filepin=w['physical_pins']['paper.sqlite']; need(digest(db)==filepin,'source file mismatch')
    t=Target(tag_hash('scope',b['scope']),tag_hash('original.order',b['order']),b['executionOccurrenceId'],tag_hash('full-original-receipt',rec))
    original=Node(t.original_receipt,1,None,0,b['executed']['units'])
    native=w['exact_final_head']['hash']
    v2=Proposal('hypothetical-role-generation-A',t,native,original.digest,2,39,'instrument_units',1000,39000,0)
    h=Cut(3,native,t,None,True,(original,),(),1000,'instrument_units')
    actual=compatible(v2,h)
    need(actual=='unsupported_correction_authority','native original must not grant correction role')
    # Days 0/3/5 are toy knowledge-time coordinates, NOT dates read from the native ledger. No signatures are minted.
    def known(c,*xs): return replace(c,independently_checked=tuple(Seen(v,k) for v,k in xs))
    c=known(replace(h,replacement_role_generation=v2.role_generation),(v2,3))
    n2=Node(v2.digest(),2,original.digest,3,39)
    v3=replace(v2,predecessor=n2.digest,revision=3,absolute_units=38,absolute_notional_usd_cents=38000)
    c3=known(replace(c,day=5,prior=(original,n2)),(v2,3),(v3,5))
    checks={}
    def check(name,p,cut,expected):
        got=compatible(p,cut); need(got==expected,f'{name}: {got} != {expected}'); checks[name]=got
    def isolated(name,v,expected):
        check(name,v,known(c,(v,3)),expected)
    check('adjacent_1_to_2',v2,c,'compatible_reference_only')
    check('adjacent_2_to_3',v3,c3,'compatible_reference_only')
    check('earlier_as_known_even_if_same_effective_day',v2,replace(c,day=2),'not_known_or_unverified_at_cut')
    check('missing_independent_check',v2,known(c),'not_known_or_unverified_at_cut')
    check('original_only_source',v2,h,'unsupported_correction_authority')
    check('cut_coverage_unknown',v2,replace(c,complete_relevant_history_and_siblings=False),'unknown_cut_coverage')
    isolated('changed_source_generation',replace(v2,role_generation='foreign-generation'),'wrong_role_generation')
    isolated('changed_tenant_or_enrollment',replace(v2,target=replace(t,scope_hash=tag_hash('scope',{**b['scope'],'tenantId':'different'}))),'wrong_source_scope_or_target')
    isolated('another_order_identity',replace(v2,target=replace(t,order_hash=other['order'])),'wrong_source_scope_or_target')
    isolated('other_native_occurrence',replace(v2,target=replace(t,occurrence_id=other['occurrence_id'])),'wrong_source_scope_or_target')
    isolated('wrong_native_cut',replace(v2,native_head=rec['eventHash']),'wrong_native_head')
    isolated('missing_predecessor',replace(v2,predecessor=None),'missing_predecessor')
    isolated('wrong_predecessor',replace(v2,predecessor='0'*64),'wrong_predecessor')
    isolated('version_skip',replace(v2,revision=4),'nonadjacent_revision')
    check('exact_replay',v2,c3,'duplicate_no_new_admission')
    fork=replace(v2,absolute_units=37,absolute_notional_usd_cents=37000)
    check('conflict_against_accepted_predecessor',fork,known(c3,(fork,4),(v2,3)),'competing_revision_unresolved')
    cc=known(c,(fork,3),(v2,3))
    check('concurrent_siblings_left',v2,cc,'competing_revision_unresolved')
    check('concurrent_siblings_right',fork,cc,'competing_revision_unresolved')
    check('absent_original',v2,replace(c,prior=()),'original_unavailable')
    check('discontinuous_pinned_history',v3,replace(c3,prior=(original,replace(n2,predecessor='0'*64))),'incomplete_prior_history')
    isolated('future_effective_known_now',replace(v2,effective_day=9),'known_future_effective_only')
    isolated('different_unit',replace(v2,unit='lots'),'unsupported_replacement_material')
    isolated('unclear_absolute_cents',replace(v2,absolute_notional_usd_cents=12345),'unsupported_replacement_material')
    need(original.digest==t.original_receipt and tuple(x.digest for x in c3.prior)==(t.original_receipt,v2.digest()),'original dropped')
    need(digest(db)==filepin and digest(f)=='275e6747a6fbcae6c5e3401ae141088a2ca8969344b4f834f2faf97ff9eeae53','source changed')
    return {'schema':'og.prospective-correction-spec/1','actual_correction_capability':actual,
            'actual_accepted_corrections':None,'actual_original_receipt_digest':t.original_receipt,
            'real_noninterference_scope':{'closed_native_file_sha256_before_and_after':filepin,
              'separate_native_original_id_untouched':other['occurrence_id'],'authority_writer_was_run':False},
            'hypothetical_absolute_units':[original.units,v2.absolute_units,v3.absolute_units],
            'hypothetical_knowledge_days':[0,3,5],'hypothetical_effective_days_of_proposals':[0,0],
            'reference_results':checks,'native_position_cash_capacity_after_correction':'not_measured',
            'production_fork_or_rollback_protection':'not_measured'}
if __name__=='__main__': print(json.dumps(replay(),sort_keys=True,indent=2))
