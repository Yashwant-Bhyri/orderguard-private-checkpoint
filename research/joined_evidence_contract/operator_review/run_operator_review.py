"""Reproduce #11 producer→full-source reader→operator transcript in local denied-network paper experiment."""
import argparse,hashlib,json,os,subprocess,sys,tempfile
from pathlib import Path
import transcript as t
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
import run_handoff as joined
HERE=Path(__file__).resolve().parent
def require(x):
    if not x:raise RuntimeError('operator verification did not pass')
def run(repo):
    require(sys.platform=='darwin')
    with tempfile.TemporaryDirectory() as tmp:
        d=Path(tmp).resolve()
        env={'HOME':str(d),'TMPDIR':str(d),'PATH':os.defpath,'PYTHONDONTWRITEBYTECODE':'1'}
        def proc(args):
            return subprocess.run(joined.RUN+args,cwd=d,env=env,capture_output=True,check=False,timeout=40)
        got=proc(['/usr/bin/git','-C',str(repo),'rev-parse','HEAD'])
        require(got.returncode==0 and got.stdout==joined.MEMORY_PIN.encode()+b'\n')
        dirty=proc(['/usr/bin/git','-C',str(repo),'status','--porcelain','--untracked-files=all','--','python','research/memory_architecture'])
        require(dirty.returncode==0 and not dirty.stdout)
        def produce(name,mode):
            r=proc([sys.executable,'-B',str(HERE.parent/'test_memory_export.py'),'--repo',str(repo),'--phase',name,mode])
            require(r.returncode==0);return r.stdout
        def show(through,extra=(),want=0):
            r=proc([sys.executable,'-B',str(HERE/'transcript.py'),'--inputs',str(d),'--role',t.ROLE,'--scope',t.SCOPE,
                    '--valid-at','46','--previous-cut','3','--later-cut','5','--through',through,*extra])
            require(r.returncode==want)
            if want:require(not r.stdout);return
            return json.loads(r.stdout)
        views=[]
        for name,_,_,_ in t.STAGES:
            (d/(name+'.packet')).write_bytes(produce(name,'--emit-fixture'))
            (d/(name+'.sources')).write_bytes(produce(name,'--emit-sources'))
            # Future phases physically absent at each first render. Prefixes may not consult future evidence.
            views.append(show(name))
        p,m,c=(v['observations'] for v in views)
        require(p==m[:1]==c[:1] and m==c[:2])
        require([row['known_cut'] for row in c]==[3,5,5] and [row['status'] for row in c]==['RESOLVED','UNAVAILABLE','RESOLVED'])
        require(c[1]['evidence'] is None and all(v['owner_intent']=='not_established' and not v['authorizes_action'] for v in views))
        for row,n in ((c[0],'25'),(c[2],'15')):
            require([s['key'] for s in row['evidence']]==t.KEYS)
            require([s['quote'] for s in row['evidence']]==[f'Fictional appendix: limit {n} widgets.',f'Fictional root: scope {n} widgets.'])
        show('corrected',['--role','owner'],2);show('corrected',['--scope','other'],2);show('corrected',['--later-cut','6'],2)
        orig=(d/'corrected.sources').read_bytes(); sources=json.loads(orig); del sources[next(iter(sources))]
        (d/'corrected.sources').write_text(json.dumps(sources));show('corrected',want=2)
        require(show('lag')==views[1])
        (d/'corrected.sources').write_bytes(orig)
        old=(d/'corrected.packet').read_bytes();(d/'corrected.packet').write_bytes((d/'lag.packet').read_bytes())
        show('corrected',want=2);(d/'corrected.packet').write_bytes(old)
        require(show('corrected')==views[2])
        return {'transcript':views[2],'checks':{
            'frozen_prefixes_before_and_after_correction':True,'unavailable_has_no_evidence':True,
            'wrong_role_scope_or_cut_emits_nothing':True,'missing_original_emits_nothing':True,
            'same_cut_lag_relabelled_as_corrected_emits_nothing':True,'genuine_lag_still_readable':True,
            'native_memory_pin':joined.MEMORY_PIN}}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('--memory-repo',type=Path,required=True);a=p.parse_args()
    print(json.dumps(run(a.memory_repo.resolve()),indent=2,ensure_ascii=False))
