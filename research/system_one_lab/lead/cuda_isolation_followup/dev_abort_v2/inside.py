"""Sandbox-side PyTorch device metadata only. No tensor, model, training, trading or networking actions."""
import os
def _emitter():
 n=os.environ.pop('OG_DEV_STAGE_TAG','')
 if len(n)!=32 or any(c not in '0123456789abcdef' for c in n):raise RuntimeError('missing_dev_trace_tag')
 seq=0
 def emit(name):
    nonlocal seq
    seq+=1
    os.write(2,('\nOG_DEV_STAGE:'+n+':'+str(seq)+':'+name+'\n').encode('ascii'))
 return emit
mark=_emitter();mark('guest_python_entered')
import errno,json,re,socket,sys
from pathlib import Path
sys.path.insert(0,"/app");from contract import *
from pathlib import Path
mark('boundary_started')
r={};p=Path('/one/input.json');r['single_sentinel_read']=sha(p.read_bytes())==CASE and sorted(i.name for i in p.parent.iterdir())==['input.json']
parent_w,sibling_w=map(Path,sys.argv[1:3]);need(parent_w.name=='parent.txt' and sibling_w.name=='other.txt' and sibling_w.parent.name=='sibling' and parent_w.parent==sibling_w.parent.parent,'wrong_canary_arguments');r['parent_hidden']=not parent_w.exists();r['sibling_hidden']=not sibling_w.exists()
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
 except OSError as e:r['listen_policy_matches_profile']=False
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
# No model/tool call can run until the actual network/filesystem checks all pass in this process.
o={'schema':'og.dev.checkpoint-capsule/v1','status':'not_started','checks':r,'manifest_sha256':LOCK,'runtime_lock_sha256':RUNTIME,'post_load_stats_unchanged':False}
stage='boundary'
try:
 need(set(r)==REQUIRED and all(v is True for v in r.values()),'boundary_failed')
 mark('boundary_passed');app=Path('/app');need({p.name for p in app.iterdir()}=={'inside.py','contract.py','model_lock.json','runtime_lock.json','task.md','infer_one.py','protocol.py'},'unknown_runtime_module')
 for name,pin in [('task.md',TASK),('infer_one.py',RUN),('protocol.py',PROTO)]:need(hash_file(app/name)==pin,'runtime_module_changed')
 mark('app_pins_checked');lock=load_lock((app/'model_lock.json').read_bytes());snap=Path('/weights/snapshots')/REV
 stage='trusted_installed_runtime';mark('runtime_check_enter');o['runtime_entrypoints_matched']=verify_runtime(Path('/s'),(app/'runtime_lock.json').read_bytes(),'.'.join(map(str,sys.version_info[:3])))
 mark('runtime_check_return');stage='verify_mounted_assets';mark('asset_check_enter');seen=check_tree(snap,lock['files'],mark);mark('assets_verified')
 stage='local_tokenizer_and_model';sys.path.insert(0,'/s')
 mark('import_entrypoint');from infer_one import run
 res=run(p,app/'task.md','local_qwen',mark);mark('model_helper_return')
 stage='post_generation_binding';need(all(fingerprint(snap/n)==v for n,v in seen.items()),'asset_changed_during_load')
 mark('postcheck_passed');o.update(model_result=res,post_load_stats_unchanged=True,status='returned' if res['state']=='returned' else 'model_did_not_return')
 if o['status']=='returned':check_success(o)
except Exception as e:
 o.pop('model_result',None);o.update(status='failed',failure_stage=stage,failure_class=type(e).__name__)
 # Public reason codes are ours; import names/sonames are limited diagnostics, no arbitrary stack/paths.
 if isinstance(e,ModuleNotFoundError) and re.fullmatch(r'[a-zA-Z0-9_.-]{1,80}',str(e.name)):o['missing_module']=str(e.name)
 elif isinstance(e,ImportError) or isinstance(e,OSError):
    m=re.search(r'(?<![/A-Za-z0-9_.-])(lib[a-zA-Z0-9_.+-]*\.so(?:\.\d+)*)',str(e))
    if m:o['missing_or_unusable_library']=m[1][:120]
 elif isinstance(e,ValueError) and re.fullmatch('[a-z_]{2,70}',str(e)):o['reason']=str(e)
print(json.dumps(o,ensure_ascii=False,sort_keys=True),flush=True);mark('stdout_flushed')
