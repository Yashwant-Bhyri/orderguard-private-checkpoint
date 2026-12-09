"""Read-only C11 review with one fixed native fixture and two explicitly staged knowledge inventories."""
from __future__ import annotations
from pathlib import Path
import json,hashlib,os,subprocess,sys
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];PKG=ROOT/'research/system_one_lab/c11_purpose_drift_view'
sys.path.insert(0,str(PKG));import view
def sha(x):return hashlib.sha256(x).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def verify(v,why):
    if not v:raise ValueError(why)
def row(a,id):
    z=next(s for s in a['trace'] if s['work_id']==id)
    return {k:z[k] for k in ('work_id','recorded_at','style_epoch','baseline_body_sha256','original_baseline_native_cusum','active_baseline_native_cusum','active_baseline_alarm')}
def summary(a):
    return {'activity_sha256':a['activity_commitment'],'hours':len(a['trace']),'first_alarm':a['active_alarm_first'],'earlier_epoch_alarms':a['earlier_purpose_epochs_with_unadjudicated_alarm'],'work_18':row(a,'work-18'),'at_final_work':row(a,a['trace'][-1]['work_id']),'operator_read':a['operator_read'],'unauthorized':a['unauthorized_activity_finding'],'action':a['action']}
def command(*args):
    p=subprocess.run([sys.executable,'-B',str(PKG/'view.py'),*args],capture_output=True,timeout=8,env={'PATH':'/usr/bin:/bin','PYTHONDONTWRITEBYTECODE':'1','LANG':'C'});return p.returncode,p.stdout,p.stderr
def main():
    pins={HERE/'expected.md':'80078262fb06d8bd872115aa7c6923f38c60b7ae040c3f17f30b13ca59911e9d',PKG/'paper.json':'acc8a8cf3b655227faf54e8df952ca2dd02326c13d099da43e80f9ef611a7718',PKG/'view.py':'659e62d33eae1bd1c104fb3a200e7d389786ea6d0b60fd046ded4f2f9e96744c',ROOT/'python/orderguard_autonomy/supervise.py':'d2915c39f551bee948394b699a26a0cae7a715790200094e2cd51f4857ad42a6'}
    verify(all(sha(p.read_bytes())==h for p,h in pins.items()),'source pins')
    data=view.source();base=data['original_purpose'];amended=data['one_possible_change'];signed_bytes=canonical(amended)
    verify(view.verify_b64(view.OWNER_PUB,amended['signature'],amended['body']),'existing synthetic fixture signature')
    verify(view.admits(amended,data['scope'],base['body'],data['activity'][17]['recorded_at']),'pre-existing amendment dated before work-18')
    rc,out,_=command('--mode','compare','--full-trace');verify(rc==0,'real CLI');raw=json.loads(out);orig,changed,note=raw['views']
    verify(len({x['activity_commitment'] for x in raw['views']})==1,'activity not identical')
    verify(orig['trace']==note['trace'] and orig['active_alarm_first']=='work-18' and changed['active_alarm_first'] is None,'baseline comparison')
    # Diagnostic inventory: first read can see the first 21 work rows, not the later-received signed document.
    # These are the genuine signed fixture bytes. The observer supplies fixture membership, not a signature or real delivery time.
    rows21=data['activity'][:21]; before=view.run({**data,'activity':rows21,'one_possible_change':None},'signed_change')
    earlier_capture=canonical(before)
    # Ask the *same* function about those exact 21 rows, after the unchanged amendment becomes available.
    retro=view.run({**data,'activity':rows21},'signed_change');current=view.run(data,'signed_change')
    verify(current==changed and before['trace']==orig['trace'][:21] and retro['trace']==changed['trace'][:21],'direct vs native CLI')
    verify(before['activity_commitment']==retro['activity_commitment'] and before['active_alarm_first']=='work-18' and retro['active_alarm_first'] is None,'distinguishable histories')
    verify(earlier_capture==canonical(before) and canonical(amended)==signed_bytes,'old input changed')
    verify(all(x['action']=='none' and x['unauthorized_activity_finding']=='not_inferred' for x in (*raw['views'],before,retro,current)),'not authorization')
    # Distinct diagnostic: declaring a new publication of a corrected observation is NOT part of the native input contract.
    correction={**data['activity'][17],'recorded_at':'2025-03-15T12:00:00Z','work_code':'condition_log'}
    verify(correction['work_code']!=data['activity'][17]['work_code'],'actual quantity/class change')
    try:
        view.run({**data,'activity':[*data['activity'],correction]},'signed_change')
        raise AssertionError('unexpected native correction support')
    except ValueError as exc:
        rejected=str(exc)
    verify(rejected=='unexpected scope, activity identity, sequence, catalogue or duration','correction contract')
    err,_,text=command('--mode','signed_change','--known-through','21')
    verify(err==2 and b'unrecognized arguments: --known-through 21' in text,'archival cut API changed')
    return {'schema':'og.c11-known-cut-gap/1','scope':data['scope'],'activity_source_sha256':pins[PKG/'paper.json'],'native_monitor_sha256':pins[ROOT/'python/orderguard_autonomy/supervise.py'],'signed_amendment':{'canonical_signature_envelope_sha256':sha(signed_bytes),'scope':amended['body']['scope'],'issuer_recorded_at':amended['body']['recorded_at'],'effective_from':amended['body']['effective_from'],'target':amended['body']['target']},
    'actual_pinned_cli':{'original_only':summary(orig),'signed_change':summary(changed),'casual_note':summary(note)},
    'controlled_same_21_work_rows':{'assumption':'First operator sees the signed amendment only after the 21st activity. This counterfactual source-membership schedule is supplied by the observer, not part of native evidence.',
      'before_read_no_amendment':summary(before),'captured_original_past_read_sha256':sha(earlier_capture),
      'retrospective_21_with_exact_same_signed_amendment':summary(retro),'current_24_with_exact_same_signed_amendment':summary(current),
      'exact_prior_21_activities_equal':True,'local_amendment_first_seen_field_or_durable_prior_report_provided_by_cli':False},
    'unsupported_controls':{'explicit_known_cut_cli_exit':err,'known_cut_cli_error':'unrecognized arguments: --known-through 21','same_id_late_reclassified_activity':rejected},
    'next_seam':'Store immutable activity/source and signed-purpose revisions with host-observed sequence and scoped pinned source membership. Reference exact baseline, source cut and behavior commitment in each emitted review receipt. Ask then-reported vs as-recomputed separately; changes queue review, never impose an automatic blanket hold.',
    'limits':'Open paper fixture and unmodified native DriftMonitor; source visibility diagnostic uses two explicit in-memory input inventories, not a real sponsor delivery or a production flaw. No action, trade, authority finding, calibrated false-alarm estimate, or owner-delivery claim.'}
if __name__=='__main__':print(json.dumps(main(),indent=2,ensure_ascii=False))
