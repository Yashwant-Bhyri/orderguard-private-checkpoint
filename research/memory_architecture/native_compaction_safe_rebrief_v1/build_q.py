"""Generate one separate fictional book with no records from the first book."""
from pathlib import Path
import json,hashlib,sys
H=Path(__file__).resolve().parent;sys.path.insert(0,str(H.parents[2]/'python'))
from orderguard_memory.store import Memory
def build(out):
  out.mkdir();p=out/'Q.sqlite';m=Memory(p)
  m.add('museum-crate','2026-03-01T00:00:00Z','notice','Fictional materials desk','Status','The museum crate was inspected.')
  assert m.verify();c,h=m.db.execute('select n,hash from log').fetchone();m.db.close()
  policy=dict(scope='Q',through_n=c,through_hash=h,as_of='2026-03-02T00:00:00Z',membership={'museum-crate':'Q'})
  (out/'Q-policy.json').write_text(json.dumps(policy,indent=2)+'\n')
  print(json.dumps({'db':hashlib.sha256(p.read_bytes()).hexdigest(),'policy':hashlib.sha256((out/'Q-policy.json').read_bytes()).hexdigest(),'head':h}))
if __name__=='__main__':build(Path(sys.argv[1]))
