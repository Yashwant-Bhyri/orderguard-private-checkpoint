"""Sandbox-side PyTorch device metadata only. No tensor, model, training, trading or networking actions."""
import ctypes,errno,json,os,re,socket,sys,warnings
from pathlib import Path
r={};p=Path('/one/allowed.txt');r['single_sentinel_read']=p.read_text()=='synthetic single-case token' and sorted(i.name for i in p.parent.iterdir())==['allowed.txt']
r['parent_hidden']=not Path(sys.argv[1]).exists();r['sibling_hidden']=not Path(sys.argv[2]).exists()
r['no_host_data_or_home']=not Path('/home').exists() and not Path('/data_ft_7').exists()
r['distinct_network_namespace']=os.readlink('/proc/self/ns/net')!=sys.argv[3]
r['no_external_interfaces']=all(line.split(':')[0].strip()=='lo' for line in Path('/proc/net/dev').read_text().splitlines()[2:])
for label,af in [('ipv4',socket.AF_INET),('ipv6',socket.AF_INET6)]:
 try:sk=socket.socket(af,socket.SOCK_STREAM);sk.close();r[label+'_socket_denied']=False
 except OSError as e:r[label+'_socket_denied']=e.errno==errno.EPERM
# The only new descriptor has no peer; named connect and bind are still forbidden, tested
# solely against a path owned by the empty private /tmp. No external listener is probed.
from stat import S_ISSOCK
def inherited_socket():
 for item in Path('/proc/self/fd').iterdir():
    try:
      if S_ISSOCK(os.fstat(int(item.name)).st_mode):return True
    except OSError:pass
 return False
r['no_inherited_socket']=not inherited_socket()
r['no_host_runtime_socket_paths']=not Path('/run').exists() and not Path('/var/run').exists()
with socket.socket(socket.AF_UNIX,socket.SOCK_STREAM) as sk:
 r['unconnected_private_unix_descriptor']=True
 try:sk.connect('/tmp/og-absent-private.sock');r['local_connect_denied']=False
 except OSError as e:r['local_connect_denied']=e.errno==errno.EPERM
 sk.bind('/tmp/og-private-bind-witness');r['private_bind_only']=True
 try:sk.listen(1);r['listen_policy_matches_profile']=os.getenv('OG_PRIVATE_PROFILE')=='bind_listen'
 except OSError as e:r['listen_policy_matches_profile']=os.getenv('OG_PRIVATE_PROFILE')=='bind' and e.errno==errno.EPERM
for name in ('AF_NETLINK','AF_PACKET','AF_VSOCK'):
 af=getattr(socket,name,None)
 if af is not None:
    try:sk=socket.socket(af,socket.SOCK_DGRAM);sk.close();r[name+'_denied']=False
    except OSError as e:r[name+'_denied']=e.errno==errno.EPERM
try:
 a,b=socket.socketpair();a.close();b.close();r['socketpair_denied']=False
except OSError as e:r['socketpair_denied']=e.errno==errno.EPERM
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
    if rc==0:
        # One tiny integer operation, not a checkpoint or inference.
        sys.path.insert(0,'/s');import torch
        available=torch.cuda.is_available();count=torch.cuda.device_count();name=torch.cuda.get_device_name(0) if available and count==1 else None
        o.update(torch_cuda_available=available,torch_device_count=count,torch_device_name=name)
        if available and count==1 and 'A6000' in name:
            v=torch.tensor([40],dtype=torch.int32,device='cuda:0');v.add_(2);torch.cuda.synchronize();o['synthetic_device_integer']=int(v.cpu().item())
        else:o['status']='usable_device_not_proven' 
print(json.dumps(o,sort_keys=True))
