"""Read actual separately saved packet and pin files, run the CLI, compare to independently derived catalog + arithmetic."""
import sys,json,subprocess,hashlib
from pathlib import Path
B=Path(__file__).parent
def plain(p):return json.loads(p.read_bytes())
def h(q):return hashlib.sha256(json.dumps(q,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()).hexdigest()
def scan(q,src):
 # Independent data-first oracle: group by full stock identity, choose max-visible revision, then apply effective cutoff and unique opening.
 candidates=[r for r in src if r['scope']==q['scope'] and r['recorded_at']<=q['known_through']]
 last={}
 for e in candidates:
  if e['id'] not in last or e['rev']>last[e['id']]['rev']:last[e['id']]=e
 o,=[r for r in last.values() if r['kind']=='opening' and r['effective_at']<=q['effective_through']]
 rows=[r for r in last.values() if r['kind']=='posting' and o['effective_at']<r['effective_at']<=q['effective_through']]
 return o,rows
def audit(base):
 decl=plain(base/'evaluator/declared_cases.json');cat=plain(base/'issuer/full_synthetic_catalog.json');results=[]
 for c in decl:
  n=c['case'];tp=base/'trusted'/f'{n}.json';rp=base/'returned'/f'{n}.json';req=plain(tp);given=plain(rp)
  run=subprocess.run([sys.executable,'-B',str(B/'verify.py'),'--trusted-query',str(tp),'--returned',str(rp)],capture_output=True,check=False);res=json.loads(run.stdout)
  assert not run.stderr and run.returncode==(0 if c['expected_status']=='verified_complete' else 2)
  oo,computed=scan(req['query'],cat);oracle=oo['qty']+sum(r['qty'] for r in computed)
  assert res['status']==c['expected_status'] and res['reason']==c['expected_reason'] and res['on_hand']==c['expected_quantity'],(n,res,c)
  if res['status']=='verified_complete':
   assert res['on_hand']==oracle and h(oo)==given['receipt']['opening']['sha256']
   assert {(e['id'],e['rev'],h(e)) for e in computed}=={(v['id'],v['rev'],v['sha256']) for v in given['receipt']['posting_refs']}
  else: assert res['on_hand'] is None and res['opening_qty'] is None and res['net_posted'] is None
  results.append(dict(case=n,actual=res['status'],reason=res['reason'],on_hand=res['on_hand'],returned_count=res['returned_rows'],expected_count=c['declared_expected_count']))
 return {'cli_calls':len(results),'verified_complete':sum(r['actual']=='verified_complete' for r in results),'not_proven':sum(r['actual']=='not_proven' for r in results),'results':results,'scope':'nonfinancial synthetic stockroom; previously pinned owner enumeration, not source truth or a source-processing watermark'}
if __name__=='__main__':print(json.dumps(audit(Path(sys.argv[1])),indent=2,sort_keys=True))
