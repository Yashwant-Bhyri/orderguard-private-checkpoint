"""Reproduce the isolated opt-in paper scope: python3 -B campaign.py /path/to/new-destination."""
import sys, os, json, tempfile, subprocess, sqlite3, shutil, hashlib, secrets,time
from pathlib import Path
P=Path(__file__).resolve().parent; ROOT=P.parents[2]; F=json.loads((P.parent/'paper_shared_capacity_eval_v1/fixture.json').read_text())
ENV={k:v for k,v in os.environ.items() if k in ('PATH','TMPDIR','TMP','TEMP','LANG')}
ENV.update(NODE_PATH=str(ROOT.parent/'orderguard/node_modules'),TSX_DISABLE_CACHE='1',NODE_NO_WARNINGS='1')
def put(p,o):p.write_text(json.dumps(o,indent=2,sort_keys=True)+'\n')
def command(*args):return ['node',str(P/'fixture.cjs'),*map(str,args)]
def run(*args):
    s=subprocess.run(command(*args),env=ENV,text=True,capture_output=True)
    if s.returncode:raise RuntimeError(s.stderr)
    return json.loads(s.stdout) if s.stdout.strip() else None
def get(p):return json.loads(p.read_bytes())
def preserve_db(source,to):
    # Only called between exited processes. Never copy a live WAL or silently discard it.
    wal=source.with_name(source.name+'-wal');assert not wal.exists() or wal.stat().st_size==0
    shutil.copyfile(source,to)
def wait(paths,procs):
    stop=time.monotonic()+15
    while not all(p.exists() for p in paths):
        if any(q.poll() is not None for q in procs.values()): raise RuntimeError([(n,q.stderr.read() if q.poll() is not None else 'running') for n,q in procs.items()])
        if time.monotonic()>stop:raise TimeoutError('barrier')
        time.sleep(.008)
def publish(path,data):
    tmp=path.with_suffix('.tmp');put(tmp,data);tmp.replace(path)
def main(out):
    out.mkdir(mode=0o700); reports=out/'returns';reports.mkdir()
    with tempfile.TemporaryDirectory() as tmp:
        tmp=Path(tmp);d=tmp/'isolated';run('create',d)
        def attempt(n,*opt,tag=None):
            r=run('attempt',d,n,*opt);put(reports/((tag or n)+'.json'),r);return r
        for n in ('prior-P','prior-Q'):assert attempt(n)['native_kind']=='inserted'
        # Open result: supply the two real, previously committed seed rows, not an invented balance.
        preserve_db(d/'paper.sqlite',out/'opening.sqlite');opening=run('snapshot',d);put(out/'opening.json',opening)
        assert [p['used_minor'] for p in opening['pools']]==[2000,500]
        bar=tmp/'barrier';bar.mkdir();epoch=secrets.token_hex(16);put(bar/'enrollment.json',{'epoch':epoch,'parties':['red','blue']})
        procs={c:subprocess.Popen(command('attempt',d,'p-'+c,bar),env=ENV,text=True,stdout=subprocess.PIPE,stderr=subprocess.PIPE) for c in ('red','blue')}
        try:
            wait([bar/f'ready-{c}.json' for c in procs],procs)
            ready=[get(bar/f'ready-{c}.json') for c in procs]
            assert all(row['pid']==procs[row['party']].pid and row['fields']['preview']['individually_eligible'] and row['fields']['preview']['parent_used_minor']==2000 for row in ready)
            challenge={'epoch':epoch,'nonce':secrets.token_hex(16)};publish(bar/'challenge.json',challenge)
            wait([bar/f'ack-{c}.json' for c in procs],procs)
            assert all(get(bar/f'ack-{c}.json')=={'epoch':epoch,'nonce':challenge['nonce'],'party':c,'pid':q.pid} for c,q in procs.items())
            assert run('snapshot',d)==opening and all(q.poll() is None for q in procs.values())
            publish(bar/'release.json',challenge)
            actual=[]
            for c,q in procs.items():
                s,e=q.communicate(timeout=15);assert q.returncode==0,e;r=json.loads(s);actual.append(r);put(reports/(r['original']+'.json'),r)
            put(out/'contention.json',{'ready':ready,'both_fresh_challenge_acks_before_release':True,'opening_rows_unchanged_while_blocked':True,'boundary':'before native BEGIN IMMEDIATE, not overlapping SQLite writers'})
        finally:
            for q in procs.values():
                if q.poll() is None:q.kill();q.wait()
        assert sorted(r['native_kind'] for r in actual)==['budget-exceeded','inserted'];winner=next(r for r in actual if r['native_kind']=='inserted')
        actual.append(attempt('q-green'));assert actual[-1]['native_kind']=='inserted'
        before=run('snapshot',d)
        assert attempt(winner['original'],tag='replay')['native_kind']=='replay'
        assert attempt('rollback','-','fault')['native_kind']=='rolled_back_on_fault'
        child=attempt('child-over');assert child['native_kind'] =='child_ceiling_denied',child
        assert attempt('stale')['native_kind']=='ineligible_epoch'
        lose=next(r['original'] for r in actual if r['native_kind']=='budget-exceeded')
        probe=subprocess.run(['node',str(P/'controls.cjs'),str(d),lose],env=ENV,text=True,capture_output=True);assert probe.returncode==0,probe.stderr
        put(out/'boundary-controls.json',json.loads(probe.stdout))
        after=run('snapshot',d);assert before==after
        preserve_db(d/'paper.sqlite',out/'paper.sqlite')
        for name in ('issuer.pem','enrollment.json'):shutil.copyfile(d/name,out/name)
        # No audit sidecar key/private signing materials copied. Native database reconstructable read-only.
        shutil.copytree(d/'requests',out/'requests');put(out/'closing.json',after)
        scopes={n:{**p,'closing_charge':next(x['used_minor'] for x in after['pools'] if x['pool_id']==n)} for n,p in F['pools'].items()}
        obs={'schema':'og.paper-shared-capacity-observation/1','unit':'cents','currency':'USD','day_utc':F['day_utc'],'closed_cohort':True,'no_other_decision_causes':True,'scopes':scopes,
             'decisions':[{'proposal':r['original'],'mandate':r['mandate'],'pool':r['scope']['pool'],'outcome':'paper_charged' if r['native_kind']=='inserted' else 'shared_cap_denial_observed','charged_cents':r['charged_by_this_call_minor']} for r in actual]}
        put(out/'observation.json',obs);print(f"{winner['original']} recorded; sibling refused at the shared cap. {scopes['pool-P']['closing_charge']} of 10000 cents in P; separate Q: 7000 of 8000. No venue or live account.")
        print('winner replay: no new charge; native post-insert exception rolled back; stale epoch refused before native commit; child limit refused with parent room.')
    pins={str(p.relative_to(out)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(out.rglob('*')) if p.is_file()};put(out/'pins.json',pins)
if __name__=='__main__':main(Path(sys.argv[1]))
