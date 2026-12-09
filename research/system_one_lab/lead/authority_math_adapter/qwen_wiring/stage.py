"""CPU only. Preserve both old model inputs byte-semantically, adding one typed advisory field."""
from pathlib import Path
import json,hashlib
dest=Path(__file__).resolve().parent;old=dest.parents[1]/'long_r2/qwen_run';src=dest.parent
def h(x):return hashlib.sha256(x).hexdigest()
def verify(p,expected):
 b=p.read_bytes()
 if h(b)!=expected:raise ValueError('wrong artifact '+p.name)
 return b
rows=[json.loads(l) for l in verify(old/'cases.jsonl','6d3a13cf915f6de2425e9e4b6b13572897d8f499a6df3592e6c95c6f705e17b6').splitlines()][:2]
wire=[json.loads(l) for l in verify(src/'model_packets.jsonl','34acfcdeba267c5f34d3100da5e859a54cf92487eebe369bb330fab8c0ff00f3').splitlines()]
out=[];bindings={}
assert len(rows)==len(wire)==2
for raw,x in zip(rows,wire):
 assert raw['case_id']==x['case_id'];key=raw['case_id'];p=x['packet'];c=p['checked']
 payload={'unit_checked_facts':c['numbers'],'source_ledger':c['trace'],'request':p['request'],'source_links':c['source_links'],'limits':p['limits']}
 # No advice, model verdict, expected disposition, score, or declared approval in this new field.
 new=json.loads(json.dumps(raw));new['proposal']['independently_checked_facts']=payload
 former=json.loads(json.dumps(new));former['proposal'].pop('independently_checked_facts');assert former==raw
 bindings[key]=x['packet_sha256']
 out.append(json.dumps(new,sort_keys=True,ensure_ascii=False)+'\n')
(dest/'cases.jsonl').write_text(''.join(out));(dest/'bindings.json').write_text(json.dumps(bindings,sort_keys=True,indent=2)+'\n')
