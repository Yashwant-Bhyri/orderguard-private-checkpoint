"""Isolated native paper restoration drill. Refuses to reuse any output."""
import hashlib,json,os,shutil,subprocess,sys,tempfile,uuid
from pathlib import Path
here=Path(__file__).resolve().parent
root=here.parents[2]; guard=here.parent/'w1_native_restore_frontier'/'guard.mjs'
sentinel=here.parent/'w1_native_s0_evidence_reader'/'frozen'/'scope-b.closed.sqlite'
sha=lambda p:hashlib.sha256(p.read_bytes()).hexdigest()
dump=lambda v:json.dumps(v,indent=2)+'\n'
def run(out):
    work=out/'native'; work.mkdir(); (work/'tmp').mkdir()
    custody=out/'custody';custody.mkdir()
    untouched=sha(sentinel)
    assert untouched=='bcdb70c1e170c5a387f191af9ea74b9c847364a80941383ac3f7dd2a2046a20b'
    ident='restore-test/single-paper-book/'+str(uuid.uuid4())
    env={'HOME':str(work),'TMPDIR':str(work/'tmp'),'PATH':os.environ['PATH'],'NODE_PATH':str(root.parent/'orderguard'/'node_modules'),'TSX_DISABLE_CACHE':'1'}
    node=shutil.which('node')
    def invoke(args,allowed_write,expected=0):
        # Writer is unable to write the receipt or any pre-existing project ledger.
        writes=('(allow file-write* (subpath '+json.dumps(str(allowed_write))+'))') if allowed_write else ''
        prof='(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (literal "/dev/null"))'+writes
        p=subprocess.run(['/usr/bin/sandbox-exec','-p',prof,node,'--disable-warning=ExperimentalWarning',*map(str,args)],env=env,cwd=here,timeout=20,capture_output=True,text=True)
        if p.returncode!=expected: raise RuntimeError(f'expected {expected}, got {p.returncode}: {p.stderr[:1200]} {p.stdout[:1200]}')
        return json.loads(p.stdout)
    do=lambda mode:invoke([here/'native.cjs',mode,work,ident],work)
    old=do('seed'); b1=do('backup-old')
    ob=work/'before.sqlite'; orig=sha(ob); assert old['head']==b1['head']
    new=do('advance')
    assert new['reply']=={'revoked':True,'seq':2} and old['head']['seq']==1 and not old['revoked']
    # Record writer's local committed-return frontier BEFORE making the candidate new backup. Not a venue receipt.
    pin={'format':'orderguard/synthetic-native-observation-frontier.v1','scope':ident,
         'kind':'parent-captured local native paper-return and verified head only','heads':[old['head'],new['head']]}
    f=custody/'acknowledged-frontier.json';f.write_text(dump(pin));f.chmod(0o400); digest=sha(f)
    b2=do('backup-new'); assert b2['head']==new['head']
    full=work/'after.sqlite'; assert not any(Path(str(p)+suffix).exists() for p in [full,ob] for suffix in ['-wal','-shm','-journal'])
    # Pin source bytes only after both intentional writer transitions have finished. The restore is read-only.
    final_source=sha(work/'source.sqlite')
    read=lambda p,rc:invoke([guard,p,f,digest],None,rc)
    rs=[(read(ob,2),read(full,0)) for _ in range(2)]
    assert rs[0]==rs[1]; stale,latest=rs[0]
    for r in [stale,latest]:
        assert r['verify']['ok'] and r['scope']==ident and r['expected_head']==new['head']
    assert stale['result']=='INTACT_BUT_STALE' and not stale['verify']['revoked'] and not stale['coveredPin']
    assert latest['result']=='MATCHES_PINNED_FRONTIER' and latest['verify']['revoked'] and latest['coveredPin']
    assert len({x['pid'] for x in [old,b1,new,b2]})==4
    assert final_source==sha(work/'source.sqlite') and sha(ob)==orig and untouched==sha(sentinel) and sha(f)==digest
    evidence={'protocol':'closed-native-physical-restore-pair/1','binding':ident,'captured':{'seed':old,'advance':new},'checkpoint_sha256':digest,'backups':[b1,b2],'old':stale,'new':latest,'two_fresh_verifier_rounds_identical':True,'source_post_advance_sha256_before_and_after_read':final_source,'untouched_book_b_sha256_before_and_after':untouched,'old_backup_sha256_before_and_after':orig,'writer_fs':'only disposable native/ allowed; custody and existing database writes denied','network':'denied for all Node children','production_completeness':'NOT_ESTABLISHED'}
    (out/'result.json').write_text(dump(evidence))
    print(dump({'old':stale['result'],'new':latest['result'],'old_physically_intact':stale['verify']['ok'],'new_physically_intact':latest['verify']['ok'],'source_unchanged_during_restore':True,'unrelated_fixture_unchanged':True,'checkpoint_sha256':digest}))
if __name__=='__main__':
    if len(sys.argv)>2: raise SystemExit('run.py [new-child-directory]')
    if len(sys.argv)==2:
        out=(here/sys.argv[1]).resolve()
        if out.parent!=here:raise SystemExit('only a new direct child directory is permitted')
        out.mkdir(mode=0o700,exist_ok=False);run(out)
    else:
        with tempfile.TemporaryDirectory(prefix='tmp-restore-',dir=here) as tmp:run(Path(tmp).resolve())
