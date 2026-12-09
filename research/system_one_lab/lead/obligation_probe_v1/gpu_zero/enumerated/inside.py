"""Sandbox-side PyTorch device metadata only. No tensor, model, training, trading or networking actions."""
import errno,json,os,re,socket,sys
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
 try:
    sys.path.insert(0,'/s');import torch
    n=torch.cuda.device_count();visible=torch.cuda.is_available();name=torch.cuda.get_device_name(0) if n==1 and visible else None
    o.update(torch_version=torch.__version__,torch_cuda_device_count=n,torch_cuda_available=visible,torch_cuda_name=name)
    o['status']='passed_gpu_enumeration_only' if n==1 and visible and name and 'A6000' in name else 'cuda_not_visible_inside'
 except Exception as e:
    o.update(status='torch_or_driver_runtime_error',error=type(e).__name__+': '+str(e)[:240])
print(json.dumps(o,sort_keys=True))
