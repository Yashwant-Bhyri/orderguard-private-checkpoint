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
 try:
    sys.path.insert(0,'/s');import torch
    n=torch.cuda.device_count();visible=torch.cuda.is_available();name=torch.cuda.get_device_name(0) if n==1 and visible else None
    o.update(torch_version=torch.__version__,torch_cuda_device_count=n,torch_cuda_available=visible,torch_cuda_name=name)
    o['status']='passed_gpu_enumeration_only' if n==1 and visible and name and 'A6000' in name else 'cuda_not_visible_inside'
    if o['status']!='passed_gpu_enumeration_only':
        diag={}
        for so in ['libcuda.so.1','libnvidia-ml.so.1','libnvidia-ptxjitcompiler.so.1','libnvidia-allocator.so.1']:
            try:ctypes.CDLL(so);diag[so]='loadable'
            except OSError as e:diag[so]=str(e)[:190]
        try:
            cu=ctypes.CDLL('libcuda.so.1')
            def errmsg(rc):
                out={}
                for sym in ['cuGetErrorName','cuGetErrorString']:
                    v=ctypes.c_char_p()
                    try:z=getattr(cu,sym)(rc,ctypes.byref(v));out[sym]=v.value.decode()[:160] if z==0 and v.value else None
                    except (ValueError,AttributeError):out[sym]=None
                return out
            rv=ctypes.c_int();vrc=int(cu.cuDriverGetVersion(ctypes.byref(rv)))
            rc=int(cu.cuInit(0));diag['driver_api']={'version_rc':vrc,'driver_version':rv.value,'cuInit_rc':rc,**errmsg(rc)}
        except Exception as e:diag['driver_api']={'error':type(e).__name__+': '+str(e)[:190]}
        try:
            with warnings.catch_warnings(record=True) as ws:
                warnings.simplefilter('always')
                try:torch.cuda.init();diag['torch_cuda_init']='initialized'
                except Exception as e:diag['torch_cuda_init']=type(e).__name__+': '+str(e).splitlines()[0][:220]
                diag['torch_warnings']=[str(w.message).splitlines()[0][:160] for w in ws[:3]]
        except Exception as e:diag['torch_diagnostic_error']=type(e).__name__
        diag['kernel_driver_version_metadata_present']=Path('/proc/driver/nvidia/version').is_file()
        o['driver_diagnostic']=diag

 except Exception as e:
    o.update(status='torch_or_driver_runtime_error',error=type(e).__name__+': '+str(e)[:240])
print(json.dumps(o,sort_keys=True))
