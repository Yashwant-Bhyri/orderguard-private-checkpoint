"""Independent read-only consistency audit of ONE supervised process campaign. Never imports the writer."""
from __future__ import annotations
import ast,datetime as dt,hashlib,json,pathlib
P=pathlib.Path;HERE=P(__file__).resolve().parent;SRC=HERE.parent/'paper_due_durable_catchup_v1';IN=SRC/'observed'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
def req(a,n):
    if not a:raise ValueError(n)
def when(s):return dt.datetime.fromisoformat(s.replace('Z','+00:00'))
def main():
    files={HERE/'expected.md':'0dee4a16d90795a5f75d3b502f82128ceda2b3e670d9d724399c6297e4acd6c9',
         IN/'capture.json':'9e617b672c15cc69a96a221fbc801ac636699ce54c11643aa93783ecfcb104cc',
         SRC/'campaign.py':'ff4c529f69d654f5e3817d6a4970ed70f9985bd2559ce965d6dfe3a4ddc2f4a3',
         SRC/'runner.py':'77ae1be8ae2321f8f2c3572264e4961300faa04a47e1a1bc87335af779b9e1ff'}
    req(all(sha(p)==h for p,h in files.items()),'frozen campaign differs')
    x=json.loads((IN/'capture.json').read_bytes()); k=x['terminated_and_reaped_worker'];calls=x['runs'];cuts=x['cuts']
    # Preserve and distinguish what the public capture actually says from a current Mac process lookup:
    # PIDs can have been reused; do not query or send signals to any process.
    active=calls['live_before_due'];first=calls['first_restart'];before_ack=calls['restart_before_ack'];last=calls['restart_after_ack']
    req(k['method']=='SIGKILL' and k['wait_returncode']==-9 and k['pid']==active['pid'],'writer death evidence')
    req(active['ok'] and active['state']=='not_due' and active['new_occurrences']==0 and not active['pending_ids'],'not due before stop')
    pids=[calls[s]['pid'] for s in ('provision','live_before_due','first_restart','restart_before_ack','first_local_ack','repeat_same_ack','restart_after_ack')]
    req(len(set(pids))==len(pids) and min(pids)>0,'successful process IDs not distinct')
    # Verify the controller code does not calculate the signal's result from a requested termination.
    code=(SRC/'campaign.py').read_text();ast.parse(code)
    statements=['runs["live_before_due"]=json.loads(live.stdout.readline())','and live.poll() is None','cut("before_shutdown")','os.kill(live.pid,signal.SIGKILL)','rc=live.wait(timeout=12);assert rc==-signal.SIGKILL','start_gap=time.monotonic_ns()','cut("while_down")','stopped_ns=time.monotonic_ns()-start_gap','recovered=cmd("first_restart","startup")']
    indices=[code.index(s) for s in statements];req(indices==sorted(indices),'capture source does not retain declared wait/clock ordering')
    for name,s in cuts.items():
        req(sha(IN/(name+'.sqlite'))==s['file_sha256'],'physical cut changed: '+name)
    req((IN/'before_shutdown.sqlite').read_bytes()==(IN/'while_down.sqlite').read_bytes(),'state changed over the known gap')
    req(cuts['while_down']['occurrence_count']==0 and cuts['while_down']['history'][0]['kind']=='enrolled','down cut not enrollment-only')
    due=when(first['eligible_at']);first_seen=when(first['observed_at']);gap_dates=[when(t) for t in k['synthetic_clock_updates_while_no_runner']]
    req(when(active['observed_at'])<due<gap_dates[0]<=gap_dates[-1]==first_seen,'clock facts')
    req(first['new_occurrences']==1 and before_ack['new_occurrences']==0 and first['pending_ids']==before_ack['pending_ids'] and len(first['pending_ids'])==1,'same pending occurrence')
    oid=first['pending_ids'][0]; ident=cuts['caught_unacked']['history'][-1]
    req(ident['occurrence_id']==oid and ident['observed_at']==ident['recorded_at']==first['observed_at'] and ident['kind']=='identified','recorded later, not backdated')
    first_ack=calls['first_local_ack'];second_ack=calls['repeat_same_ack']
    req(first_ack['new_ack'] and not second_ack['new_ack'] and first_ack['ack_seq']==second_ack['ack_seq']==last['ack_seq'] and first_ack['occurrence_id']==second_ack['occurrence_id']==oid,'ack binding')
    req(last['new_occurrences']==0 and not last['pending_ids'] and last['state']=='already_acknowledged','offering suppression')
    req(all(not calls[n]['ok'] for n in ('wrong_scope_ack','wrong_generation_ack','wrong_occurrence_ack')),'wrong ack material')
    req(sha(IN/'accountability.json')==x['source_sha256']==sha(HERE.parent/'paper_due_after_receiver_gap_v1'/'before.accountability.json'),'actual duty material changed')
    # An attention alarm has eligibility but NO expiry or downstream delivery in this exact runner.
    script=(SRC/'runner.py').read_text()
    req('if now>=eligible and stored is None:' in script and 'expires_at' not in script and 'UPDATE attention SET ack_seq=' in script,'runner scope changed')
    return {'schema':'og.paper-c09-single-campaign-process-observation/1','producer_capture_sha256':sha(IN/'capture.json'),
            'producer_os_observation_not_independent_live_observation':{'watch_pid':k['pid'],'direct_controller_wait_returncode':k['wait_returncode'],'fresh_successful_actor_pids':pids,
                'measured_real_interval_after_reap_before_restart_ns':k['measured_real_runner_absence_ns_before_restart'],'boundary':'Controller reaped its own one linked watcher after a successful pre-due scan. No independent live observer or system-wide process census; stopped time is not a day of real elapsed time.'},
            'independently_crosschecked_persisted_boundaries':{'old_and_down_db_byte_identical':True,'hash':sha(IN/'while_down.sqlite'),'effective_eligibility':first['eligible_at'],'when_local_occurrence_first_known':first['observed_at'],'synthetic_delay_hours':(first_seen-due).total_seconds()/3600,'id':oid,'duty':'B1','same_pending_id_before_ack':True,'reoffered_after_local_ack':False,'business_duty_material_unchanged':True},
            'not_represented':['No scan at the exact deadline, autonomous scheduler wake, elapsed production downtime, expiry threshold or missed trading opportunity is represented.','An inbox acknowledgment is not evidence of B1 performance, delivery to an owner, settlement or venue state.','It is one single-owner, one-shot paper review; absence of a local occurrence at an earlier cut is not proof no outside notice or event existed.']}
if __name__=='__main__':print(json.dumps(main(),indent=2))
