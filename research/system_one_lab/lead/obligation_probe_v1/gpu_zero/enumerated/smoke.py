"""Approved interactive lab-gated zero-inference GPU enumeration. No model inputs/weights/agent tools."""
import errno,json,os,platform,re,shutil,struct,subprocess,sys,sysconfig,tempfile
from pathlib import Path
W=Path('/data_ft_7/wilson/wan2.1_robotics_research/workspaces/claude_unrelated_test_20261119/orderguard_s1')
def req(c,m):
 if not c:raise ValueError(m)
def probe():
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
    t=Path(tmp);c=t/'one';s=t/'sibling';c.mkdir();s.mkdir();(c/'allowed.txt').write_text('synthetic single-case token');parent=t/'parent.txt';sibling=s/'other.txt';parent.write_text('host-only synthetic witness');sibling.write_text('sibling synthetic witness')
    fdfile=t/'seccomp.bpf';rules=[(0x20,0,0,4),(0x15,1,0,0xc000003e),(0x06,0,0,0x50000|errno.EPERM),(0x20,0,0,0),(0x45,0,1,0x40000000),(0x06,0,0,0x50000|errno.EPERM)]
    for nr in (41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,288,299,307):rules.extend([(0x15,0,1,nr),(0x06,0,0,0x50000|errno.EPERM)])
    rules.append((0x06,0,0,0x7fff0000));fdfile.write_bytes(b''.join(struct.pack('HBBI',*r) for r in rules))
    script=Path(__file__).resolve().parent/'inside.py'
    with fdfile.open('rb') as fd:
        cmd=['bwrap','--unshare-all','--die-with-parent','--new-session','--clearenv','--setenv','LANG','C','--setenv','HOME','/tmp','--setenv','TMPDIR','/tmp','--setenv','CUDA_VISIBLE_DEVICES',uuid,'--setenv','CUDA_DEVICE_ORDER','PCI_BUS_ID','--setenv','OMP_NUM_THREADS','1','--setenv','HF_HUB_OFFLINE','1','--setenv','TRANSFORMERS_OFFLINE','1','--setenv','LD_LIBRARY_PATH','/lib/x86_64-linux-gnu:/usr/lib/x86_64-linux-gnu:/r/lib','--seccomp',str(fd.fileno()),'--proc','/proc','--dev','/dev','--tmpfs','/tmp','--dir','/dev/shm']
        for dst,src in sorted(syslibs.items()):cmd+=['--ro-bind',src,dst]
        # Avoid host /dev and whole /sys, /data and /home. Selected card plus shared control only.
        devices=['/dev/nvidia'+card,'/dev/nvidiactl','/dev/nvidia-uvm']
        for dev in devices:req(Path(dev).is_char_device(),'missing_selected_driver_node');cmd+=['--dev-bind',dev,dev]
        cmd+=['--ro-bind',str(interpreter),'/r','--ro-bind',str(site),'/s','--ro-bind',str(c),'/one','--ro-bind',str(script),'/app/inside.py','--chdir','/','--','/r/'+str(py.relative_to(interpreter)),'-I','-S','-B','/app/inside.py',str(parent),str(sibling),os.readlink('/proc/self/ns/net'),card]
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=75,pass_fds=(fd.fileno(),),env={'PATH':'/usr/bin:/bin','LANG':'C'})
        try:result=json.loads(r.stdout.strip().splitlines()[-1])
        except Exception:
            msg=(r.stderr or r.stdout)[-450:].replace(str(t),'<synthetic-temp>').replace(str(W),'<approved-workspace>')
            result={'status':'sandbox_or_runtime_error','error':msg,'returncode':r.returncode}
    if not result.get('zero_model_calls',True):raise ValueError('unexpected model use')
    result.update(system_library_files=len(syslibs),selected_physical_index=int(card),driver_devices_exposed=len(devices),checkpoint_mounted=False,evaluation_cases_mounted=False,whole_home_or_data_mounted=False)
    return result
if __name__=='__main__':
 try:answer=probe()
 except Exception as exc:answer={'status':'failed_before_or_during_runtime','error_class':type(exc).__name__,'error':str(exc)[:200].replace(str(W),'<approved-workspace>')}
 print(json.dumps(answer,sort_keys=True),flush=True)
 # An expected isolation/runtime gap is still a failed hardware test, not a clean success.
 if answer.get('status')!='passed_gpu_enumeration_only':raise SystemExit(2)
