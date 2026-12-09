"""Unsent owner view of one scoped native paper call at a named knowledge cut."""
from __future__ import annotations
import argparse, base64, hashlib, json
from pathlib import Path
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

HERE=Path(__file__).resolve().parent
SOURCE=HERE.parents[3]/'order_engine/paper_review_release_recheck_v1/observed'
CAPTURE='c458dec051f99091420a86df51baf9d6dcd631735e62e53128bb303e1dd4b729'
SCOPE='C13-fiction/book-A'
LEDGER='78945c616a7959abf09dcd3ca428dcf3'
CASES={
    'target-held':('review-60','before'),'target-restarted':('review-60','old_challenge_after_restart'),
    'target-committed':('review-60','owner_released_exact'),'target-replayed':('review-60','repeat_original'),
    'other-request-issuer-declined':('review-61','issuer_inactive_at_release'),
    'other-request-prior-approval':('review-61','prior_revision_approval')}
def required(ok):
    if not ok:raise ValueError('source not admitted')
def bound(path,digest):
    with path.open('rb') as f:raw=f.read(262145)
    required(0<len(raw)<=262144 and hashlib.sha256(raw).hexdigest()==digest)
    return raw
def one(it):
    xs=list(it);required(len(xs)==1);return xs[0]
def decoded(proof,pem):
    key=load_pem_public_key(pem.encode());required(isinstance(key,Ed25519PublicKey))
    raw=base64.b64decode(proof['payload'],validate=True);key.verify(base64.b64decode(proof['signature'],validate=True),raw)
    return json.loads(raw)
def blank():
    return dict(schema='og.operator.paper-review-release/2',status='unavailable',source=None,subject=None,
        fixture_review_ack=None,receiver_call=None,local_record=None,desk_review_closed=None,human_saw_this=None,
        owner_delivery=None,venue_execution=None,financial_settlement=None,action='none',permission_to_act=False,
        draft='The selected evidence is unavailable for this request and cut. No release or outcome is established.')
def read(case,*,subject=None,scope=SCOPE,ledger=LEDGER,audience='enrolled-private',source=SOURCE):
    # Synthetic enrollment, not real identity or filesystem isolation. Deny before opening the source bundle.
    if (case not in CASES or audience!='enrolled-private' or scope!=SCOPE or ledger!=LEDGER or
            subject not in (None,CASES[case][0])):return blank()
    client,stage=CASES[case];v=blank()
    try:
        x=json.loads(bound(source/'capture.json',CAPTURE));required(x['schema']=='og.paper-review-release-recheck/1')
        p=x['phase1'];a=x['phase2'];scope0=p['scopes']['A'];base=p['initial']['A']
        required(scope0['ledgerId']==base['ledgerId']==ledger and scope0['tenantId']+'/'+scope0['bookId']==scope and p['pid']!=a['pid'])
        frozen_name='A-before.sqlite' if stage=='before' else 'A-after.sqlite'
        bound(source/frozen_name,x['physical'][frozen_name])  # exact retained physical bytes, not an invented intermediate file.
        initial=one(row for row in base['orders'] if row['key']==client)
        oid=initial['id'];required(initial['status']=='held')
        terms=p['reviewPacket'];required(terms['ledgerId']==ledger and terms['clientOrderId']=='review-60')
        ack=decoded(p['reviewAck'],p['reviewPublic']);required(ack==terms)
        local_before=base['head'];call=None
        if stage=='before':
            r=initial;cut=local_before
        else:
            s=a['steps'][stage];required(s['book']=='A' and s['ledgerId']==ledger)
            r=one(row for row in s['nativeOrderStates'] if row['id']==oid and row['key']==client)
            cut=s['afterHead'];z=s['decisionOrError'];call=dict(result=z['decision'],reason=z['reason'],new_ledger_effect=z['ledgerEffect'])
            if not z['ledgerEffect']:required(cut==s['beforeHead'])
            # The step capture is bounded to the same archived chain, not the later status of the row.
            chain=a['final']['A']['state']['events'];one(e for e in chain if e['seq']==cut['seq'] and e['hash']==cut['hash'])
        required(initial['quantity']==r['quantity'] and initial['notionalUsd']==r['notionalUsd'])
        record={'status_at_observed_cut':r['status'],'quantity':r['quantity'],'simulated_original_event':None}
        if client=='review-60':
            required(terms['orderId']==oid and terms['quantity']==r['quantity'] and terms['status']=='held')
            v['fixture_review_ack']={'scope':'exact held terms','synthetic_acknowledgment':True,'grants_approval':False}
            if stage in ('owner_released_exact','repeat_original'):
                f=a['final']['A'];orig=f['original'];b=orig['receipt']['body'];o=b['order'];node=b['knownBy']
                owner=decoded(p['ownerProof'],p['ownerPublic'])
                required(owner['orderId']==oid and owner['ledgerId']==ledger and owner['revision']==terms['reviewRevision'] and
                    owner['parentId']==terms['parentId'] and owner['purpose']=='orderguard.paper-order-approval.v1')
                required(f['query']['scope']==scope0==b['scope'] and orig['status']=='verified_local_original' and orig['actionAuthority'] is False and
                    b['type']=='orderguard.local-paper.original-execution.v1' and o['clientId']==client and o['id']==oid and o['actionHash']==terms['actionHash'] and
                    b['executed']['units']==r['quantity'] and b['executed']['unit']=='instrument_units' and b['source']=='L8_local_full_at_trusted_price' and
                    node['eventType']=='approved' and orig['receipt']['eventHash']==cut['hash'] and node['seq']==cut['seq'] and r['status']=='filled')
                record['simulated_original_event']={'seq':node['seq'],'event_hash':orig['receipt']['eventHash'],'units':b['executed']['units']}
        if stage=='before':
            required(r['status']=='held' and terms['notionalUsd']>terms['reviewAboveUsd'])
            text='The 60-unit paper order exceeded the step-up threshold and was held. The test reviewer acknowledged those exact terms. That acknowledgment was not the owner’s approval or a fill.'
        elif stage=='old_challenge_after_restart':
            required(call==dict(result='denied',reason='approval_invalid',new_ledger_effect=False) and r['status']=='held')
            text='After restart, the old challenge did not release this paper order. The receiver refused it and the original remained HELD.'
        elif stage=='owner_released_exact':
            required(call==dict(result='filled',reason='owner_passkey_approved',new_ledger_effect=True) and one(q for q in a['issuerInputs'] if q['stage']==stage and q['book']=='A')['observedActive'] is True)
            text='After restart, a fresh challenge and the owner proof for this exact order passed the local paper receiver’s checks. The receiver recorded one simulated 60-unit execution. This does not establish closure of a separate desk review or any venue action.'
        elif stage=='repeat_original':
            required(call==dict(result='filled',reason='replay_of_committed_order',new_ledger_effect=False))
            text='The repeated paper request returned the previously committed 60-unit simulated execution. It added no second execution.'
        elif stage=='issuer_inactive_at_release':
            required(call==dict(result='denied',reason='mandate_revoked',new_ledger_effect=False) and r['status']=='held' and one(q for q in a['issuerInputs'] if q['stage']==stage and q['book']=='A')['observedActive'] is False)
            text='At the release check the fixture issuer reported inactive. The local receiver declined this 61-unit request, leaving it HELD at that cut; it did not record a fill.'
        else:
            update=a['steps']['synthetic_owner_restates_policy'];event=one(e for e in chain if e['type']=='cancelled' and e['orderId']==oid and e['seq']<=cut['seq'])
            pol=decoded(a['proofs']['signedPolicyChange'],p['ownerPublic']);old=decoded(a['proofs']['oldSiblingApproval'],p['ownerPublic'])
            required(old['ledgerId']==ledger==pol['ledgerId'] and old['orderId']==oid and old['revision']<update['decisionOrError']['policyRevision'] and
                event['seq']<=update['afterHead']['seq']<=cut['seq'] and call==dict(result='denied',reason='approval_invalid',new_ledger_effect=False) and r['status']=='cancelled')
            text='A signed policy change cancelled this 61-unit paper order. The later attempt using an older approval was refused; it did not revive the order or record a fill.'
        v.update(status='verified_scoped_paper_capture',source={'capture_sha256':CAPTURE,'physical_archive_sha256':x['physical'][frozen_name],
            'physical_archive_role':'same scoped chain, not necessarily the intermediate cut','selected_step':stage,'observed_native_head':cut},
            subject={'scope':scope,'ledger':ledger,'original':client,'order_id':oid},receiver_call=call,local_record=record,draft=text)
        return v
    except (OSError,KeyError,ValueError,TypeError,InvalidSignature,IndexError):return blank()
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('case');p.add_argument('--scope',default=SCOPE);p.add_argument('--ledger',default=LEDGER);p.add_argument('--subject');p.add_argument('--audience',default='enrolled-private')
    print(json.dumps(read(**vars(p.parse_args())),indent=2,sort_keys=True))
