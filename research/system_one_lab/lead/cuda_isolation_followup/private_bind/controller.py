"""Approved interactive lab-gated zero-inference GPU enumeration. No model inputs/weights/agent tools."""
import errno,json,os,platform,re,shutil,struct,subprocess,sys,sysconfig,tempfile
from pathlib import Path
W=Path('/data_ft_7/wilson/wan2.1_robotics_research/workspaces/claude_unrelated_test_20261119/orderguard_s1')
def req(c,m):
 if not c:raise ValueError(m)
def probe(profile):
 req(profile in ("bind","bind_listen"),"unknown local profile")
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
 tracebin=Path('/usr/bin/strace');req(tracebin.is_file() and not (tracebin.stat().st_mode & 0o6000),'system trace binary absent or privileged');deps(tracebin)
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
    # Permit creation of an unconnected AF_UNIX object only; no additional capability to
    # connect, bind, listen, accept, exchange messages, or create a socket pair is provided.
    rules.extend([(0x15,0,4,41),(0x20,0,0,16),(0x15,1,0,1),(0x06,0,0,0x50000|errno.EPERM),(0x06,0,0,0x7fff0000)])
    denied={42,43,44,45,46,47,48,50,51,52,53,54,55,288,299,307}
    if profile=='bind_listen':denied.remove(50)
    for nr in sorted(denied):rules.extend([(0x15,0,1,nr),(0x06,0,0,0x50000|errno.EPERM)])
    rules.append((0x06,0,0,0x7fff0000));fdfile.write_bytes(b''.join(struct.pack('HBBI',*r) for r in rules))
    script=Path(__file__).resolve().parent/'inside.py'
    with fdfile.open('rb') as fd:
        cmd=['bwrap','--unshare-all','--die-with-parent','--new-session','--clearenv','--setenv','LANG','C','--setenv','OG_PRIVATE_PROFILE',profile,'--setenv','HOME','/tmp','--setenv','TMPDIR','/tmp','--setenv','CUDA_VISIBLE_DEVICES',uuid,'--setenv','CUDA_DEVICE_ORDER','PCI_BUS_ID','--setenv','OMP_NUM_THREADS','1','--setenv','HF_HUB_OFFLINE','1','--setenv','TRANSFORMERS_OFFLINE','1','--setenv','LD_LIBRARY_PATH','/lib/x86_64-linux-gnu:/usr/lib/x86_64-linux-gnu:/r/lib','--seccomp',str(fd.fileno()),'--proc','/proc','--dev','/dev','--tmpfs','/tmp','--dir','/dev/shm']
        # No host socket files in any staged runtime tree; permission errors are not a pass.
        import stat
        def onwalk(e): raise e
        for sandbox_source in (interpreter,site,c):
            for parent,dirs,files in os.walk(sandbox_source,followlinks=False,onerror=onwalk):
                for fn in files:
                    req(not stat.S_ISSOCK(os.lstat(os.path.join(parent,fn)).st_mode),'runtime_tree_contains_host_socket')
        for dst,src in sorted(syslibs.items()):cmd+=['--ro-bind',src,dst]
        # Avoid host /dev and whole /sys, /data and /home. Selected card plus shared control only.
        devices=['/dev/nvidia'+card,'/dev/nvidiactl','/dev/nvidia-uvm']
        for dev in devices:req(Path(dev).is_char_device(),'missing_selected_driver_node');cmd+=['--dev-bind',dev,dev]
        cmd+=['--ro-bind',str(tracebin),'/tool/strace','--ro-bind',str(interpreter),'/r','--ro-bind',str(site),'/s','--ro-bind',str(c),'/one','--ro-bind',str(script),'/app/inside.py','--chdir','/','--','/tool/strace','-f','-qq','-s','96','-e','trace=openat,newfstatat,readlink,access,ioctl,socket,socketpair,connect,bind,listen,accept,accept4,setsockopt,getsockopt,getsockname,sendto,recvfrom,sendmsg,recvmsg,shutdown,write','/r/'+str(py.relative_to(interpreter)),'-I','-S','-B','/app/inside.py',str(parent),str(sibling),os.readlink('/proc/self/ns/net'),card]
        r=subprocess.run(cmd,capture_output=True,text=True,timeout=75,pass_fds=(fd.fileno(),),env={'PATH':'/usr/bin:/bin','LANG':'C'})
        try:result=json.loads(r.stdout.strip().splitlines()[-1])
        except Exception:
            # No raw host paths, memory contents, proc snapshots or user data in the report.
            return {'status':'own_child_trace_not_available','returncode':r.returncode,'trace_error_class':('ptrace_denied' if 'Operation not permitted' in r.stderr else 'unclassified_startup_error'),'zero_model_calls':True}
        rows=r.stderr.splitlines(); start=next((i for i,x in enumerate(rows) if 'OG_CUDA_DIAGNOSTIC_BEGIN' in x),None)
        end=next((i for i,x in enumerate(rows) if 'OG_CUDA_DIAGNOSTIC_END' in x and start is not None and i>start),None)
        if start is None or end is None:return {'status':'no_marked_trace','zero_model_calls':True}
        events={}
        for line in rows[start+1:end]:
            er=re.search(r'= -1 (E[A-Z0-9]+)',line)
            sysc=re.search(r'\b(socketpair|socket|connect|bind|listen|accept4|accept|setsockopt|getsockopt|getsockname|sendto|recvfrom|sendmsg|recvmsg|shutdown|openat|newfstatat|readlink|access|ioctl)\(',line)
            if not sysc:continue
            kind=sysc[1];item=None
            if kind in ('socket','socketpair','connect','bind','listen','accept','accept4','setsockopt','getsockopt','getsockname','sendto','recvfrom','sendmsg','recvmsg','shutdown'):
                af=re.search(r'AF_[A-Z0-9_]+',line);item=kind+' '+(af[0] if af else 'local_fd')
            elif kind=='ioctl' and er:item='driver_ioctl_error'
            elif er:
                path=re.search(r'"(/[^"]*)"',line)
                if path:
                    val=path[1]
                    if val.startswith(('/proc/driver/nvidia/','/sys/devices/','/sys/bus/','/sys/class/','/sys/module/','/dev/','/run/','/var/run/','/etc/nvidia/')):item=kind+' '+val[:110]
                    elif 'nvidia' in val or 'libcuda' in val:item=kind+' '+Path(val).name[:60]
            if item:
                key=item+' '+(er[1] if er else 'ok');events[key]=events.get(key,0)+1
        result['profile']=profile;result['host_socket_files_in_mounted_runtime_trees']=0
        result['trace_between_markers']={'event_classes':events,'filtered_syscall_rows':end-start-1,'not_a_root_cause_by_itself':True}
    if not result.get('zero_model_calls',True):raise ValueError('unexpected model use')
    result.update(system_library_files=len(syslibs),selected_physical_index=int(card),driver_devices_exposed=len(devices),checkpoint_mounted=False,evaluation_cases_mounted=False,whole_home_or_data_mounted=False)
    return result
if __name__=='__main__':
 try:
    first=probe('bind');attempts=[first]
    if (first.get('cuInit')==304 and first.get('trace_between_markers',{}).get('event_classes',{}).get('listen local_fd EPERM')):
        attempts.append(probe('bind_listen'))
    answer={'attempts':attempts,'status':'synthetic_cuda_worked' if any(x.get('synthetic_device_integer')==42 for x in attempts) else 'no_usable_gpu_demonstrated','zero_model_calls':True}
 except Exception as exc:answer={'status':'diagnostic_failed','error_class':type(exc).__name__,'error':str(exc)[:180].replace(str(W),'<approved-workspace>'),'zero_model_calls':True}
 print(json.dumps(answer,sort_keys=True),flush=True)
 if answer['status']=='diagnostic_failed':raise SystemExit(2)
