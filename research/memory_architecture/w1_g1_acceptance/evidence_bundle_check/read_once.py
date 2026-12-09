"""One public call in fresh Python interpreter. No writer APIs, routing code or providers."""
from pathlib import Path
import json,sys
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parents[3]/'python'))
from orderguard_memory.evidence_bundle import CatalogPin,ClaimRequest,read_evidence_bundle
x=json.load(sys.stdin);raw=Path(x['db']).read_bytes()
r=read_evidence_bundle(raw,CatalogPin(**x['pin']),tuple(ClaimRequest(*q) for q in x['requests']),valid_at=x['valid'],known_cut=x['known'])
print(json.dumps(r,ensure_ascii=False,sort_keys=True))
