"""CPU-only read of exact pre-existing cache metadata. No GPU, model execution, downloads or full shard read."""
from pathlib import Path
import hashlib,json,re,os,stat
W=Path('/data_ft_7/wilson/wan2.1_robotics_research/workspaces/claude_unrelated_test_20261119/orderguard_s1');hub=W/'hf_home/hub';model=hub/'models--Qwen--Qwen3.5-9B';rev='c202236235762e1c871ad0ccb60c8ee5ba337b9a';snap=model/'snapshots'/rev
index=json.loads((snap/'model.safetensors.index.json').read_bytes());shards=sorted(set(index['weight_map'].values()));assert shards==['model.safetensors-%05d-of-00004.safetensors'%x for x in range(1,5)]
names=['config.json','model.safetensors.index.json','tokenizer_config.json','tokenizer.json','chat_template.jinja']+shards
rows=[]
for name in sorted(names):
 p=snap/name;relative=os.readlink(p);logical=Path(relative).name;r=p.resolve(strict=True);st=r.stat()
 assert relative=='../../blobs/'+logical and re.fullmatch('[a-f0-9]{40}|[a-f0-9]{64}',logical)
 assert stat.S_ISREG(st.st_mode) and (r.parent==model/'blobs' or (r.parent.parent==hub/'blobs' and r.parent.name==r.name[:2] and re.fullmatch('[a-f0-9]{64}',r.name)))
 if name in shards:digest=logical;assert len(digest)==64;basis='snapshot_blob_sha256_expected; rehash bytes in guest before use'
 else:
  raw=r.read_bytes();digest=hashlib.sha256(raw).hexdigest();basis='small-file bytes rehashed and checked against snapshot blob identity'
  assert (len(logical)==40 and hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()==logical) or (len(logical)==64 and digest==logical)
 rows.append({'file':name,'snapshot_logical_blob':logical,'resolved_blob_relative_to_hub':str(r.relative_to(hub)),'sha256':digest,'size_bytes':st.st_size,'observed_mode':format(st.st_mode&0o777,'04o'),'digest_basis':basis})
cfg=json.loads((snap/'config.json').read_bytes());tok=json.loads((snap/'tokenizer_config.json').read_bytes());assert cfg['model_type']=='qwen3_5' and 'auto_map' not in cfg and 'auto_map' not in tok
print(json.dumps({'schema':'og.synthetic.dev-cached-checkpoint/v1','revision':rev,'architecture_declared':cfg.get('architectures'),'remote_code':False,'files':rows,'shards':shards,'weight_bytes':sum(r['size_bytes'] for r in rows if r['file'] in shards),'scope':'exact local nine-file text checkpoint; no independently authenticated upstream origin claimed'},sort_keys=True,indent=2))
