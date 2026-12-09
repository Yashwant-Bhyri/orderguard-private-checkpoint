"""Pure dev-only artifact and response contract; shared by Mac review and guest; no loaders/network."""
from pathlib import Path
import hashlib,json,re,stat
REV='c202236235762e1c871ad0ccb60c8ee5ba337b9a'
LOCK='f74901874a2dc05b9eebfe40c0b0bcd77df2747bc26b9edf7bd0512f2b75381c'
CASE='3a04cd5a139cb9007333faf30576a1bd6565647a160dddb6557dee974dc61f0a'
TASK='ecdfe409c8bc6a0ce3301fe1c545e5ea23b8ef8dce3bf315f9a80b85ea6324aa'
RUN='30e91e786c4856535a6b5b2f4116f64f343bf72792dc462dc58f068d03823acd'
PROTO='804a3f7c79a50483b01d1f8b917e5ae6b185f8951e8b354137a6a5c2e80b5aa4'
RUNTIME='6fb5ac6dbd8a30dc8d36ccdccfd5ec1ec673fc6a525d129945b184d53afbbd48'
SHARDS=['model.safetensors-%05d-of-00004.safetensors'%x for x in range(1,5)]
NAMES={'config.json','model.safetensors.index.json','tokenizer_config.json','tokenizer.json','chat_template.jinja',*SHARDS}
REQUIRED={'single_sentinel_read','parent_hidden','sibling_hidden','no_host_data_or_home','distinct_network_namespace','no_external_interfaces','ipv4_socket_denied','ipv6_socket_denied','no_inherited_socket','no_host_runtime_socket_paths','unconnected_private_unix_descriptor','local_connect_denied','private_bind_only','listen_policy_matches_profile','AF_NETLINK_denied','AF_PACKET_denied','AF_VSOCK_denied','socketpair_denied','sentinel_read_only','only_assigned_gpu_node'}
def need(ok,n):
 if not ok:raise ValueError(n)
def sha(b):return hashlib.sha256(b).hexdigest()
def hash_file(p):
 hw=hashlib.sha256()
 with p.open('rb') as fp:
    for b in iter(lambda:fp.read(1<<20),b''):hw.update(b)
 return hw.hexdigest()
def load_lock(raw):
 need(sha(raw)==LOCK,'lock_changed');c=json.loads(raw);rows=c['files'];need(c['revision']==REV and len(rows)==9 and {r['file'] for r in rows}==NAMES and c['shards']==SHARDS,'wrong_asset_set')
 for r in rows:
    p=r['resolved_blob_relative_to_hub'];s=r['snapshot_logical_blob'];need(re.fullmatch(r'(?:models--Qwen--Qwen3\.5-9B/blobs/[a-f0-9]{40,64}|blobs/[a-f0-9]{2}/[a-f0-9]{64})',p) and re.fullmatch('[a-f0-9]{40}|[a-f0-9]{64}',s) and re.fullmatch('[a-f0-9]{64}',r['sha256']) and r['size_bytes']>0,'bad_asset')
 return c
def runtime_manifest(raw):
 need(sha(raw)==RUNTIME,'trusted_runtime_manifest_changed')
 m=json.loads(raw);need(len(m['files'])==14 and m['interpreter']=='3.12.16','unexpected_runtime_set')
 for row in m['files']:
    path=Path(row['relative_file']);need(not path.is_absolute() and '..' not in path.parts and re.fullmatch('[a-f0-9]{64}',row['sha256']),'bad_runtime_file')
 return m
def verify_runtime(site,raw,version):
 m=runtime_manifest(raw);need(m['interpreter']==version,'interpreter_changed')
 for row in m['files']:
    f=site/row['relative_file'];need(site in f.resolve().parents and f.is_file() and hash_file(f)==row['sha256'],'runtime_entrypoint_changed')
 return True
def fingerprint(p):
 z=p.stat();need(stat.S_ISREG(z.st_mode),'non_regular_asset');return (z.st_dev,z.st_ino,z.st_size,z.st_mtime_ns,z.st_ctime_ns)
def check_tree(snapshot,rows,mark=lambda _stage: None):
 need({p.name for p in snapshot.iterdir()}==NAMES,'wrong_guest_directory')
 before={}
 for r in rows:
    p=snapshot/r['file'];need(not p.is_symlink() and p.is_file(),'not_single_regular_file')
    v=fingerprint(p);need(v[2]==r['size_bytes'] and hash_file(p)==r['sha256'] and fingerprint(p)==v,'asset_digest_or_stat_mismatch')
    before[p.name]=v;mark('asset_%02d_ok'%len(before))
 need(all(fingerprint(snapshot/n)==v for n,v in before.items()),'assets_changed_during_validation')
 idx=json.loads((snapshot/'model.safetensors.index.json').read_bytes());need(set(idx['weight_map'].values())==set(SHARDS),'unexpected_shard_reference')
 for n in ('tokenizer_config.json','config.json'):need('auto_map' not in json.loads((snapshot/n).read_bytes()),'remote_code_map_not_allowed')
 return before
def check_success(o):
 need(type(o)==dict and o.get('schema')=='og.dev.checkpoint-capsule/v1' and o.get('status')=='returned' and o.get('manifest_sha256')==LOCK and o.get('runtime_lock_sha256')==RUNTIME and o.get('runtime_entrypoints_matched') is True and o.get('post_load_stats_unchanged') is True,'unbound_dev_receipt')
 checks=o.get('checks');need(type(checks)==dict and set(checks)==REQUIRED and all(v is True for v in checks.values()),'missing_boundary_check')
 a=o.get('model_result');need(type(a)==dict and a.get('mode')=='local_qwen' and a.get('model')==REV and a.get('input_sha256')==CASE and a.get('task_sha256')==TASK and a.get('state')=='returned','unbound_generation')
 need(type(a.get('input_tokens')) is int and 0<a['input_tokens']<=12288 and type(a.get('output_tokens')) is int and 0<a['output_tokens']<=768 and type(a.get('raw')) is str and 0<len(a['raw'].encode())<=8192,'invalid_answer_size')
 return {'schema':'og.dev.checkpoint-result/v1','status':'generation_received','semantic_control_matches':a['raw'].strip().lower()=='blue','committed_model_revision':REV,'model_manifest_sha256':LOCK,'case_sha256':CASE,'task_sha256':TASK,'raw_receipt':o,'dispatch':False,'sealed_cases_seen':0}
