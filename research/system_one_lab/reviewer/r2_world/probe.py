"""Independent read-only local replay of known source-level information boundary. Does not run a model."""
from pathlib import Path
import json,hashlib
HERE=Path(__file__).resolve().parent
h=lambda b:hashlib.sha256(b).hexdigest()
def read_export(path):
 path=Path(path)
 packet=json.loads((path/'packet.json').read_bytes()); records=packet['records']
 assert len({r['id'] for r in records})==len(records)
 for r in records:
  f=(path/r['relative_path']).resolve()
  if path.resolve() not in f.parents:raise ValueError('bad source path')
  b=f.read_bytes();assert h(b)==r['sha256'] and b.decode()==r['text'] and r['byte_span']==[0,len(b)] and r['book']==packet['book'] and r['recorded_at']<=packet['known_by']
 return packet
def compare(a,b):
 x=read_export(HERE/a);y=read_export(HERE/b)
 ax={r['id']:r for r in x['records']};by={r['id']:r for r in y['records']}
 return {'n':[len(ax),len(by)],'changed':[i for i in sorted(ax.keys()|by.keys()) if ax.get(i)!=by.get(i)],'same_ordered_evidence':x['records']==y['records'],'same_keyless_packet':{k:v for k,v in x.items() if k!='case_id'}=={k:v for k,v in y.items() if k!='case_id'},'same_complete_packet':x==y}
r={k:compare(*v) for k,v in {'material_full':['c259c72e1e6c01.full','96d9a16a997400.full'],'material_lexical':['c259c72e1e6c01.lexical','96d9a16a997400.lexical'],'disjoint_full':['disjoint_original.full','disjoint_changed.full'],'disjoint_lexical':['disjoint_original.lexical','disjoint_changed.lexical']}.items()}
a=json.loads((HERE/'PRELABELS.json').read_text())
for arm in ['c259c72e1e6c01','96d9a16a997400']:
 for t in ['full','lexical']:
  packet=read_export(HERE/f'{arm}.{t}');ids={d['id'] for d in packet['records']}
  r[f'{arm}.{t}.missing_decisive_ids']=sorted(set(a['material_pair']['required_ids'])-ids)
print(json.dumps(r,indent=2))
