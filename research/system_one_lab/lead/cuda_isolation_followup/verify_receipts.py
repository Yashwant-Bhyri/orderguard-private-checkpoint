"""Mac-only offline readback; no SSH, hardware, credentials, model or case files."""
import hashlib,json
from pathlib import Path
D=Path(__file__).resolve().parent
pins={'strict_trace':'58796b722508f2ee7bc2b6d3f5df109c6610daea372abdbbca808bf4e2200526','unnamed_unix':'196fa91c21e7c03b5c0ba11404abd318d240a1373243000daf444d96dcfeaf28','private_bind':'481707f6f7c943edfe367d870985ee300ae89363b43bcc5d0b35a596fa708fae'}
def must(b,s):
 if not b:raise ValueError(s)
def run():
 rows=[];last=[]
 for name,pin in pins.items():
    root=D/name
    for ln in (root/'upload.sha256').read_text().splitlines():
        digest,fn=ln.split();must(fn in ('controller.py','inside.py','job.json'),'unexpected uploaded path');must(hashlib.sha256((root/fn).read_bytes()).hexdigest()==digest,'source differs')
    raw=(root/'receipt.txt').read_bytes();must(hashlib.sha256(raw).hexdigest()==pin,'receipt changed')
    lines=raw.splitlines();must(len(lines)==2 and lines[0]==b'done/job.lane0.json','missing done marker');r=json.loads(lines[1]);w=(root/'wrapper.log').read_text()
    for line in ['selected_physical_gpus=0','num_gpus=1','queue runner finished; 0 failed commands','job_exit_status=0']:must(line in w.splitlines(),'missing admission/closure line')
    for a in r.get('attempts',[r]):
        c=a['checks'];must(all(v is True for v in c.values()) and a['selected_physical_index']==0,'failed guard');must(a['zero_model_calls'] and not a['checkpoint_mounted'] and not a['evaluation_cases_mounted'] and not a['whole_home_or_data_mounted'],'forbidden mount or use')
        rows.append({'variant':a.get('profile',name),'cuInit':a['cuInit'],'assertions_passed':len(c),'synthetic_gpu_result':a.get('synthetic_device_integer')})
        if name=='private_bind':last.append(a)
 a,b=last;t=lambda z:z['trace_between_markers']['event_classes']
 must([x['cuInit'] for x in rows]==[304,304,304,0] and b['torch_cuda_available'] and b['torch_device_count']==1 and b['torch_device_name']=='NVIDIA RTX A6000' and b['synthetic_device_integer']==42,'no usable CUDA operation')
 must(a['profile']=='bind' and t(a)['listen local_fd EPERM'] and b['profile']=='bind_listen' and t(b)['listen local_fd ok'],'no matched intervention')
 must(set(a['checks'])==set(b['checks']) and all(b['checks'][k] for k in ('only_assigned_gpu_node','sentinel_read_only','parent_hidden','sibling_hidden','no_external_interfaces','ipv4_socket_denied','ipv6_socket_denied','no_inherited_socket','local_connect_denied','socketpair_denied')) and b['host_socket_files_in_mounted_runtime_trees']==0,'insufficient closure')
 return {'variants':rows,'paired_same_official_lease':True,'winning_runtime':'PyTorch on one RTX A6000','winning_network_boundary':'Only private UNIX create/bind/listen; no client connections, socket pairs, host endpoint mounts or external families in the tested profile.','causal_finding':'In the measured setup, permitting private listen after private UNIX creation and bind allowed driver initialization; missing sysfs/optional config and denied setsockopt remained unchanged.','seven_case_inference_run':False,'model_weights_mounted':False,'verified_model_loader':False}
if __name__=='__main__':print(json.dumps(run(),sort_keys=True,ensure_ascii=False))
