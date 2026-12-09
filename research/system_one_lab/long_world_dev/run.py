"""Separately run and freeze predictions, then score using DEV authored key. Baseline has no grading access."""
import json,sys
from pathlib import Path
from compile import build_packet,cb,H
from baseline import decide
def stage(base,dir):
 if dir.exists() and any(dir.iterdir()):raise ValueError('empty output directory needed')
 dir.mkdir(parents=True,exist_ok=True); reviews=json.loads((base/'dev/reviews.json').read_bytes())
 pred=[];man=[]
 for c in reviews:
  for tier in ['lexical','full']:
   p,m=build_packet(base,c['case_id'],tier,12)
   limit=(m['selected']==m['eligible_source_versions_read']); v=decide(p,limit)
   pred.append({'case_id':p['case_id'],'tier':tier,'selected_ids':[r['id'] for r in p['records']],'prediction':v});man.append(m)
 for n,arr in [('predictions',pred),('packet_manifest',man)]: (dir/f'{n}.jsonl').write_bytes(b''.join(cb(x)+b'\n' for x in arr))
 (dir/'predictions.sha256').write_text(H((dir/'predictions.jsonl').read_bytes())+'\n')
def score(base,dr):
 pp=dr/'predictions.jsonl';assert H(pp.read_bytes())==(dr/'predictions.sha256').read_text().strip()
 keys={v['case_id']:v for v in json.loads((base/'dev/scoring/expected.json').read_bytes())};ws=base/'dev/world'
 buckets={};lines=[]
 for l in pp.read_text().splitlines():
  row=json.loads(l);g=keys[row['case_id']];y=row['prediction'];ids=set(row['selected_ids']);gs=g['necessary_evidence_groups']; got=sum(any(i in ids for i in group) for group in gs)
  # All support spans are checked against actual source bytes, not just IDs.
  for group in g['support']:
   for ref in group:
    b=(ws/ref['relative_path']).read_bytes();i,j=ref['byte_span'];assert H(b)==ref['sha256'] and 0<=i<j<=len(b)
  v=y['verdict'];verdict=v==g['expected_verdict'];num=y['fields']==g['fields'];cited=set(y['evidence_ids']);proof=all(any(i in cited for i in group) for group in gs)
  rr={'case':g['dev_tag'],'case_id':row['case_id'],'tier':row['tier'],'required_groups':len(gs),'retrieved_groups':got,'retrieved_all':got==len(gs),'reader_replied':v!='not_enough_evidence_for_rule','verdict_ok':verdict,'fields_ok':num,'verdict_fields_all_cites_ok':verdict and num and proof}
  lines.append(rr);buckets.setdefault(row['tier'],[]).append(rr)
 out={}
 for tier,rs in buckets.items():
  out[tier]={'review_packets_scored':len(rs),**{k:sum(r[k] for r in rs) for k in ['required_groups','retrieved_groups','retrieved_all','reader_replied','verdict_ok','verdict_fields_all_cites_ok']}}
 (dr/'dev_scoring.json').write_bytes(cb({'counts':out,'rows':lines})+b'\n');print(json.dumps(out,indent=2))
if __name__=='__main__':
 mode,base,d=sys.argv[1:];(stage if mode=='predict' else score)(Path(base),Path(d))
