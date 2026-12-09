"""In-memory controller on the approved Linux host. No real inputs, model, GPU, package installs, or egress.
Only private temporary synthetic files, stock OS Python runtime files, and kernel namespace metadata.
"""
import ctypes,errno,json,os,pathlib,platform,re,shutil,socket,struct,subprocess,sys,sysconfig,tempfile
from pathlib import Path
def run():
 if platform.system()!='Linux' or platform.machine() not in ('x86_64','amd64') or not shutil.which('bwrap'):
    return {'status':'unsupported','reason':'required_linux_bwrap_arch_absent','model_runs':0}
 py=Path(sys.executable).resolve();stdlib=Path(sysconfig.get_path('stdlib')).resolve()
 # Use the OS interpreter only; never expose project source, user packages, checkpoints or GPU device nodes.
 if not (str(py).startswith('/usr/bin/python3') and str(stdlib).startswith('/usr/lib/python3')):return {'status':'unsupported','reason':'unvetted_system_python','model_runs':0}
 import _socket
 needed=set()
 for binary in ([py,Path(_socket.__file__).resolve()] if hasattr(_socket,'__file__') else [py]):
    listing=subprocess.check_output(['/usr/bin/ldd',str(binary)],text=True,timeout=4)
    for ln in listing.splitlines():
        m=re.search(r'(?:=>\s*)?(/[^\s]+)\s+\(0x',ln)
        if m:needed.add(Path(m[1]))
 if not needed or any(not (str(lib).startswith('/lib') or str(lib).startswith('/usr/lib')) for lib in needed):return {'status':'unsupported','reason':'unvetted_runtime_library','model_runs':0}
 host_net=os.readlink('/proc/self/ns/net')
 # Securely create a private throwaway directory. Only the chosen case subfolder is mounted.
 with tempfile.TemporaryDirectory(prefix='og-public-namespace-sentinel-') as name:
    root=Path(name);case=root/'chosen';other=root/'sibling';case.mkdir(mode=0o700);other.mkdir(mode=0o700)
    allowed=case/'allowed.txt';allowed.write_text('public synthetic input only\n')
    parent=root/'parent-sentinel.txt';sibling=other/'sibling-sentinel.txt'
    parent.write_text('synthetic parent sentinel');sibling.write_text('synthetic sibling sentinel')
    # Verify the disposable negative witnesses do exist outside before checking that they are absent inside.
    assert parent.is_file() and sibling.is_file()
    f=root/'deny-net.bpf'
    # Tiny seccomp network denylist in addition to distinct net namespace (fixed x86-64 ABI).
    # Unrecognized ABI or alternate syscall ABI fails closed. No external socket or ping is attempted.
    rules=[(0x20,0,0,4),(0x15,1,0,0xc000003e),(0x06,0,0,0x00050000|errno.EPERM),(0x20,0,0,0),
           (0x45,0,1,0x40000000),(0x06,0,0,0x00050000|errno.EPERM)]
    for nr in (41,42,43,44,45,46,47,48,49,50,51,52,53,54,55,288,299,307):
        rules.extend([(0x15,0,1,nr),(0x06,0,0,0x00050000|errno.EPERM)])
    rules.append((0x06,0,0,0x7fff0000));f.write_bytes(b''.join(struct.pack('HBBI',*x) for x in rules))
    probe=root/'probe.py';probe.write_text('''import errno,json,os,socket,sys
from pathlib import Path
r={}
r["input_read"]=Path("/one/allowed.txt").read_text()=="public synthetic input only\\n"
r["exact_input_files"]=sorted(x.name for x in Path("/one").iterdir())==["allowed.txt"]
r["parent_hidden"]=not os.path.exists(sys.argv[1])
r["sibling_hidden"]=not os.path.exists(sys.argv[2])
r["no_gpu_device_exposed"]=not any(Path("/dev").glob("nvidia*"))
try:
 f=os.open("/one/allowed.txt",os.O_WRONLY);os.close(f);r["input_read_only"]=False
except OSError as e:r["input_read_only"]=e.errno in (errno.EROFS,errno.EACCES,errno.EPERM)
r["distinct_network_namespace"]=os.readlink("/proc/self/ns/net")!=sys.argv[3]
names=[line.split(":")[0].strip() for line in Path("/proc/net/dev").read_text().splitlines()[2:]]
r["no_external_interfaces"]=all(x=="lo" for x in names)
for label,family in (("ipv4",socket.AF_INET),("ipv6",socket.AF_INET6),("unix",socket.AF_UNIX)):
 try:
  sk=socket.socket(family,socket.SOCK_STREAM);sk.close();r[label+"_socket_creation_denied"]=False
 except OSError as e:r[label+"_socket_creation_denied"]=e.errno==errno.EPERM
print(json.dumps(r,sort_keys=True))
''')
    with f.open('rb') as fd:
        cmd=['bwrap','--unshare-all','--die-with-parent','--new-session','--clearenv','--setenv','PYTHONNOUSERSITE','1','--setenv','LANG','C','--seccomp',str(fd.fileno()),'--proc','/proc','--dev','/dev','--tmpfs','/tmp']
        for lib in sorted(needed):cmd+=['--ro-bind',str(lib.resolve()),str(lib)]
        cmd+=['--ro-bind',str(py),str(py),'--ro-bind',str(stdlib),str(stdlib),'--ro-bind',str(case),'/one','--ro-bind',str(probe),'/app/probe.py','--chdir','/','--',str(py),'-I','-S','-B','/app/probe.py',str(parent),str(sibling),host_net]
        try:p=subprocess.run(cmd,capture_output=True,text=True,timeout=15,pass_fds=(fd.fileno(),),env={'PATH':'/usr/bin:/bin','LANG':'C'})
        except subprocess.TimeoutExpired:return {'status':'blocked','reason':'sandbox_start_timeout','model_runs':0}
    if p.returncode!=0:
        # Print no host paths, unrelated data or credentials. Bubblewrap may echo synthetic mount locations.
        err=p.stderr.replace(str(root),'<synthetic-temp>');err=err[:500]
        return {'status':'blocked','returncode':p.returncode,'runtime_message':err.strip(),'model_runs':0,'sentinel_data_only':True}
    r=json.loads(p.stdout);ok=all(v is True for v in r.values());return {'status':'passed_synthetic_zero_model_boundary' if ok else 'boundary_failed','checks':r,'model_runs':0,'external_connections_attempted':0,'input_scope':'one disposable file','runtime_mounts':'stock system Python, its stdlib and required dynamic libraries only; no model or GPU','note':'not a hardware/runtime inference proof'}
if __name__=='__main__':print(json.dumps(run(),sort_keys=True))
