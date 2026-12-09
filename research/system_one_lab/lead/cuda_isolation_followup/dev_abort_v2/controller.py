"""Approved interactive lab-gated zero-inference GPU enumeration. No model inputs/weights/agent tools."""
import errno,json,os,platform,re,shutil,struct,subprocess,sys,sysconfig,tempfile
from contract import *
from capture import STAGES,fresh,observe
from pathlib import Path
W=Path('/data_ft_7/wilson/wan2.1_robotics_research/workspaces/claude_unrelated_test_20261119/orderguard_s1')
def req(c,m):
 if not c:raise ValueError(m)
def run_dev():
 profile='bind_listen'
 here=Path(__file__).resolve().parent;lock=load_lock((here/'model_lock.json').read_bytes())
 req(sha((here/'input.json').read_bytes())==CASE,'not_the_fixed_dev_case')
 req(os.getenv('ORDERGUARD_WORKSPACE')==str(W) and os.getenv('ORDERGUARD_NUM_GPUS')=='1' and os.getenv('ORDERGUARD_MAX_MEAN_UTIL')=='0' and os.getenv('ORDERGUARD_MIN_FREE_GIB')=='47','missing_official_admission')
 card=os.getenv('CUDA_VISIBLE_DEVICES','');req(re.fullmatch('[0-9]+',card),'missing_one_card_assignment');req(platform.machine()=='x86_64' and shutil.which('bwrap'),'unavailable_isolation')
 # Read only the kernel's public adapter identity for the assigned device. Avoid a redundant NVML invocation.
 gpu=[]
 for f in Path('/proc/driver/nvidia/gpus').glob('*/information'):
    d=dict((k.strip(),v.strip()) for k,v in (line.split(':',1) for line in f.read_text().splitlines() if ':' in line))
    if d.get('Device Minor')==card:gpu.append((d.get('Model',''),d.get('GPU UUID','')))
 req(len(gpu)==1,'no_unique_admitted_card_identity');name,uuid=gpu[0]
 req('A6000' in name and re.fullmatch('GPU-[a-fA-F0-9-]{36}',uuid),'unexpected_lease')
 interpreter=Path(sys.base_prefix).resolve();site=Path(sysconfig.get_path('purelib')).resolve()
 req(interpreter.parent==(W/'.uv_python').resolve() and W/'venv_g1' in site.parents,'runtime_provenance')
 py=Path(sys.executable).resolve()
 req(interpreter in py.parents and (site/'torch').is_dir() and (site/'nvidia').is_dir(),'runtime_bind_unavailable')
 syslibs={}; unknown=[]
 def register(path):
    p=Path(path);r=p.resolve()
    if str(p).startswith(('/lib/','/lib64/','/usr/lib/','/usr/lib64/')) and p.is_file() and str(r).startswith(('/lib/','/lib64/','/usr/lib/','/usr/lib64/')):
        syslibs[str(p)]=str(r)
 def deps(f):
    z=subprocess.run(['/usr/bin/ldd',str(f)],text=True,capture_output=True,timeout=10)
    for ln in z.stdout.splitlines():
        m=re.search(r'(?:=>\s*)?(/[^\s]+)\s+\(0x',ln)
        if m:register(m[1])
 binaries=[py,*sorted((site/'torch').glob('_C*.so'))]
 for f in ('libtorch_global_deps.so','libtorch_cpu.so','libtorch_cuda.so','libtorch_python.so','libc10_cuda.so'):
    if (site/'torch/lib'/f).is_file():binaries.append(site/'torch/lib'/f)
 for f in binaries:deps(f)
 
 # Bind only the CUDA/NVML driver SONAMEs found in the local runtime inventory (and system-only dependencies).
 cache=subprocess.check_output(['/sbin/ldconfig','-p'],text=True,timeout=4)
 for ln in cache.splitlines():
    m=re.search(r'^\s*(lib(?:cuda|nvidia-(?:ml|ptxjitcompiler|allocator|gpucomp|nvvm))\.so(?:\.\d+)+)\s+\([^)]*x86-64[^)]*\) => (/\S+)',ln)
    if m:register(m[2]);deps(m[2])
 # Stock runtime extension dependencies needed by the tightly bounded import, not the entire system lib tree.
 for nm in ('_ctypes','_hashlib','_ssl','_bz2','_lzma','zlib','pyexpat','math','_decimal'):
    for f in (interpreter/'lib'/('python'+str(sys.version_info.major)+'.'+str(sys.version_info.minor))/'lib-dynload').glob(nm+'*.so'):deps(f)
 req(any('libcuda.so' in x for x in syslibs) and any('libnvidia-ml.so' in x for x in syslibs),'driver_bind_missing')
 with tempfile.TemporaryDirectory(prefix='og-paper-gpu-witness-',dir=str(W/'tmp')) as tmp:
    t=Path(tmp);c=t/'one';s=t/'sibling';c.mkdir();s.mkdir();shutil.copyfile(here/'input.json',c/'input.json');parent=t/'parent.txt';sibling=s/'other.txt';parent.write_text('host-only synthetic witness');sibling.write_text('sibling synthetic witness')
    fdfile=t/'seccomp.bpf';rules=[(0x20,0,0,4),(0x15,1,0,0xc000003e),(0x06,0,0,0x50000|errno.EPERM),(0x20,0,0,0),(0x45,0,1,0x40000000),(0x06,0,0,0x50000|errno.EPERM)]
    # Permit creation of an unconnected AF_UNIX object only; no additional capability to
    # connect, bind, listen, accept, exchange messages, or create a socket pair is provided.
    rules.extend([(0x15,0,4,41),(0x20,0,0,16),(0x15,1,0,1),(0x06,0,0,0x50000|errno.EPERM),(0x06,0,0,0x7fff0000)])
    denied={42,43,44,45,46,47,48,50,51,52,53,54,55,288,299,307}
    if profile=='bind_listen':denied.remove(50)
    for nr in sorted(denied):rules.extend([(0x15,0,1,nr),(0x06,0,0,0x50000|errno.EPERM)])
    rules.append((0x06,0,0,0x7fff0000));fdfile.write_bytes(b''.join(struct.pack('HBBI',*r) for r in rules))
    script=Path(__file__).resolve().parent/'inside.py'
    with fdfile.open('rb') as fd:
        tag=fresh()
        cmd=['bwrap','--unshare-all','--die-with-parent','--new-session','--clearenv','--setenv','LANG','C','--setenv','OG_PRIVATE_PROFILE',profile,'--setenv','HOME','/tmp','--setenv','TMPDIR','/tmp','--setenv','CUDA_VISIBLE_DEVICES',uuid,'--setenv','CUDA_DEVICE_ORDER','PCI_BUS_ID','--setenv','OMP_NUM_THREADS','1','--setenv','HF_HUB_OFFLINE','1','--setenv','TRANSFORMERS_OFFLINE','1','--setenv','LD_LIBRARY_PATH','/lib/x86_64-linux-gnu:/usr/lib/x86_64-linux-gnu:/r/lib','--seccomp',str(fd.fileno()),'--proc','/proc','--dev','/dev','--tmpfs','/tmp','--dir','/dev/shm']
        # No host socket files in any staged runtime tree; permission errors are not a pass.
        import stat
        def onwalk(e): raise e
        for sandbox_source in (interpreter,site,c):
            for walked_dir,dirs,files in os.walk(sandbox_source,followlinks=False,onerror=onwalk):
                for fn in files:
                    req(not stat.S_ISSOCK(os.lstat(os.path.join(walked_dir,fn)).st_mode),'runtime_tree_contains_host_socket')
        cmd+=['--setenv','OG_DEV_STAGE_TAG',tag,'--setenv','OG_ISOLATED_GPU','local_qwen_gated','--setenv','HF_HUB_DISABLE_TELEMETRY','1','--setenv','HF_HUB_DISABLE_XET','1','--setenv','TOKENIZERS_PARALLELISM','false','--setenv','HF_HOME','/tmp/hf']
        for dst,src in sorted(syslibs.items()):cmd+=['--ro-bind',src,dst]
        # Avoid host /dev and whole /sys, /data and /home. Selected card plus shared control only.
        devices=['/dev/nvidia'+card,'/dev/nvidiactl','/dev/nvidia-uvm']
        for dev in devices:req(Path(dev).is_char_device(),'missing_selected_driver_node');cmd+=['--dev-bind',dev,dev]
        # Bind individual resolved regular files only; preserve logical names and two-level cache indirection.
        hub=W/'hf_home/hub';snap=hub/'models--Qwen--Qwen3.5-9B/snapshots'/REV
        for row in lock['files']:
            name=row['file'];p=snap/name;raw=(hub/row['resolved_blob_relative_to_hub'])
            req(os.readlink(p)=='../../blobs/'+row['snapshot_logical_blob'] and p.resolve(strict=True)==raw and raw.resolve(strict=True)==raw and not raw.is_symlink() and raw.is_file() and raw.stat().st_size==row['size_bytes'],'checkpoint_source_binding_failed')
            cmd+=['--ro-bind',str(raw),'/weights/snapshots/'+REV+'/'+name]
        for name in ('inside.py','contract.py','model_lock.json','runtime_lock.json','infer_one.py','protocol.py','task.md'):
            p=here/name;req(p.is_file() and not p.is_symlink(),'bad_app_input');cmd+=['--ro-bind',str(p),'/app/'+name]
        req(parent.name=='parent.txt' and sibling.name=='other.txt' and parent.is_file() and sibling.is_file(),'bad_host_witness')
        cmd+=['--ro-bind',str(interpreter),'/r','--ro-bind',str(site),'/s','--ro-bind',str(c),'/one','--chdir','/','--','/r/'+str(py.relative_to(interpreter)),'-I','-S','-B','/app/inside.py',str(parent),str(sibling),os.readlink('/proc/self/ns/net'),card]
        response=observe(cmd,nonce=tag,timeout=470,pass_fds=(fd.fileno(),),env={'PATH':'/usr/bin:/bin','LANG':'C'})
        if response.returncode!=0 or response.trace['timed_out'] or response.trace['stdout_oversize_discarded']:return {'status':'isolated_child_exit','returncode':response.returncode,'raw_answer_accepted':False,'diagnostic':response.trace}
        if len(response.stdout)>40000:return {'status':'unbounded_worker_output','raw_answer_accepted':False}
        try:o=json.loads(response.stdout)
        except (ValueError,TypeError):return {'status':'invalid_single_json_output','raw_answer_accepted':False,'diagnostic':response.trace}
        if isinstance(o,dict) and o.get('status')=='failed':
            return {'status':'isolated_child_failed','raw_answer_accepted':False,'diagnostic':response.trace,'failure':{k:o[k] for k in ('failure_stage','failure_class','reason','missing_module','missing_or_unusable_library') if k in o},'passed_boundary_checks':sum(v is True for v in o.get('checks',{}).values()),'expected_boundary_checks':len(REQUIRED)}
        if isinstance(o,dict) and o.get('status')=='model_did_not_return':
            state=o.get('model_result',{}).get('state')
            return {'status':'model_did_not_return','raw_answer_accepted':False,'diagnostic':response.trace,'worker_state':state if state in ('input_overflow','output_token_cap','no_response') else 'unknown'}
        accepted=check_success(o)
        if response.trace['sequence_invalid'] or response.trace['stages']!=list(STAGES):return {'status':'invalid_complete_stage_trace','raw_answer_accepted':False,'diagnostic':response.trace}
        return {**accepted,'diagnostic':response.trace}
if __name__=='__main__':
 try:out=run_dev()
 except Exception as e:out={'status':'no_accepted_generation','error_class':type(e).__name__,'raw_answer_accepted':False}
 print(json.dumps(out,ensure_ascii=False,sort_keys=True),flush=True)
 if out['status']!='generation_received':raise SystemExit(2)
