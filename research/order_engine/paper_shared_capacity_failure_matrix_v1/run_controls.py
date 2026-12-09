"""Exercise ONLY the core team's disposable, signed native R5 fixture; no other writer or simulator."""
from __future__ import annotations
import hashlib,json,os,selectors,sys,shutil,subprocess,tempfile,time,secrets
from pathlib import Path
from read_cut import cut,bind
from matrix import assess,SPEC_SHA

HERE=Path(__file__).resolve().parent; CORE=HERE.parent/'paper_shared_capacity_v1'; ROOT=HERE.parents[2]
sha=lambda raw:hashlib.sha256(raw).hexdigest()
def run():
    if sys.platform!='darwin':raise RuntimeError('requires OS network/write denial on this measured host')
    pins=lambda:{n:sha((CORE/n).read_bytes()) for n in ('adapter.cjs','fixture.cjs','install.sql')}
    native=lambda:sha((ROOT/'receiver/r5/paper-ledger-store.ts').read_bytes())
    before_code=pins();before_native=native()
    node=shutil.which('node')
    if not node:raise RuntimeError('native runtime unavailable')
    with tempfile.TemporaryDirectory(prefix='og-cap-matrix-') as work:
        w=Path(work).resolve();dbdir=w/'fixture';db=dbdir/'paper.sqlite'
        mods=next(p for p in (ROOT/'node_modules',ROOT.parent/'orderguard/node_modules') if (p/'tsx').is_dir())
        env={'PATH':str(Path(node).parent)+':/usr/bin:/bin','NODE_PATH':str(mods),'TSX_DISABLE_CACHE':'1',
             'HOME':str(w),'TMPDIR':str(w),'PYTHONDONTWRITEBYTECODE':'1'}
        policy=f'(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath "{w}"))'
        prefix=['/usr/bin/sandbox-exec','-p',policy,node,'--no-warnings']
        def call(*args):
            q=subprocess.run(prefix+[str(CORE/'fixture.cjs'),*map(str,args)],env=env,capture_output=True,text=True,timeout=30)
            if q.returncode:raise RuntimeError('native fixture failed: '+q.stderr[-700:])
            return json.loads(q.stdout) if q.stdout.strip() else None
        def attempt(n,fault=False):return call('attempt',dbdir,n,'-',*(['fault'] if fault else []))
        call('create',dbdir)
        for n in ('prior-P','prior-Q'):assert attempt(n)['native_kind']=='inserted'
        cases={};source={}
        def read_scope(child):return cut(db,child)
        def packet(name,details,src):
            raw=json.dumps(src,sort_keys=True,separators=(',',':')).encode();source[name]=src
            cases[name]=dict(details,source_capture_sha256=sha(raw),fresh_scoped_reads=True)
        # All economic changes flow through ONE existing core entry. cap_request intake can persist;
        # it is not the economic row, a child debit, or a reservation.
        before=read_scope('green');v=attempt('rollback',True);after=read_scope('green')
        src={'native_kind':v['native_kind'],'source':v['source'],'eligible_preview':v['preview']['individually_eligible'],
             'before':before,'after':after,'amount':v['charge_minor']}
        marker=v['native_kind']=='rolled_back_on_fault' and v['source']=='fault at native after-insert callback'
        packet('rollback',dict(before=before,after=after,parent_gate_passed=marker,
               fault_boundary='after_order_insert_before_sqlite_commit' if marker else None,
               observed_exception='injected_insertion_audit_failure' if marker else None,
               parent_effect_inside_observed_transaction=marker),src)
        before=read_scope('green')
        stale=json.loads((dbdir/'requests/stale.json').read_bytes())['body'];cur=json.loads((dbdir/'enrollment.json').read_bytes())['body']
        epoch=next(p['epoch'] for p in cur['pools'] if p['pool_id']=='pool-Q')
        v=attempt('stale');after=read_scope('green')
        real=v.get('native_kind');public='stale_parent_epoch' if real=='ineligible_epoch' and v.get('native_commit_called') is False else str(real)
        e1=bind('epoch',stale['epoch']);e2=bind('epoch',epoch)
        packet('stale_epoch',dict(before=before,after=after,supplied_epoch_binding=e1,enrolled_epoch_binding=e2,new_original=True,
            native_return=public),{'actual_public_return':real,'native_commit_called':v.get('native_commit_called'),'before':before,'after':after,
                                  'requested_epoch_digest':e1,'enrolled_epoch_digest':e2,'original_not_previously_submitted_in_campaign':True})
        before=read_scope('red');nonce=secrets.token_hex(16)
        ps=[subprocess.Popen(prefix+[str(HERE/'same_original.cjs'),str(dbdir),nonce],env=env,
                            stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True) for _ in range(2)]
        try:
            ready=[]
            with selectors.DefaultSelector() as sel:
                for x in ps:sel.register(x.stdout,selectors.EVENT_READ,x)
                deadline=time.monotonic()+20
                while len(ready)<2:
                    events=sel.select(max(0,deadline-time.monotonic()))
                    if not events:raise TimeoutError('two workers did not reach actual precommit')
                    for key,_ in events:
                        line=key.fileobj.readline()
                        if not line:raise RuntimeError('worker exited before rendezvous: '+key.data.stderr.read()[-300:])
                        row=json.loads(line);assert row['state']=='at_precommit' and row['nonce']==nonce and row['pid']==key.data.pid
                        ready.append(row);sel.unregister(key.fileobj)
            assert len({x.pid for x in ps})==2 and all(x.poll() is None for x in ps)
            blocked=read_scope('red');assert blocked==before
            for x in ps:x.stdin.write(nonce+'\n');x.stdin.flush()
            outs=[]
            for x in ps:
                s,e=x.communicate(timeout=20)
                if x.returncode:raise RuntimeError('duplicate native call failed: '+e[-350:])
                outs.append(json.loads(s))
        finally:
            for x in ps:
                if x.poll() is None:x.kill();x.wait()
        after=read_scope('red')
        snap=call('snapshot',dbdir)
        matches=[r for r in snap['rows'] if r['original']=='p-red']
        same=len({s['intent'] for s in ready+outs})==1 and len(matches)==1 and matches[0]['intent_hash']==ready[0]['intent']
        ob=bind('observed_order',matches[0]['order_id'],matches[0]['intent_hash']) if same else None
        reps=[{'kind':r['native_kind'],'order_binding':ob} for r in outs]
        conn=[bind('disposable-connection-process',nonce,x.pid) for x in ps]
        packet('concurrent_duplicate',dict(before=before,after=after,both_ready_before_release=True,same_original_and_material=same,
            demand_cents=6000,native_connection_bindings=conn,native_returns=reps),
            {'before':before,'at_barrier':blocked,'after':after,'distinct_live_precommit_processes':len(conn),
             'returned_kinds':[r['kind'] for r in reps],'bound_to_single_physical_original':same,
             'return_reported_delta':[r['charge_minor'] for r in outs],
             'order_binding_from_reopened_physical_row_not_from_receipt':ob})
        before=read_scope('green');other=read_scope('red')
        q=attempt('q-green');after=read_scope('green');other_after=read_scope('red')
        packet('separate_owner',dict(before=before,after=after,other_before=other,other_after=other_after,
              new_original=True,authority_current=q['preview']['individually_eligible'],demand_cents=q['charge_minor'],native_return=q['native_kind']),
              {'native_kind':q['native_kind'],'amount':q['charge_minor'],'before':before,'after':after,'other_before':other,'other_after':other_after,
               'source':q['source'],'signed_fixture_scope_only':True})
        if before_code!=pins() or before_native!=native():raise ValueError('implementation changed during campaign; not comparable')
        return {'schema':'og.paper-pool-failure-observations/1','expectations_sha256':SPEC_SHA,'cases':cases,'source_observations':source,
                'implementation_sha256':before_code,
                'native_sha256':before_native,'network':'OS-denied'}
if __name__=='__main__':print(json.dumps(run(),sort_keys=True,indent=2))
