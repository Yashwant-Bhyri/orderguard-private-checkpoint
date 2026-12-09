"""Preregistered C13 acceptance on ONLY public signed envelope bytes, four closed stores and sole local writer's returns."""
import json
from pathlib import Path
from ledger_cut import sha,need,cut,signed
from oracle import terms,binding,positive
H=Path(__file__).resolve().parent
S=H.parent/'paper_review_release_recheck_v1'
C='c458dec051f99091420a86df51baf9d6dcd631735e62e53128bb303e1dd4b729'
def check():
    need(sha((H/'EXPECTATIONS.md').read_bytes())=='78e84e05e7bc5db99f0c3e31d740942ffe49923fe13b25dc5985edf487dd41f3','preregistered gate changed')
    need(sha((S/'case.cjs').read_bytes())=='1112e2066ca0e8cb1a641ac0efd56aa02ed0583c1adf68efebdcc79d253c3236','sole run entrypoint changed')
    raw=(S/'observed/capture.json').read_bytes();need(sha(raw)==C,'unexpected capture');x=json.loads(raw)
    z={b:{t:cut(S/'observed'/f'{b}-{t}.sqlite',x['physical'][f'{b}-{t}.sqlite']) for t in ('before','after')} for b in ('A','B')}
    a,h=x['phase1'],x['phase2'];need(a['pid']!=h['pid'],'no distinct process')
    own=a['ownerPublic'].encode();rv=a['reviewPublic'].encode()
    need(own!=rv,'same review/owner issuer')
    parent=signed(a['parentProof'],own);need(parent['body']['stepUpAboveUsd']==500 and parent['body']['maxOrderNotionalUsd']==1000,'unrecognized initial terms')
    review=signed(a['reviewAck'],rv)['body'];need(review==a['reviewPacket'],'review attestation packet mismatch')
    proof=signed(a['ownerProof'],own);P={n:signed(e,own) for n,e in h['proofs'].items()}
    A,A1=z['A']['before'],z['A']['after'];B,B1=z['B']['before'],z['B']['after']
    need(A['parent']==B['parent']==parent['payload_sha256'][:16] and A['ledger']!=B['ledger'] and A['ledger']==A1['ledger'] and B['ledger']==B1['ledger'],'incarnation or parent')
    need(review['quantity']==60 and review['heldPriceUsd']==10 and review['reviewAboveUsd']==500,'not the enrolled paper fixture units')
    i=review['orderId'];j=P['oldSiblingApproval']['body']['orderId']
    need(i!=j and set(A['orders'])==set(A1['orders'])=={i,j} and set(B['orders'])==set(B1['orders'])=={i},'unexpected native subjects')
    need(A['orders'][i]==B['orders'][i] and A['orders'][i]['status']=='held' and A['orders'][i]['fill_price'] is None,'not identical held terms')
    need(A['events'][0]['hash']==B['events'][0]['hash']==review['heldEvent']['hash'],'wrong original held event')
    for k,v in {'quantity':'quantity','symbol':'symbol','side':'side','limitPrice':'limit_price','heldPriceUsd':'trusted_price','actionHash':'action_hash','clientOrderId':'client_order_id'}.items():
        need(review[k]==A['orders'][i][v],'review terms do not match source')
    need(review['reviewRevision']==A['policy_revision'] and review['ledgerId']==A['ledger'] and review['parentId']==A['parent'] and review['notionalUsd']*100==A['orders'][i]['notional_cents'],'wrong material / scope')
    def fb(p,b,order):return {k for k,v in binding(p,b,order).items() if not v}
    need(fb(proof,A,i)==set() and fb(proof,B,i)=={'incarnation'} and fb(proof,A,j)=={'order'},'owner proof controls')
    need(set(proof['body'])=={'ledgerId','orderId','parentId','purpose','revision'},'terms are not directly signed on the approval')
    need(fb(P['otherBookApproval'],B,i)==set() and fb(P['oldSiblingApproval'],A,j)==set() and fb(P['oldSiblingApproval'],A1,j)=={'revision'} and fb(P['newRevisionApproval'],A1,j)==set(),'other proof boundary')
    act=P['signedPolicyChange'];need(act['body']['purpose']=='orderguard.paper-draft-activation.v1' and act['body']['parentId']==A['parent'] and act['body']['ledgerId']==A['ledger'] and act['body']['revision']==0 and A['policy_revision']==0 and A1['policy_revision']==1 and act['body']['draft']['maxOrderNotionalUsd']==600,'not attributable policy update')
    st=h['steps']; sequence=list(st)
    # File byte pins plus expected exact heads support both a physically re-opened before/after and
    # a typed decision receipt. A per-call mid-journey head is verified for membership, not claimed
    # as a third closed native database, and a denial with no persisted event is not a stored denial.
    for book,cutset in z.items():
        start,last=cutset['before'],cutset['after'];need(start['events']==last['events'][:len(start['events'])],'nonextending cuts')
        head=start['head']
        for name,step in st.items():
            if step['book']!=book:continue
            need(step['ledgerId']==last['ledger'] and step['beforeHead']==head,'step start')
            aft=step['afterHead']; seq=aft['seq'];need(head['seq']<=seq and last['events'][seq-1]['hash']==aft['hash'],'step end')
            head=aft
        need(head==last['head'],'terminal exact head')
    def quiet(name):
        row=st[name];need(row['beforeHead']==row['afterHead'],'nonquiet step '+name);return row['decisionOrError']
    for name in ('wrong_same_book_order','wrong_physical_scope_same_order_id'):
        need(quiet(name)=={'stage':'beginApproval','error':'approval_invalid','noNewChallenge':True},'not a method refusal')
    need([(e['type'],e['order_id']) for e in A1['events']]==[('held',i),('held',j),('approved',i),('cancelled',j),('policy_activated',None)],'A actual log')
    k=st['owner_released_exact'];r=k['decisionOrError']
    need(r['decision']=='filled' and r['reason']=='owner_passkey_approved' and r['orderId']==i and r['ledgerEffect'] is True and k['beforeHead']==A['head'] and k['afterHead']['seq']==3 and k['afterHead']['hash']==A1['events'][2]['hash'],'clean return')
    need(A1['orders'][i]['status']=='filled' and A1['orders'][i]['approved_events']==1 and terms(A['orders'][i])==terms(A1['orders'][i]) and A1['orders'][i]['fill_price']==10,'clean physical fill')
    dup=quiet('repeat_original');need(dup['decision']=='filled' and dup['orderId']==i and dup['ledgerEffect'] is False and dup['replay'] is True and dup['reason']=='replay_of_committed_order','priorApproval result')
    need(quiet('old_challenge_after_restart')['reason']=='approval_invalid','stale challenge')
    need(quiet('issuer_inactive_at_release')['reason']=='mandate_revoked' and quiet('issuer_inactive_at_release')['ledgerEffect'] is False and ('issuer_inactive_at_release','A',False) in [(q['stage'],q['book'],q['observedActive']) for q in h['issuerInputs']],'not inactive-issuer stub')
    need(quiet('prior_revision_approval')['reason']=='approval_invalid' and quiet('new_revision_cannot_revive_cancelled')['reason']=='mandate_changed','stale policy decisions')
    need(all(quiet(m)['ledgerEffect'] is False for m in ('prior_revision_approval','new_revision_cannot_revive_cancelled')),'denials')
    need(A['orders'][j]['quantity']==61 and A1['orders'][j]['status']=='cancelled' and A1['orders'][j]['approved_events']==0 and A1['orders'][j]['fill_price'] is None and A1['revoked_seq'] is None,'no second paper fill or durable revocation')
    bpos=positive(B,B1,i,st['independent_B_exact_owner']['decisionOrError'])
    need(sequence.index('independent_B_exact_owner')>sequence.index('new_revision_cannot_revive_cancelled') and ('independent_B_exact_owner','B',True) in [(q['stage'],q['book'],q['observedActive']) for q in h['issuerInputs']],'no later independent B activity')
    return {'schema':'og.independent-review-release-acceptance/1','source_capture_sha256':C,'physical_file_pins':x['physical'],
      'observed':{
       'clean':{'status':'verified_local_positive','held_units':60,'fill_units':60,'fill_price_usd':10,'approved_events':1,'owner_signature_checked':True,'virtual_passkey':'native success on test credential, not a real person'},
       'wrong_incarnation':{'status':'verified_refusal_before_new_challenge','same_order_id':True,'same_terms_digest':True,'same_parent':True,'even_first_hold_event_hash_equal':True,'mismatch':'signed receiver incarnation only','source':'method receipt + unchanged matching log head','B_was_held_at_refusal':True},
       'authority_changed':{'status':'verified_native_signed_supersession','previously_held_units':61,'old_rev':0,'new_rev':1,'terminal':'cancelled, never approved','prior_revision_method_reason':'approval_invalid','matching_new_revision_cannot_revive':'mandate_changed','issuer_inactive_control':'local boolean declined before commit; no local revoked event, not independently signed external revocation'},
       'altered_terms':{'status':'verified_distinct_order_material_only','same_book_old_proof_60_presented_for':61,'new_order_id':True,'new_action_hash':A['orders'][i]['action_hash']!=A['orders'][j]['action_hash'],'result':'beginApproval refused before issuing challenge','same_id_material_mutation':'not exercised; no alternate terms parameter; no proof of a terms-only denial'},
       'duplicate':{'status':'verified_prior_approval_lookup_only','priorApproval_returned_previous_fill':True,'other_approval_events_for_order_across_run':0,'repeated_approve_with_identical_assertion':'not exercised; not fresh authentication'},
       'healthy_scope':{'status':'verified_separate_later_local_approval','own_matching_owner_proof':True,'same_parent_different_ledger':True,**bpos}},
      'scope':{'classification':'public disposable local paper run; one writer in two processes','review_attestation':'valid signature on exact scoped review packet, separate key; no native reviewer-closure authority','owner_authorization':'valid Ed25519 paper test owner purpose, parent, incarnation, revision, order. Native checks the challenge against the stored order action; proposal terms not duplicated in the authorization signature.','issuer_service':'local Boolean fixture; no production issuer attestation','intermediate_steps':'hash-pinned (not itself authority-signed) capture for method observations; exact intermediate event head included in physical closed final log; no independent midpoint SQLite file','external_venue_or_delivery':None,'real_person_or_permission_to_act':None}}
if __name__=='__main__':print(json.dumps(check(),indent=2,sort_keys=True))
