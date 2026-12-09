import copy,json,subprocess,sys,tempfile
from pathlib import Path
from view import HERE,read,PIN,card
reg,obs=read(HERE/'enrollment.json',HERE/'observations.json',PIN);stream=reg['domains']['shared']['stream'];B='independent'
root=Path(tempfile.gettempdir())
def invoke(name,arg=None,rc=0):
    c=[sys.executable,'-B',str(HERE/'view.py'),'--scope',name,'--json']
    if arg:c.extend(['--observations',str(arg)])
    if Path('/usr/bin/sandbox-exec').is_file():c=['/usr/bin/sandbox-exec','-p','(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))',*c]
    p=subprocess.run(c,capture_output=True,text=True,timeout=10)
    assert p.returncode==rc,(p.stdout,p.stderr)
    return json.loads(p.stdout)
same=invoke('shared');other=invoke(B)
assert same==json.loads((HERE/'shared.json').read_bytes()) and other==json.loads((HERE/'independent.json').read_bytes())
assert same['pending_reserved_major_USD']==90 and other['pending_reserved_major_USD']==25
assert [x['id'][1] for x in same['retained_working_originals']]==['O1','O2']
assert same['retained_working_originals'][0]['id'][0]!=other['retained_working_originals'][0]['id'][0]
assert same['retained_working_originals'][0]['unknown_ack'] and same['retained_working_originals'][0]['native_reserved_major_USD']==50
assert same['deduplicated_observations']==2 and same['unique_native_events']==6
w=same['scenario_only'];assert w['shared_committed_plus_one']=={'amber':100,'blue':100} and w['shared_committed_plus_all']==110
assert same['native_pending_position_bounds_by_symbol_in_shares']=={'SYN':[0.0,90.0]}
def recalc(name,edit,expected_ok,reason=None):
    v=copy.deepcopy(obs);edit(v);f.write_text(json.dumps(v));got=invoke('shared',f,0 if expected_ok else 2)
    assert invoke(B,f)==other
    if not expected_ok:assert got['pending_reserved_major_USD'] is None and got['reason']==reason,got
    return got['pending_reserved_major_USD'] if expected_ok else got['reason']
with tempfile.TemporaryDirectory() as d:
    f=Path(d)/'obs.json';T=lambda x:x['streams'][stream];out={}
    out['no_redeliveries']=recalc('without duplicates',lambda x:T(x).update(deliveries=T(x)['deliveries'][:6]),True)
    assert out['no_redeliveries']==90
    out['conflicting_redelivery']=recalc('conflict',lambda x:T(x)['deliveries'][-1]['event'].update(to='acknowledged'),False,'CONFLICTING_REDELIVERY')
    out['missing_one_enrolled_event']=recalc('missing',lambda x:T(x).update(deliveries=[r for r in T(x)['deliveries'] if r['seq']!=4]),False,'PINNED_STREAM_FRONTIER_INCOMPLETE_OR_CHANGED')
    out['other_currency']=recalc('currency',lambda x:T(x).update(currency='HKD'),False,'CURRENCY_MISMATCH')
    out['daily_flow_not_open_snapshot']=recalc('period',lambda x:T(x).update(period='daily_turnover'),False,'PERIOD_OR_MEASURE_MISMATCH')
    out['unmapped_stream_claiming_scope']=recalc('scope',lambda x:x['streams'].update({'unbound':copy.deepcopy(T(x))}),False,'UNENROLLED_OR_MISSING_DOMAIN_STREAM')
reg2=copy.deepcopy(reg);reg2['domains']['shared']['members'].pop()
assert card(reg2,obs,'shared')['reason']=='RESERVATION_OR_SCOPE_MAPPING_INCOMPLETE' and card(reg2,obs,B)['pending_reserved_major_USD']==25
reg2=copy.deepcopy(reg);reg2['domains']['shared']['declared_roster_complete']=False
assert card(reg2,obs,'shared')['reason']=='SCOPE_MEMBERSHIP_UNPROVED'
out['omitted_active_member']='RESERVATION_OR_SCOPE_MAPPING_INCOMPLETE';out['uncertified_roster']='SCOPE_MEMBERSHIP_UNPROVED'
print(json.dumps({'result':'PASSED','normal_pending_USD':same['pending_reserved_major_USD'],'same_local_id_other_book_USD':25,'no_action':True,'controls':out},indent=2))
