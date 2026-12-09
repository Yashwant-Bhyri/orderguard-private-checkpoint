"""Re-adjudicate frozen signed bytes + exercise actual read-only product entry; no writer or test-source import."""
from pathlib import Path
from collections import defaultdict
import base64
import hashlib
import json
import os
import subprocess
from cryptography.exceptions import InvalidSignature
from cryptography.hazmat.primitives import serialization as ser
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey

HERE=Path(__file__).resolve().parent
APP=HERE.parent/'paper_correction_shadow_v1'
DATA=APP/'observed'
CUSTODY='5aecb5ee7578103db2cd056721af6b2596cf18644d9e5f4e65752ceade6c1ffd'
SPEC='8cd2180c9120654e9eecbf3cfeab005c8f2cb466ec331559d5c5f3a67a39533d'
sha=lambda b:hashlib.sha256(b).hexdigest()
dump=lambda o:json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(',',':'),allow_nan=False).encode()
digest=lambda o:sha(dump(o))
load=lambda p:json.loads(p.read_bytes())
def need(cond,why):
    if not cond: raise ValueError(why)
def pk(name):
    k=ser.load_pem_public_key((DATA/name).read_bytes())
    need(isinstance(k,Ed25519PublicKey),'wrong public key type')
    return k
fp=lambda k:sha(k.public_bytes(ser.Encoding.DER,ser.PublicFormat.SubjectPublicKeyInfo))
def issue_checked(k,domain,env):
    # Verification only. Never ask any local or remote process to sign.
    need(set(env)=={'s','b'},'unknown envelope')
    k.verify(base64.urlsafe_b64decode(env['s']+'=='),domain.encode()+b'\0'+dump(env['b']))
    return env['b']
def cli(case,cust,root=None,role=None,head=None):
    env={**os.environ,'NODE_PATH':str(HERE.parents[3]/'orderguard/node_modules'),'TSX_DISABLE_CACHE':'1'}
    proc=subprocess.run(['node','--no-warnings',str(APP/'verify.cjs'),str(DATA),case,
                         root or cust['custodianSpki'],role or cust['roleDigest'],head or cust['heads'][case]],
                        text=True,capture_output=True,env=env,check=False)
    need(proc.returncode in (0,2),f'CLI error: {case}')
    val=json.loads(proc.stdout)
    need(proc.returncode==(2 if val['status'] in ('unavailable','disputed') else 0),'CLI exit contract')
    need(val['nativeBookedCorrection'] is None and val['actionAuthority'] is False,'unwarranted action')
    return val
def inspect(case,cust,authority,source,g,orig):
    packet=load(DATA/'cases'/(case+'.json')); seal=packet['cut']
    need(digest(seal)==cust['heads'][case],'not chosen frontier')
    cut=issue_checked(authority,'og.paper-shadow.review-frontier/1',seal)
    need(cut['epoch']==g['epoch'] and cut['nativeHead']==g['nativeHead'] and cut['roleDigest']==cust['roleDigest'] and
        cut['stream']=='single-occurrence-shadow-inbox/1','wrong cut scope')
    encoded=packet['deliveries']; refs=cut['entries']
    need(cut['throughSeq']==len(refs)==len(encoded) and 0<=len(refs)<=128,'prefix incomplete')
    verified=[]; problems=[]; last=g['nativeReportedAtMs']
    for i,(env,ref) in enumerate(zip(encoded,refs),1):
        d=digest(env)
        need(ref['seq']==i and ref['envelopeSha256']==d and last<=ref['observedAtMs']<=cut['asKnownAtMs'],'bad finite roster')
        last=ref['observedAtMs']
        try: v=issue_checked(source,'og.paper-shadow.replacement/1',env)
        except InvalidSignature:
            problems.append('signature');continue
        for key in ('scope','epoch','nativeHead','orderId','clientOrderId','actionHash','occurrenceId','unit'):
            if v[key]!=g[key]: problems.append(key)
        for key,value in {'roleDigest':cust['roleDigest'],'previousDigest':g['predecessorDigest'],'previousRevision':1,'revision':2,
                          'effectiveAtMs':g['nativeReportedAtMs']}.items():
            if v[key]!=value: problems.append(key)
        n=v['replacementUnits']
        need(type(n) is int and 0<n<=orig['executed']['units'] and v['effectiveAtMs']<=v['reportedAtMs']<=last,
             'unsupported negative or chronology in frozen campaigns')
        verified.append((v['commandId'],n,d))
    ids=defaultdict(set)
    for ident,_,dig in verified: ids[ident].add(dig)
    if problems: status='unavailable'
    elif any(len(ds)>1 for ds in ids.values()) or len(ids)>1: status='disputed'
    elif not ids: status='no_report_in_enrolled_cut'
    else: status='verified_shadow_report_only'
    prod=cli(case,cust)
    need(prod['status']==status,f'independent/product disagreement: {case}')
    if status=='verified_shadow_report_only':
        rep=prod['sourceReportedReplacement']
        need(rep['units']==verified[0][1] and rep['digest']==verified[0][2] and rep['revision']==2 and
             rep['meaning']=='proposed_absolute_replacement_not_booked','wrong signed source statement surfaced')
    else: need(prod['sourceReportedReplacement'] is None,'truth promoted')
    return {'adjudication':status,'signed_frontier_seq':cut['throughSeq'],'mismatching_fields':sorted(set(problems)),
            'independently_verified_unique_command_bodies':len({x[2] for x in verified}),
            'matched_native_cli':True}
def read_all():
    f=DATA/'review-custody.json'; need(sha(f.read_bytes())==CUSTODY,'wrong custody')
    need(sha((HERE.parent/'paper_correction_source_admission_spec_v1/CONTRACT.md').read_bytes())==SPEC,'previous contract mismatch')
    cust=load(f); auth=pk('custodian.pub'); source=pk('source.pub')
    need(fp(auth)==cust['custodianSpki'] and fp(auth)!=fp(source),'unseparated signers')
    role=load(DATA/'role.json');need(digest(role)==cust['roleDigest'],'no exact grant')
    g=issue_checked(auth,'og.paper-shadow.role/1',role); q=load(DATA/'query.json')
    need(g['operation']=='local_source_shadow_units_replacement_only' and fp(source)==g['sourceSpki']==g['scope']['sourceKeySha256']
         and all(q[k]==g[k] for k in ['scope','actionHash','orderId','clientOrderId']) and q['exactHead']==g['nativeHead'],'incorrect grant or original query')
    native=load(DATA/'native-original.json');rec=native['receipt'];o=rec['body']
    source.verify(base64.urlsafe_b64decode(rec['signature']+'=='),dump(o))
    need(native['status']=='verified_local_original' and digest(rec)==g['predecessorDigest'] and o['scope']==g['scope'] and
        o['order']['id']==q['orderId'] and o['order']['clientId']==q['clientOrderId'] and o['order']['actionHash']==q['actionHash'] and
        o['executed']['unit']==g['unit'] and o['executionOccurrenceId']==g['occurrenceId'] and o['revision']==g['predecessorRevision']==1 and
        o['sourceReportedAtMs']==g['nativeReportedAtMs'],'original binding')
    actual={name:inspect(name,cust,auth,source,g,o) for name in sorted(cust['heads'])}
    need(actual['wrong-scope']['mismatching_fields']==['scope'] and actual['stale-epoch']['mismatching_fields']==['epoch'] and
         actual['wrong-native-head']['mismatching_fields']==['nativeHead'] and actual['bad-predecessor']['mismatching_fields']==['previousDigest'] and
         actual['wrong-key']['mismatching_fields']==['signature'],'expected input intervention not observed')
    before=load(DATA/'cases/before.json');later=load(DATA/'cases/later.json');repeat=load(DATA/'cases/repeat.json')
    need(before['cut']['b']['entries']==[] and later['cut']['b']['entries']==repeat['cut']['b']['entries'][:1] and
         later['deliveries']*2==repeat['deliveries'],'prefix/repeat mismatch')
    v=later['deliveries'][0]['b']; ref=later['cut']['b']['entries'][0]
    need(before['cut']['b']['asKnownAtMs']<ref['observedAtMs']==later['cut']['b']['asKnownAtMs'],'review clocks')
    refusals={}
    for name,case,opts,reason in (
       ('old_signed_empty_cut_for_later_question','before',{'head':cust['heads']['later']},'not_the_enrolled_review_head'),
       ('later_signed_cut_for_earlier_question','later',{'head':cust['heads']['before']},'not_the_enrolled_review_head'),
       ('actual_source_key_as_trusted_custodian','later',{'root':fp(source)},'untrusted_custodian'),
       ('proposal_digest_instead_of_separate_grant','later',{'role':digest(later['deliveries'][0])},'not_enrolled_role')):
        r=cli(case,cust,**opts)
        need(r['status']=='unavailable' and r['reason']==reason and r['sourceReportedReplacement'] is None,name)
        refusals[name]=reason
    need(o['executed']['units']==16 and v['replacementUnits']==15 and actual['fork']['adjudication']=='disputed'
         and actual['repeat']['independently_verified_unique_command_bodies']==1,'clean or control mismatch')
    return {'schema':'og.paper-correction-shadow.signed-source-acceptance/1','custody_manifest_sha256':CUSTODY,'prior_spec_sha256':SPEC,
       'trust_domain':'one local fixture; two distinct signing keys; operator-selected finite per-occurrence inbox',
       'scope':g['scope'],'shadow_enrollment_epoch':g['epoch'],'native_head':g['nativeHead'],'original_occurrence':g['occurrenceId'],
       'original_receipt_digest':digest(rec),'canonical_original_units':o['executed']['units'],
       'previous_shadow_frontier':cust['heads']['before'],'later_shadow_frontier':cust['heads']['later'],
       'new_claim':{'type':'signed_non_economic_absolute_unit_proposal','units':v['replacementUnits'],'unit':v['unit'],
                    'version_step':[v['previousRevision'],v['revision']],'effective_at_ms':v['effectiveAtMs'],
                    'issuer_reported_at_ms':v['reportedAtMs'],'inbox_first_observed_at_ms':ref['observedAtMs'],
                    'signed_envelope_digest':digest(later['deliveries'][0])},'independent_vs_native':actual,'trust_refusals':refusals,
       'unmeasured':['second successor revision 2 to 3','missing-predecessor field or signed zero-unit proposal',
           'surviving re-enrollment or off-host custody','global latest or completeness outside selected finite snapshot',
           'corrected quantity booked, new price/cash, working quantity, settlement, spending authority',
           'physical noninterference independently audited in another lane, not duplicated here']}
if __name__=='__main__':print(json.dumps(read_all(),sort_keys=True,indent=2))
