"""Materialize raw vs guard-validated review submissions and count all intended rows.
The source is a closed, digest-pinned GPU record stream; no answer key or grader.
Nonreturned rows and malformed outputs are kept non-scoring diagnostics, not hidden.
"""
import argparse,hashlib,json
from collections import Counter
from pathlib import Path
import packet
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def main():
 p=argparse.ArgumentParser();p.add_argument('--records',type=Path,required=True);p.add_argument('--record-digest',required=True);p.add_argument('--destination',type=Path,required=True);a=p.parse_args();d=Path(__file__).parent;cases=[json.loads(l) for l in (d/'cases.jsonl').read_text().splitlines()]
 assert digest(d/'cases.jsonl')=='25ee2f0bbac68b28e4e66bdae3dd17b39c245b3a601bf71c9537fb812414c0c6'
 assert digest(a.records)==a.record_digest
 rawrows=[json.loads(l) for l in a.records.read_text().splitlines() if l.strip()]
 ids={c['case_id'] for c in cases};seen={}
 for r in rawrows:
  if r['case_id'] not in ids or r['case_id'] in seen:raise ValueError('duplicate or foreign row')
  seen[r['case_id']]=r
 a.destination.mkdir(exist_ok=False,parents=False);status=Counter();gated=[];raw=[]
 for c in cases:
  k=c['case_id'];r=seen.get(k)
  if r is None:
   v=packet.validate(c,None);v['status']='missing_not_returned';x={'case_id':k,'status':v['status'],'verdict':None,'citations':[],'explanation':''}
  else:
   v=r['validated'];g=packet.validate(c,r['decoded'])
   if v['verdict']!=g['verdict'] or v['citations']!=g['citations']:raise ValueError('receipt disagreement')
   dec=r['decoded'] if isinstance(r['decoded'],dict) else {};x={'case_id':k,'status':v['status'],'verdict':dec.get('verdict'),'citations':dec.get('citations',[]),'explanation':dec.get('explanation','')}
  raw.append(x);gated.append(v);status[v['status']]+=1
 for filename,rows in [('raw.jsonl',raw),('validated.jsonl',gated)]:
  with (a.destination/filename).open('x') as f:
   for r in rows:f.write(json.dumps(r,sort_keys=True,ensure_ascii=False)+'\n')
 meta={'scope':'18 paper cases, no key; missing and unparseable are not successful responses','planned':len(cases),'actual_returned':len(seen),'status':dict(status),'record_digest':a.record_digest,'input_digest':digest(d/'cases.jsonl'),'raw_sha256':digest(a.destination/'raw.jsonl'),'validated_sha256':digest(a.destination/'validated.jsonl')}
 (a.destination/'seal.json').write_text(json.dumps(meta,sort_keys=True,indent=2)+'\n');print(json.dumps(meta,sort_keys=True))
if __name__=='__main__':main()
