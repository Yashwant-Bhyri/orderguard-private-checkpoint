"""Issuer of *synthetic externally pinned* test catalogs only; does not compute expected API outcomes."""
from pathlib import Path
import hashlib,json,sys
D=Path(__file__).resolve().parent;ROOT=D.parents[3];sys.path.insert(0,str(ROOT/'python'))
from orderguard_memory import Memory
h=lambda x:hashlib.sha256(x).hexdigest()
enc=lambda x:json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':'))
SCOPE='T0/A';CAT='fixture/catalog'
def make(p, mode):
 # Source body is deliberately multi-byte, repeated, and includes CRLF in the nominated *second* occurrence.
 s=json.loads((D/'frozen/independent.json').read_text())['semantic_test_design']
 mem=Memory(p);vers=[]
 for k,doc in enumerate((s['source_old'],s['source_late'])):
  quote=doc['bytes_utf8'].encode();prefix='文档:\n'.encode()+quote+'再次: '.encode();body=prefix+quote+b'[end]';sid=doc['local_id'];rev='v1' if k==0 else 'v2'
  if mode!='missing' or not k:
   mem.add(sid,'2026-01-01' if not k else '2026-01-03','memory-evidence-source-v1','T1/B' if k and mode=='bad_origin' else SCOPE,'Generated isolated fixture',body.decode())
  # current version of catalog recognises only equal-interval correction chains. Keep exact independent product case separate.
  lo=(10 if mode!='moving_boundary' else doc['valid_from'])
  vers.append(dict(key='limit',revision=rev,previous='v1' if k else None,known_from=doc['known_seq'],valid_from=lo,valid_until=90,deps=[],
      pointer=dict(source_id=sid,source_sha256=h(body),start=len(prefix),end=len(prefix)+len(quote),span_sha256=('f'*64 if k and mode=='bad_span' else h(quote)))))
 catalog=dict(schema='orderguard.memory.pinned-catalog/v1',scope=SCOPE,through_cut=4,revisions=vers)
 cat=enc(catalog)
 if mode!='legacy':mem.add(CAT,'2026-01-04','memory-evidence-catalog-v1',SCOPE,'Local scope catalog',cat)
 assert mem.verify();mem.db.close()
 return dict(snapshot_sha256=h(p.read_bytes()),scope=SCOPE,catalog_id=None if mode=='legacy' else CAT,catalog_sha256=None if mode=='legacy' else h(cat.encode()))
if __name__=='__main__':
 assert h((D/'frozen/independent.json').read_bytes())=='2e4a82bd3967d9dd4fa8eb0d9dfded9151c207ec39554df313335b51bc784bb9'
 out=D/'generated';out.mkdir(exist_ok=False);pins={}
 for mode in ('equal_interval','moving_boundary','bad_origin','bad_span','missing','legacy'):pins[mode]=make(out/(mode+'.sqlite'),mode)
 (out/'pins.json').write_text(json.dumps(pins,sort_keys=True,indent=2)+'\n');print('created',len(pins),'disposable test stores')
