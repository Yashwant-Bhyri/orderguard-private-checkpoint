"""Reader of actual source files. Does not import builder, finite reader or scorer."""
import argparse,hashlib,json,sys
from pathlib import Path
def H(x):return hashlib.sha256(x).hexdigest()
def cb(x):return json.dumps(x,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
def packet(base,case_id,out=None):
 qs=json.loads((base/'custody/reviews.json').read_bytes());q=next(q for q in qs if q['case_id']==case_id)
 s=base/'custody/world';ix=json.loads((s/'index.json').read_bytes());items=dict(ix['base']);items.update(ix['overlays'].get(q['version'],{}));rr=[]
 for row in items.values():
  m=row['metadata']
  if m['book']!=q['book'] or m['recorded_at']>q['known_by']:continue
  p=(s/row['storage']).resolve()
  if (s/'bodies').resolve() not in p.parents:raise ValueError('outside fixture')
  b=p.read_bytes()
  if H(b)!=m['sha256'] or [0,len(b)]!=m['byte_span']:raise ValueError('source byte mismatch')
  rr.append(dict(m,text=b.decode('utf-8')))
 rr.sort(key=lambda m:(m['recorded_at'],m['id']))
 obj={k:q[k] for k in ['case_id','book','known_by','decision_at','question']};obj['records']=rr
 buf=cb(obj)+b'\n'
 if out:
  if out.exists() and any(out.iterdir()):raise ValueError('empty output path required')
  out.mkdir(parents=True,exist_ok=True)
  for m in rr:
   p=(out/m['relative_path']).resolve()
   if out.resolve() not in p.parents:raise ValueError('invalid relative name')
   p.parent.mkdir(parents=True,exist_ok=True);p.write_bytes(m['text'].encode())
  (out/'packet.json').write_bytes(buf)
 return obj,{'case_id':case_id,'selected_source_versions':len(rr),'source_text_bytes':sum(len(r['text'].encode()) for r in rr),'packet_bytes':len(buf),'packet_sha256':H(buf)}
if __name__=='__main__':
 ap=argparse.ArgumentParser();ap.add_argument('base',type=Path);ap.add_argument('case');ap.add_argument('--export-dir',type=Path);a=ap.parse_args()
 q,stat=packet(a.base,a.case,a.export_dir);sys.stdout.buffer.write(cb(q)+b'\n');print(json.dumps(stat,sort_keys=True),file=sys.stderr)
