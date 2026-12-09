"""Independent black-box public-reader process observation on the builder's one retained native run. Never sends."""
from __future__ import annotations
import contextlib,hashlib,json,os,shutil,sqlite3,subprocess,sys,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];PKG=HERE.parent/'paper_corrective_lifecycle_v1';SRC=PKG/'original-v1'
def h(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def j(p):return json.loads(p.read_bytes())
def sql(p):
    assert not any(Path(str(p)+s).exists() for s in ('-wal','-shm','-journal'))
    with contextlib.closing(sqlite3.connect(p.as_uri()+'?mode=ro&immutable=1',uri=True)) as db:
        db.execute('PRAGMA query_only=ON');db.execute('PRAGMA trusted_schema=OFF')
        raw=db.execute('SELECT seq,type,order_id,payload,hash FROM events ORDER BY seq').fetchall()
        return {'order_count':db.execute('SELECT count(*) FROM orders').fetchone()[0],'physical_sha256':h(p),'events':[{'seq':n,'type':t,'order':o,'signed_occurrence':bool(json.loads(payload).get('paperExecutionOriginalV1')),'hash':z} for n,t,o,payload,z in raw]}
def main():
    pinned='e8f73de7fcec8c0bbde9464c5201b29d6ffd3785d2b8db1f84470c8438b9ad96'
    assert h(SRC/'pins.json')==pinned
    assert h(PKG/'read.cjs')=='721285d0e4351f21b74f3769a5e0cea29395b1200a2d4b7dd8890ab086e41ee5'
    assert h(HERE/'expected.md')=='66fd5722f75822b01f9c8e4a1f30b20ebc860b08fa955357d3c9fef0c805d46b'
    pins=j(SRC/'pins.json');files=['paper.sqlite','held-cut.sqlite','legacy.sqlite','after-fault.sqlite','read-original.json','read-held.json','read-approved.json','source-public.pem']
    assert all(h(SRC/f)==pins[f] for f in files+['observed.json'])
    writer=j(SRC/'observed.json');node=shutil.which('node');assert node
    with tempfile.TemporaryDirectory(prefix='og-read-original-') as temp:
        private=Path(temp).resolve()
        for name in files:shutil.copyfile(SRC/name,private/name)
        def read(name):
            env={'NODE_PATH':str(ROOT.parent/'orderguard'/'node_modules'),'TSX_DISABLE_CACHE':'1','PATH':str(Path(node).parent)+':/usr/bin:/bin','TMPDIR':str(private),'HOME':str(private),'LANG':'en_US.UTF-8'}
            # Stage contains no caller reply, expected public answer, writer routine, or signing key.
            # No process can substitute the stored verified-* results from the producer folder.
            rules=f'(version 1)(allow default)(deny network*)(deny file-write*)(deny file-read* (subpath "{SRC}"))(deny file-read* (literal "{PKG}/original.cjs"))'
            proc=subprocess.Popen(['/usr/bin/sandbox-exec','-p',rules,node,str(PKG/'read.cjs'),str(private),name],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env)
            out,err=proc.communicate(timeout=10)
            if proc.returncode:raise RuntimeError(f'actual reader exited {proc.returncode}: '+err.decode(errors="replace")[-300:])
            return proc.pid,json.loads(out)
        before={f:sql(private/f) for f in ['paper.sqlite','held-cut.sqlite','legacy.sqlite','after-fault.sqlite']}
        # Every iteration is a new process; specifically re-read A after inspecting the later B transition.
        reads=[(k,*read(k)) for k in ['original','held','approved','original']];assert len({pid for _,pid,_ in reads})==4
        one,held,approved,again=[x[2] for x in reads]
        assert again==one==writer['rollback_followed_by_same_process_original_retry']['original_receipt']
        assert held==writer['held_before_owner_approval']['read']=={'status':'no_original_observed','receipt':None}
        assert approved==writer['approved']['read']
        assert one['status']==approved['status']=='verified_local_original'
        a,bb=[r['receipt']['body'] for r in [one,approved]]
        assert a['executionOccurrenceId']!=bb['executionOccurrenceId'] and a['executed']['units']==40 and bb['executed']['units']==60
        for r in (one,approved):assert r['receipt']['body']['revision']==1 and r['venueAck'] is r['correction'] is None and r['actionAuthority'] is False
        assert j(private/'read-held.json')['orderId']==bb['order']['id'] and writer['approved']['result']['orderId']==bb['order']['id']
        assert writer['rollback_followed_by_same_process_original_retry']['result']['orderId']==a['order']['id']
        assert before['after-fault.sqlite']['order_count']==0 and not before['after-fault.sqlite']['events']
        assert before['legacy.sqlite']['order_count']==1 and any(x['type']=='filled' for x in before['legacy.sqlite']['events']) and not any(x['signed_occurrence'] for x in before['legacy.sqlite']['events'])
        assert all(sql(private/f)==snap for f,snap in before.items())
        assert all(h(SRC/f)==pins[f] for f in files+['observed.json'])
        def receipt(r):
            s=r['receipt'];body=s['body'];return {'status':r['status'],'local_occurrence_id':body['executionOccurrenceId'],'revision':body['revision'],'order_id':body['order']['id'],'source':body['source'],'executed_local_only':body['executed'],'native_event_seq':body['knownBy']['seq'],'native_event_type':body['knownBy']['eventType'],'event_sha256':s['eventHash'],'signature_text_sha256':hashlib.sha256(s['signature'].encode()).hexdigest(),'venue_ack':r['venueAck'],'correction':r['correction'],'action_authority':r['actionAuthority']}
        return {'schema':'og.independent-original-effect-processes/1','shared_campaign_manifest_sha256':pinned,'reader_script_sha256':h(PKG/'read.cjs'),'source_reader_sha256':h(ROOT/'receiver/core/paper-execution-original.ts'),
            'builder_observed_writer':{'native_decision':writer['rollback_followed_by_same_process_original_retry']['result']['decision'],'native_approval_B':writer['approved']['result']['reason'],'initial_failed_SQL_error':writer['rollback_error'],'original_A_method_replay_same_event':writer['replay_same_event'],'independent_writer_run':False},
            'independently_reran_only_reads':{'native_reader_processes':[{'query':k,'pid':p,'status':r['status']} for k,p,r in reads],'A':receipt(one),'held_B_at_previous_cut':held,'after_approval_B':receipt(approved),'original_A_return_equal_after_fresh_process':True,
            'source_files_bytes_and_native_events_unchanged':True,'after_failed_SQL_native_orders':before['after-fault.sqlite']['order_count'],'after_failed_SQL_native_events':len(before['after-fault.sqlite']['events']),'legacy_fill_in_closed_file':True,'legacy_signed_original_found':False},
            'limits':'One shared synthetic native writer run; independent new reader processes reopened staged copies, not the underlying OS after a power failure. Local simulated originals only; no second proposal, private signing material, venue claim, customer delivery, signed correction or release.'}
if __name__=='__main__':print(json.dumps(main(),indent=2))
