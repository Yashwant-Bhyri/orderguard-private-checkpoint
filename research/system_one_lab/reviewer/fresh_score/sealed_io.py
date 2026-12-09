"""Read completed submission only after externally supplied digest, rejecting duplicate row IDs."""
from hashlib import sha256
from pathlib import Path
import json
ROOT=Path(__file__).resolve().parents[2]
SEALS={
'fresh_author_r1/inputs/cases.jsonl':'25ee2f0bbac68b28e4e66bdae3dd17b39c245b3a601bf71c9537fb812414c0c6',
'reviewer/fresh_review/S1R_INDEPENDENT.jsonl':'02195d9504952a4a66237513537c41eadb11bde22c317dac698be242ea71a63f',
'fresh_author_r1/sealed/pairs.jsonl':'c2e9da28993b6e8615d6309d93b197ca29cc336c9537422d682bb20e951e7fa5'}
def sealed(path,expected):
    b=Path(path).read_bytes()
    if len(expected)!=64 or sha256(b).hexdigest()!=expected:raise ValueError('bad seal')
    return b
def unique(rows):
    d={}
    for r in rows:
        k=r['case_id']
        if k in d:raise ValueError('duplicate submission ID')
        d[k]=r
    return d
def references():
    cs,gs,ps=(list(map(json.loads,sealed(ROOT/k,v).splitlines())) for k,v in SEALS.items())
    c,g=unique(cs),unique(gs)
    if len(c)!=18 or c.keys()!=g.keys() or len(ps)!=9:raise ValueError('wrong reference set')
    return c,g,ps
