"""Fresh local SQLite only; never runs the R5 server, bridge, gateway, or live adapter."""
import argparse, hashlib, json, os, select, shutil, signal, sqlite3, subprocess, sys, tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
NODE=Path(shutil.which('node')).resolve()
ORACLE='11dcdec28af6d8ba10f90ba0c7389e0cdc6825e8a06f9e0f5683fa521a306a01'
def eq(a,b,where):
    if a!=b: raise AssertionError(f'{where}: got {a!r} wanted {b!r}')
def build(entry,out,dep,env):
    b=dep/'esbuild/bin/esbuild'
    subprocess.run([str(b),str(entry),'--bundle','--format=esm','--platform=node','--target=node22','--external:@simplewebauthn/server',f'--outfile={out}'],capture_output=True,text=True,check=True,env=env)
def disk(db):
    with sqlite3.connect(db.resolve().as_uri()+'?mode=ro',uri=True) as d:
        d.execute('BEGIN')
        return [d.execute('select count(*) from orders').fetchone()[0],d.execute('select count(*) from events').fetchone()[0],
                d.execute('select coalesce(sum(notional_cents),0) from orders').fetchone()[0],d.execute('pragma integrity_check').fetchone()[0]]
def go(dep):
    eq(hashlib.sha256((HERE/'EXPECTATIONS.md').read_bytes()).hexdigest(),ORACLE,'frozen oracle')
    env={'PATH':str(NODE.parent)+':/usr/bin:/bin','LANG':'C','TZ':'UTC'}
    with tempfile.TemporaryDirectory() as td:
        top=Path(td).resolve();(top/'node_modules').symlink_to(dep,target_is_directory=True)
        env.update({'HOME':str(top),'TMPDIR':str(top)})
        build(HERE/'worker.mjs',top/'worker.mjs',dep,env)
        build(ROOT/'receiver/test/ledger.test.ts',top/'ledger.test.mjs',dep,env)
        node=[str(NODE),'--no-warnings','--permission',f'--allow-fs-read={dep}',f'--allow-fs-read={top}',f'--allow-fs-write={top}']
        test_cmd=node+['--test-reporter=tap','--test-name-pattern=idempotency and the daily budget survive|a transaction that fails halfway',str(top/'ledger.test.mjs')]
        t=subprocess.run(test_cmd,cwd=top,env=env,text=True,capture_output=True,timeout=15)
        if t.returncode: raise RuntimeError(t.stdout+t.stderr)
        if '# pass 2' not in t.stdout: raise RuntimeError(t.stdout)
        out={'oracle_sha256':ORACLE,'native_core_sha256':hashlib.sha256((ROOT/'receiver/core/receiver-core.ts').read_bytes()).hexdigest(),
             'runtime':subprocess.check_output([str(NODE),'--version'],env=env,text=True).strip(),'public_regression':t.stdout.strip(),'trial':[]}
        for mode in ('pre','post'):
            db=top/(mode+'.sqlite')
            def run(action):
                c=subprocess.run(node+[str(top/'worker.mjs'),action,str(db)],cwd=top,env=env,text=True,capture_output=True,timeout=10)
                if c.returncode: raise RuntimeError(c.stderr+c.stdout)
                return json.loads(c.stdout)
            def check_state(x,n):
                eq([x['hashVerified'],x['n'],x['ev'],x['used']],[True,n,n,n*250],'native persisted state')
            check_state(run('init'),0)
            q=subprocess.Popen(node+[str(top/'worker.mjs'),mode,str(db)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,cwd=top,env=env,text=True)
            try:
                if not select.select([q.stdout],[],[],10)[0]: raise RuntimeError('no commit marker')
                line=q.stdout.readline()
                if not line: raise RuntimeError(q.stderr.read(2000))
                marker=json.loads(line)
                eq([marker['mode'],marker['pid'],marker['inTx']],[mode,q.pid,mode=='pre'],'specific boundary')
                eq(marker['rows'],[{'client_order_id':'test-fill','quantity':10,'notional_cents':25000,'status':'filled'}],'writer row')
                eq(marker['ev'],[{'type':'filled'}],'writer event')
                n=int(mode=='post');expected=[n,n,n*25000,'ok']
                eq(disk(db),expected,'independent reader before kill')
                q.kill();q.wait(timeout=5);eq(q.returncode,-signal.SIGKILL,'real SIGKILL')
            finally:
                if q.poll() is None: q.kill();q.wait()
                q.stdout.close();q.stderr.close()
            eq(disk(db),expected,'independent reader after kill')
            check_state(run('check'),n)
            result=[]
            for i in range(2):
                x=run('retry');check_state(x,1)
                replay=(mode=='post' or i==1)
                eq([x['d']['decision'],x['d']['ledgerEffect'],x['d'].get('replay',False)],['filled',not replay,replay],'retry')
                result.append({k:x['d'].get(k,False) for k in ('decision','ledgerEffect','replay','orderId')})
            eq(result[0]['orderId'],result[1]['orderId'],'retry identity')
            x=run('changed');eq(x['d']['reason'],'idempotency_conflict','changed payload');check_state(x,1)
            out['trial'].append({'boundary':mode,'signal_returncode':q.returncode,'writer_in_transaction':marker['inTx'],
                'pre_and_post_death_disk':expected,'retry':result,'changed_payload':x['d']['reason'],'final_events':x['ev'],'final_usd':x['used']})
        print(json.dumps(out,indent=2))
if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('--node-modules',type=Path,required=True);go(ap.parse_args().node_modules.resolve(strict=True))
