import hashlib,json,subprocess,sys
from pathlib import Path
here=Path(__file__).resolve().parent;l=here.parent/'w1_paper_order_lifecycle'/'fixture'
sources=[l/'held.sqlite',l/'tape'/'events.jsonl',l/'tape'/'scope.json',here.parent/'c12_pending_exposure_view'/'observations.json']
def hashes():return [hashlib.sha256(p.read_bytes()).hexdigest() for p in sources]
def cli(case,miss=False):
    cmd=[sys.executable,'-B',str(here/'readback.py'),'--case',case,'--json']
    if miss:cmd+=['--expected-incarnation','sim-order/2']
    if Path('/usr/bin/sandbox-exec').exists():cmd=['/usr/bin/sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))',*cmd]
    p=subprocess.run(cmd,capture_output=True,text=True,timeout=15)
    assert p.returncode==(2 if miss else 0),(p.stdout,p.stderr)
    return json.loads(p.stdout)
saved=hashes();out={}
for case,expected in [('partial',(39,None,1)),('cancel-confirmed',(39,1,0)),('corrected',(38,1,1)),('conflict',(None,1,None))]:
    r=cli(case);s=r['sidecar_observation'];n=r['native_local_owner'];f=r['separate_c12_owner'];j=r['join']
    assert (s['executed_units'],s['cancelled_units'],s['unclassified_units'])==expected and s['venue_executed_units'] is None
    assert n['owner_reported_held_USD_cents']==40000 and n['status']=='held' and n['owner_event_head']['seq']==1 and n['actual_original_acknowledgement'] is None
    assert f['reported_reserved_USD_major']==40 and f['remaining_order_units']==40 and f['original_key']!=n['client_key'] and f['order'][1]!=n['order_id']
    assert j['status']=='NO_OWNER_BACKED_RESERVATION_EFFECT_BINDING' and all(j[k] is None for k in ['amount_releasable_USD_cents','shared_cap_headroom_USD_cents','applied_reservation_effect']) and j['may_admit_new_exposure'] is False
    if case=='corrected':assert r==json.loads((here/'corrected.json').read_bytes())
    out[case]={'application':s['state'],'executed_cancelled_unclassified':list(expected),'native_held_cents':n['owner_reported_held_USD_cents'],'free_to_spend':None}
wrong=cli('corrected',True);assert wrong['sidecar_display_binding']=='SIDECAR_REQUESTED_INCARNATION_MISMATCH' and wrong['sidecar_observation'] is None
assert wrong['native_local_owner']['owner_reported_held_USD_cents']==40000 and wrong['join']['shared_cap_headroom_USD_cents'] is None and hashes()==saved
print(json.dumps({'checks':out,'wrong_generation':wrong['sidecar_display_binding'],'native_snapshot_sidecar_and_c12_bytes_unchanged':True},indent=2))
