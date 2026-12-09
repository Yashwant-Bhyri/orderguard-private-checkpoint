"""Compile by actual source reads; no score access. Date filter precedes any bytes read. Python stdlib."""
import argparse,collections,hashlib,json,math,re
from pathlib import Path
def H(b):return hashlib.sha256(b).hexdigest()
def cb(x):return json.dumps(x,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
def words(s):
 stop=set('for of to the with and in a on as is under using it are an this or may me his we does had should from be at review now has earlier by all that there was'.split())
 return [t for t in re.findall(r'[a-z]+|\d+',s.lower()) if t not in stop]
def build_packet(base,case,tier='lexical',k=12,export=None):
 if tier not in ('full','lexical') or k<1:raise ValueError('bad retrieval settings')
 w=base/'dev'/'world'; qs=json.loads((base/'dev'/'reviews.json').read_bytes());x=next((v for v in qs if v['case_id']==case),None)
 if x is None:raise ValueError('unknown review')
 schema=json.loads((w/'source_index.json').read_bytes());idx=dict(schema['base']);branch=x['run']
 if branch!='main':idx.update(schema['overlays'][branch])
 cutoff=x['known_by'];book=x['book'];effective=x['decision_at'];root=(w/'records').resolve()
 def read(e):
  p=(w/e['relative_path']).resolve()
  if root not in p.parents:raise ValueError('invalid source path')
  bb=p.read_bytes()
  if H(bb)!=e['sha256'] or e['byte_span']!=[0,len(bb)]:raise ValueError('source digest or span mismatch')
  return bb
 grant=x['read_grant'];allowed=set()
 if grant:
  f=idx[grant['authority_id']];g=idx[grant['target_id']]
  if f['book']!=book or f['source']!='owner-signed' or f['recorded_at']>cutoff or f['effective_at']>effective or g['recorded_at']>cutoff:raise ValueError('invalid grant')
  tx=read(f).decode(); 
  if ('matched grant report '+case+' only') not in tx or ('ECHO custodian receipt '+g['id']) not in tx or g['book']!='ECHO' or g['source']!='custodian':raise ValueError('inapplicable receipt grant')
  allowed.add(g['id'])
 docs=[];bytes_read=0
 for e in idx.values():
  if e['recorded_at']>cutoff or (e['book']!=book and e['id'] not in allowed):continue
  # Earlier future-effective notices that were recorded could be visible; effective_at is not a visibility filter.
  bb=read(e);bytes_read+=len(bb);r=dict(e);raw=Path(r.pop('relative_path'))
  # Strip the physical overlay selector from all MODEL-visible references: identical logical doc paths across twins.
  r['relative_path']=str(Path('records')/Path(*raw.parts[2:]));r['text']=bb.decode();docs.append(r)
 docs.sort(key=lambda e:(e['recorded_at'],e['id']))
 if tier=='lexical':
  ts=words(x['question']);tokens=[collections.Counter(words(r['text'])) for r in docs];df={t:sum(t in c for c in tokens) for t in set(ts)};N=len(docs)
  def rank(i):
   return sum((1+math.log(tokens[i][t]))*math.log(1+(N-df[t]+.5)/(df[t]+.5)) for t in set(ts) if tokens[i][t])
  top=sorted(range(N),key=lambda i:(-rank(i),docs[i]['id']))[:k];selected=[docs[i] for i in top]
 else:selected=docs
 p={f:x[f] for f in ('case_id','book','question','known_by','decision_at')};p['records']=selected
 data=cb(p)+b'\n';stats={'case_id':case,'tier':tier,'eligible_source_versions_read':len(docs),'source_bytes_read':bytes_read,'selected':len(selected),'packet_bytes':len(data),'packet_sha256':H(data)}
 if export:
  if export.exists() and any(export.iterdir()):raise ValueError('export requires new empty directory')
  export.mkdir(parents=True,exist_ok=True)
  for e in selected:
   f=export/e['relative_path'];f.parent.mkdir(parents=True,exist_ok=True);f.write_bytes(e['text'].encode())
  (export/'packet.json').write_bytes(data)
 return p,stats
if __name__=='__main__':
 import sys
 ap=argparse.ArgumentParser();ap.add_argument('base',type=Path);ap.add_argument('case_id');ap.add_argument('--tier',choices=['full','lexical'],default='lexical');ap.add_argument('--k',type=int,default=12);ap.add_argument('--export-dir',type=Path);a=ap.parse_args()
 p,s=build_packet(a.base,a.case_id,a.tier,a.k,a.export_dir);sys.stdout.buffer.write(cb(p)+b'\n');print(json.dumps(s,sort_keys=True),file=sys.stderr)
