"""Sandbox-side PyTorch device metadata only. No tensor, model, training, trading or networking actions."""
import ctypes,errno,json,os,re,socket,sys,warnings
from pathlib import Path
r={};p=Path('/one/allowed.txt');r['single_sentinel_read']=p.read_text()=='synthetic single-case token' and sorted(i.name for i in p.parent.iterdir())==['allowed.txt']
r['parent_hidden']=not Path(sys.argv[1]).exists();r['sibling_hidden']=not Path(sys.argv[2]).exists()
r['no_host_data_or_home']=not Path('/home').exists() and not Path('/data_ft_7').exists()
r['distinct_network_namespace']=os.readlink('/proc/self/ns/net')!=sys.argv[3]
r['no_external_interfaces']=all(line.split(':')[0].strip()=='lo' for line in Path('/proc/net/dev').read_text().splitlines()[2:])
for label,af in [('ipv4',socket.AF_INET),('ipv6',socket.AF_INET6),('unix',socket.AF_UNIX)]:
 try:sk=socket.socket(af,socket.SOCK_STREAM);sk.close();r[label+'_socket_denied']=False
 except OSError as e:r[label+'_socket_denied']=e.errno==errno.EPERM
try:f=os.open(p,os.O_WRONLY);os.close(f);r['sentinel_read_only']=False
except OSError as e:r['sentinel_read_only']=e.errno in (errno.EROFS,errno.EPERM,errno.EACCES)
r['only_assigned_gpu_node']=sorted(f.name for f in Path('/dev').iterdir() if re.fullmatch('nvidia[0-9]+',f.name))==['nvidia'+sys.argv[4]]
o={'zero_model_calls':True,'allocated_model_tensors':False,'external_connections_attempted':0,'checks':r,'status':'boundary_failed'}
if all(r.values()):
    import tempfile
    try:
        with tempfile.TemporaryFile(dir='/dev/shm') as f:f.write(b'synthetic');f.flush()
        o['private_shm_usable']=True
    except OSError as e:o['private_shm_usable']=False;o['shm_errno']=e.errno
    cu=ctypes.CDLL('libcuda.so.1')
    os.write(2,b'OG_CUDA_DIAGNOSTIC_BEGIN\n')
    rc=int(cu.cuInit(0))
    os.write(2,b'OG_CUDA_DIAGNOSTIC_END\n')
    o['cuInit']=rc;o['status']='observed_init_failure' if rc else 'observed_init_success'
print(json.dumps(o,sort_keys=True))
