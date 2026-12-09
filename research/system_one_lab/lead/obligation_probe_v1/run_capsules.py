"""Custodian runner. Dry = no model. Optional GPU = one-case-only, no-network OCI child under existing lab gate.
Does not visit data, source checkouts, credentials, runtime discovery, or external endpoints on its own.
"""
import argparse,json,shutil,subprocess,sys,tempfile,time,os,re
from pathlib import Path
from protocol import h,canon,fmt,receipt
D=Path(__file__).resolve().parent
W=Path('/data_ft_7/wilson/wan2.1_robotics_research/workspaces/claude_unrelated_test_20261119/orderguard_s1')
def gpu_runtime(model_image):
    # CLI never pulls an image; exact immutable local image ID and lease must be furnished separately.
    if not model_image or not re.fullmatch(r'sha256:[0-9a-f]{64}',model_image):raise ValueError('approved local immutable OCI image required')
    card=os.getenv('CUDA_VISIBLE_DEVICES','')
    if os.getenv('ORDERGUARD_WORKSPACE')!=str(W) or not re.fullmatch('[0-9]+',card) or os.getenv('ORDERGUARD_NUM_GPUS')!='1' or os.getenv('ORDERGUARD_MAX_MEAN_UTIL')!='0' or os.getenv('ORDERGUARD_MIN_FREE_GIB')!='47':raise ValueError('admitted foreground lab controls required')
    weights=(W/'hf_home/hub/models--Qwen--Qwen3.5-9B').resolve()
    if not weights.is_dir() or not (weights/'snapshots/c202236235762e1c871ad0ccb60c8ee5ba337b9a/config.json').is_file():raise ValueError('exact cached snapshot unavailable')
    docker=shutil.which('docker')
    if docker is None:raise ValueError('local OCI isolation unavailable')
    if not subprocess.run([docker,'image','inspect','--format','{{.Id}}',model_image],capture_output=True,timeout=10).stdout.decode().strip()==model_image:raise ValueError('local image missing; do not pull')
    return docker,card,weights
def run(stage,out,mode,image=None,hard_limit=540,*,pinned_index):
    if not 0<hard_limit<=600:raise ValueError('hard limit must be <= 10 min')
    index=(stage/'custodian.json').read_bytes()
    if h(index)!=pinned_index:raise ValueError('custodian index does not match independently recorded pin')
    rows=fmt(index);deadline=time.monotonic()+hard_limit
    if len(rows)!=7 or len({r['case_id'] for r in rows})!=7:raise ValueError('bad sealed set')
    lock=fmt((D/'freeze.json').read_bytes())
    for name,expected in lock['predictor'].items():
        if h((D/name).read_bytes())!=expected:raise ValueError('predictor changed')
    runtime=None
    if mode=='gpu':runtime=gpu_runtime(image)
    out.mkdir(mode=0o700,parents=False,exist_ok=False)
    with (out/'raw.jsonl').open('x') as rawout,(out/'advisory.jsonl').open('x') as scores:
        for idx,x in enumerate(rows):
            ident=x['case_id'];slot=x['slot']
            if slot!='slot-%02d'%idx:raise ValueError('untrusted presentation order')
            ref=x.get('capsule_sha256');state='admission_refused';result={};packet={'records':[]};reason=x.get('reason')
            if x['status']=='admitted_input_only':
                f=stage/slot/'input.json'
                if f.is_symlink() or not f.is_file() or h(f.read_bytes())!=ref or len(list(f.parent.iterdir()))!=1:
                    state='admission_refused';reason='input_capsule_missing_or_changed'
                else:
                    packet=fmt(f.read_bytes())
                    with tempfile.TemporaryDirectory() as path:
                        t=Path(path);app=t/'app';inp=t/'one_case';app.mkdir();inp.mkdir()
                        for n in ('infer_one.py','protocol.py','task.md'):shutil.copyfile(D/n,app/n)
                        shutil.copyfile(f,inp/'input.json')
                        if mode=='dry':
                            cmd=[sys.executable,'-I','-B',str(app/'infer_one.py'),'--input',str(inp/'input.json'),'--task',str(app/'task.md'),'--mode','dry']
                        else:
                            docker,card,weights=runtime
                            nm='og-proof-'+os.urandom(8).hex()
                            cmd=[docker,'run','--rm','--name',nm,'--pull','never','--network','none','--read-only','--cap-drop','ALL','--security-opt','no-new-privileges','--pids-limit','256','--memory','52g','--cpus','6','--gpus','device='+card,'--tmpfs','/tmp:rw,size=256m','-e','HF_HOME=/tmp/hf','-e','HF_HUB_OFFLINE=1','-e','TRANSFORMERS_OFFLINE=1','-e','HF_HUB_DISABLE_TELEMETRY=1','-e','OG_ISOLATED_GPU=local_qwen_gated','--mount','type=bind,src='+str(app)+',dst=/probe,readonly','--mount','type=bind,src='+str(inp)+',dst=/one_case,readonly','--mount','type=bind,src='+str(weights)+',dst=/weights,readonly',image,'python3','-I','-B','/probe/infer_one.py','--input','/one_case/input.json','--task','/probe/task.md','--mode','local_qwen']
                        budget=min(120,deadline-time.monotonic())
                        if budget<=0:state='timeout'
                        else:
                            try:
                                r=subprocess.run(cmd,cwd=t,env={'PATH':os.getenv('PATH','/usr/bin:/bin'),'HOME':str(t),'LANG':'C','PYTHONDONTWRITEBYTECODE':'1'},capture_output=True,timeout=budget)
                                if r.returncode:state='backend_failed';reason='nonzero_exit_'+str(r.returncode)
                                else:
                                    result=fmt(r.stdout);state=result['state']
                                    if result.get('input_sha256')!=ref or result.get('task_sha256')!=lock['predictor']['task.md']:raise ValueError('wrong worker binding')
                            except subprocess.TimeoutExpired:
                                state='timeout'
                                if mode=='gpu':subprocess.run([runtime[0],'rm','-f',nm],capture_output=True,timeout=8)
                            except (OSError,ValueError,KeyError,TypeError):state='backend_failed';reason='invalid_worker_receipt'
            rec={'case_id':ident,'capsule_sha256':ref,'runtime_state':state,'runtime_issue':reason,'worker':result}
            rawout.write(canon(rec).decode()+'\n');rawout.flush();os.fsync(rawout.fileno())
            chk=receipt(result.get('raw',''),packet,runtime_state=state)
            scores.write(canon({'case_id':ident,'capsule_sha256':ref,'assessment':chk}).decode()+'\n');scores.flush();os.fsync(scores.fileno())
    seal={'predictor_freeze_sha256':h((D/'freeze.json').read_bytes()),'mode':mode,'custodian_index_sha256':h(index),'planned':len(rows),'raw_sha256':h((out/'raw.jsonl').read_bytes()),'advisory_sha256':h((out/'advisory.jsonl').read_bytes()),'meaning':'Capture not scoring. No discharge or release verified.'}
    (out/'seal.json').write_bytes(canon(seal)+b'\n');print(json.dumps(seal,sort_keys=True))
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--stage',type=Path,required=True);a.add_argument('--out',type=Path,required=True);a.add_argument('--mode',choices=('dry','gpu'),default='dry');a.add_argument('--local-image');a.add_argument('--pinned-index',required=True);a.add_argument('--max-seconds',type=int,default=540);p=a.parse_args();run(p.stage,p.out,p.mode,p.local_image,p.max_seconds,pinned_index=p.pinned_index)
