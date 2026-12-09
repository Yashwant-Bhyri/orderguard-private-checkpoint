"""Offline no-write/no-network tests of all three actual CLI reads and their evidence boundaries."""
import hashlib,json,os,pathlib,subprocess,sys
P=pathlib.Path; H=P(__file__).resolve().parent;ROOT=H.parents[2];FIX=H/'fixture'
sha=lambda b:hashlib.sha256(b).hexdigest()
PIN='37622de462ab63b12257990403d3d47736afad12b090704b22889f5a8efa02f9'
def main():
    reg=json.loads((FIX/'operator/registry.json').read_bytes())
    def obj(d,ref):return FIX/d/(ref+'.json')
    old,new=[json.loads(obj('cuts',reg['cuts'][n]['sha256']).read_bytes()) for n in ('old','later')]
    archive=obj('objects',reg['report']['fragment']);later_doc=obj('objects',new['receipts'][-1]['object_sha256'])
    known=ROOT/'research/system_one_lab/c11_purpose_drift_view/paper.json';prior=H.parent/'paper_drift_after_revision_observation_v1/witness.json'
    def call(view,cut,book='museum-A',pin=PIN,denied=()):
        env={'PATH':'/usr/bin:/bin','LANG':'C','PYTHONDONTWRITEBYTECODE':'1'}
        if pin:env['OG_C11_FIXTURE_HOST_SHA256']=pin
        rules='(version 1)(allow default)(deny network*)(deny file-write*)'
        for path in (*denied,known,prior):rules+='(deny file-read* (subpath '+json.dumps(str(path))+'))'
        ret=subprocess.run(['/usr/bin/sandbox-exec','-p',rules,sys.executable,'-B',str(H/'read.py'),'--view',view,'--cut',cut,'--book',book],capture_output=True,env=env,timeout=10)
        assert ret.returncode in (0,2) and ret.stdout, 'reader did not return structured result'
        return ret.returncode,json.loads(ret.stdout)
    a,recorded=call('recorded','old',denied=[later_doc,obj('cuts',reg['cuts']['later']['sha256'])])
    b,replay=call('replay','old',denied=[archive,later_doc,obj('cuts',reg['cuts']['later']['sha256'])])
    c,newer=call('recompute','later',denied=[archive])
    assert (a,b,c)==(0,0,0) and recorded['result']==replay['result']==json.loads(archive.read_bytes())
    assert recorded['result']['first_alarm']=='work-18' and newer['result']['first_alarm'] is None
    assert replay['evidence']['native_output_sha256']==reg['report']['full_native_old_view_digest_in_prior_artifact']
    assert len({r['enrolled_activity_sha256'] for r in (recorded,replay,newer)})==1
    assert all(r['result']['work_18']['work_id']=='work-18' and not r['may_act'] and r['action']=='none' for r in (recorded,replay,newer))
    assert len(newer['arrival_basis'])==2 and len(recorded['arrival_basis'])==len(replay['arrival_basis'])==1
    # Verify that the old archived fragment is an actual byte slice of an earlier independently captured artifact.
    assert sha(prior.read_bytes())==reg['report']['prior_artifact'] and archive.read_bytes() in prior.read_bytes()
    failures={}
    for name,args,kw,err in [
         ('foreign_scope_before_open',('recompute','later'),dict(book='museum-B',denied=[FIX]),'scope_not_enrolled'),
         ('record_at_wrong_cut',('recorded','later'),{},'historical_report_cut_mismatch'),
         ('not_an_enrolled_cut',('recompute','unbounded'),{},'input_cut_not_enrolled'),
         ('missing_local_arrival',('recompute','missing-arrival'),{},'arrival_prefix_not_established'),
         ('unsigned_transcript_marker',('recompute','transcript-claim'),{},'not_signed_by_enrolled_fixture_sponsor'),
         ('missing_host_trust',('replay','old'),dict(pin=None),'missing_operator_pin'),
         ('incorrect_host_trust',('replay','old'),dict(pin='0'*64),'source_bytes_do_not_match_pin'),
         ('archived_result_unavailable_no_fallback',('recorded','old'),dict(denied=[archive]),'input_unavailable'),
         ('later_signed_artifact_unavailable_no_fallback',('recompute','later'),dict(denied=[later_doc]),'input_unavailable')]:
        rc,out=call(*args,**kw);assert (rc,out['reason'],out['result'],out['may_act'])==(2,err,None,False),name
        failures[name]=out['reason']
    return {'schema':'og.fixture.known-cut-acceptance/1','host_pin':PIN,'recorded':recorded,'old_replay':replay,'later_recompute':newer,'refusals':failures,
      'physical_data_bounds':'Every child denied full paper source with future material and full prior mixed-cut acceptance artifact. Old reads additionally denied the amendment object and later-cut manifest. Recorded read requires actual archived fragment; old replay succeeds without that fragment. Recompute succeeds without archive.',
      'not_established':'The historic fragment was captured in an earlier development rehearsal. This fixture binds its basis later by matching exact data/membership/results; the scope-and-time receipt files do not prove a contemporaneous 2025 desk receipt. No separately signed second book, actual publication, immutable ingestion service, before/after production equivalence, trading permission or authorization claim.'}
if __name__=='__main__':print(json.dumps(main(),indent=2))
