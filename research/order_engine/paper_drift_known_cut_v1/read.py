"""Opt-in read-only C11 demonstration. Does not publish, record, sign, create orders or set policy."""
from __future__ import annotations
import argparse,datetime as dt,hashlib,json,os,pathlib,re,stat,sys
HERE=pathlib.Path(__file__).resolve().parent;ROOT=HERE.parents[2];DATA=HERE/'fixture'
sys.path.insert(0,str(ROOT/'research/system_one_lab/c11_purpose_drift_view'))
import view as native
BOOK='museum-A'
def canonical(o):return json.dumps(o,ensure_ascii=False,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(b):return hashlib.sha256(b).hexdigest()
class Refused(ValueError):pass
def check(test,code):
    if not test:raise Refused(code)
def unique(pairs):
    out={}
    for name,x in pairs:check(name not in out,'duplicate_json_field');out[name]=x
    return out
def pinned(p,pin):
    check(isinstance(pin,str) and re.fullmatch('[0-9a-f]{64}',pin),'missing_operator_pin')
    with os.fdopen(os.open(p,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK),'rb') as f:
        st=os.fstat(f.fileno());check(stat.S_ISREG(st.st_mode) and 0<st.st_size<=65536,'invalid_input_file')
        raw=f.read(65537)
    check(len(raw)==st.st_size and sha(raw)==pin,'source_bytes_do_not_match_pin')
    return json.loads(raw,object_pairs_hook=unique)
def obj(d,pin):
    check(isinstance(pin,str) and re.fullmatch('[0-9a-f]{64}',pin),'invalid_member_reference')
    return pinned(DATA/d/(pin+'.json'),pin)
def txt_time(s):
    check(isinstance(s,str) and re.fullmatch(r'\d{4}-\d\d-\d\dT\d\d:\d\d:\d\d\.\d{6}\+00:00',s) is not None,'arrival_time_not_observed')
    return dt.datetime.fromisoformat(s)
def cut_inputs(scope,cut,tape_pin,last_when):
    rows=cut['receipts']
    check(cut['schema']=='og.fixture-purpose-inbox/1' and cut['scope']==scope and cut['tape']==tape_pin,'cut_scope_or_tape_mismatch')
    check(type(cut['count']) is int and 1<=cut['count']<=2 and isinstance(rows,list) and len(rows)==cut['count'],'arrival_prefix_not_established')
    prior=None;prev_sha=None;prev_time=None;basis=[];seen=[]
    for n,r in enumerate(rows,1):
        check(set(r)=={'seq','received_at_utc','object_sha256','scope','previous_receipt'} and r['scope']==scope and r['seq']==n and prev_sha==r['previous_receipt'],'bad_local_receipt_chain')
        now=txt_time(r['received_at_utc']);check(prev_time is None or prev_time<=now,'local_receipt_order');prev_time=now
        paper=obj('objects',r['object_sha256'])
        check(set(paper)=={'body','signature'} and isinstance(paper['body'],dict) and native.verify_b64(native.OWNER_PUB,paper['signature'],paper['body']),'not_signed_by_enrolled_fixture_sponsor')
        b=paper['body']
        check(b.get('scope')==scope and native.admits(paper,scope,prior,last_when),'purpose_scope_lineage_or_timing_invalid')
        basis.append(paper);seen.append({'local_receipt_seq':n,'fixture_capture_received_utc':r['received_at_utc'],'envelope_digest':r['object_sha256'],'signed_revision':b['version'],'issuer_recorded_utc':b['recorded_at'],'issuer_effective_from_utc':b['effective_from']})
        prior=b;prev_sha=sha(canonical(r))
    check(cut['tip']==prev_sha,'local_cut_frontier_mismatch')
    return basis,seen
def trim_row(row):return {k:row[k] for k in ('work_id','recorded_at','style_epoch','baseline_body_sha256','original_baseline_native_cusum','active_baseline_native_cusum','active_baseline_alarm')}
def brief(run):
    return {'activity_sha256':run['activity_commitment'],'hours':len(run['trace']),'first_alarm':run['active_alarm_first'],'earlier_epoch_alarms':run['earlier_purpose_epochs_with_unadjudicated_alarm'],'work_18':trim_row(next(x for x in run['trace'] if x['work_id']=='work-18')),'at_final_work':trim_row(run['trace'][-1]),'operator_read':run['operator_read'],'unauthorized':run['unauthorized_activity_finding'],'action':run['action']}
def read(book,which,name,hostpin):
    check(book==BOOK,'scope_not_enrolled') # reject before loading even the registry
    reg=pinned(DATA/'operator/registry.json',hostpin);scope=reg['scope']
    check(reg['schema']=='og.separately-enrolled-purpose-cuts/1' and reg['book']==book,'scope_not_enrolled')
    named=reg['cuts'].get(name);check(named and named['label']==name,'input_cut_not_enrolled')
    check(which in ('recorded','replay','recompute'),'unknown_view')
    if which in ('recorded','replay'):check(name=='old','historical_report_cut_mismatch')
    if which=='recompute':check(name!='old','later_cut_required')
    tape=obj('objects',reg['tape'])
    rows=tape['activity'];check(tape['scope']==scope and len(rows)==21 and len({r['id'] for r in rows})==21 and all(r['scope']==scope for r in rows),'activity_scope_or_count_mismatch')
    act=sha(canonical(rows)); cut=obj('cuts',named['sha256']);basis,seen=cut_inputs(scope,cut,reg['tape'],rows[-1]['recorded_at'])
    meta={'schema':'og.fixture.drift-known-cut/1','scope':scope,'book':book,'input_cut':name,'local_cut_sha256':named['sha256'],'enrolled_activity_sha256':act,'last_activity':rows[-1]['id'],'arrival_basis':seen,'action':'none','authority':'not_inferred','may_act':False,'local_cut_limit':'Finite enrolled source membership only. Local receipt UTC is the replay enrollment, not a claim about real-world knowledge in 2025.'}
    if which=='recorded':
        ref=reg['report']
        check(ref['cut']==name and ref['cut_sha256']==named['sha256'] and ref['tape']==reg['tape'],'prior_report_not_bound')
        stored=obj('objects',ref['fragment'])
        check(stored['activity_sha256']==act and stored['hours']==21 and stored['work_18']['baseline_body_sha256']==sha(canonical(basis[0]['body'])),'prior_report_not_bound')
        return {**meta,'kind':'stored_development_report_fragment','result':stored,'evidence':{'raw_fragment_sha256':ref['fragment'],'prior_file_sha256':ref['prior_artifact'],'location_in_prior_file':ref['prior_selector'],'delivery':'not_established','ran_monitor_now':False}}
    data={**tape,'original_purpose':basis[0],'one_possible_change':basis[1] if len(basis)>1 else None,'casual_note':None}
    run=native.run(data,'signed_change');result=brief(run)
    check(result['activity_sha256']==act and result['action']=='none' and result['unauthorized']=='not_inferred','native_projection_mismatch')
    full_sha=sha(canonical(run))
    if which=='replay':
        check(full_sha==reg['report']['full_native_old_view_digest_in_prior_artifact'],'historical_replay_disagrees_with_record')
    return {**meta,'kind':'replayed_old_enrolled_cut' if which=='replay' else 'reinterpreted_same_activity_prefix_with_later_evidence','result':result,'evidence':{'native_output_sha256':full_sha,'ran_monitor_now':True,'published_or_delivered':False}}
def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--book',required=True);p.add_argument('--view',choices=['recorded','replay','recompute'],required=True);p.add_argument('--cut',required=True)
    a=p.parse_args()
    try:x=read(a.book,a.view,a.cut,os.getenv('OG_C11_FIXTURE_HOST_SHA256'))
    except (Refused,OSError,ValueError,KeyError,TypeError,IndexError) as er:
        print(json.dumps({'status':'unavailable','reason':str(er) if isinstance(er,Refused) else 'input_unavailable','result':None,'action':'none','authority':'not_inferred','may_act':False}));return 2
    print(json.dumps(x,sort_keys=True,ensure_ascii=False));return 0
if __name__=='__main__':sys.exit(main())
