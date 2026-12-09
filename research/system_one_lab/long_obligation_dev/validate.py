"""Independent of the builder/reader: score committed author-DEV calibration; scan public byte provenance."""
import collections,hashlib,json
from pathlib import Path
B=Path(__file__).parent
def h(b):return hashlib.sha256(b).hexdigest()
def obj(p):return json.loads(p.read_bytes())
def check():
 root=B/'frozen';world=root/'custody/world';pub=B/'public_inputs';res=B/'calibration';gold=obj(root/'scoring/dev_expected.json');pfile=res/'predictions.jsonl'
 assert h(pfile.read_bytes())==(res/'predictions.sha256').read_text().strip()
 preds={a['case_id']:a['prediction'] for a in (json.loads(l) for l in pfile.read_text().splitlines())};met={s['case_id']:s for s in obj(pub/'manifest.json')}
 assert set(preds)==set(met)==set(g['case_id'] for g in gold)
 score=collections.Counter();wrong=[];facts=[]
 for g in gold:
  i=g['case_id'];path=pub/i/'packet.json';q=obj(path);r=preds[i];s=met[i];visible={e['id']:e for e in q['records']}
  assert len(visible)==len(q['records'])==s['selected_source_versions'] and s['packet_sha256']==h(path.read_bytes())
  assert all('verdict' not in e and e['recorded_at']<=q['known_by'] and e['book']==q['book'] for e in q['records'])
  for e in q['records']:
   raw=(pub/i/e['relative_path']).read_bytes();assert h(raw)==e['sha256'] and raw.decode()==e['text'] and len(raw)==e['byte_span'][1] and e['byte_span'][0]==0
  for cit in g['citations']:
   e=visible[cit['id']];lo,hi=cit['byte_span'];txt=e['text'].encode();assert h(txt)==cit['sha256'] and 0<=lo<hi<=len(txt)
  for k in ['verdict','recipient_final','release_valid','reusable_units']:
   score[k]+=int(g[k]==r[k])
   if g[k]!=r[k]:wrong.append((i,k))
  score['all_reference_ids']+=int(set(g['witness_ids'])<=set(r['citations'])<=set(visible))
  # A second restricted narrative money calculation. Strip punctuation, no generator or expected amounts.
  if q['book']=='LANTERN':
   import re
   cash=next(e['text'] for e in q['records'] if e['source']=='fund-ledger')
   opening=int(re.search(r'Funding entry: ([\d,]+)',cash)[1].replace(',',''))
   pay=int(re.search(r'payment obligation is ([\d,]+)',cash)[1].replace(',',''))
   eligible=residual=opening-pay
   assert residual==10000 and r['reusable_units'] in (0,residual)
  facts.append((i,len(visible)))
 return dict(reference_grade_defined_by_author=True,distinct_requests=len(preds),offered_record_occurrences=sum(n for i,n in facts),score=dict(score),disagreements=wrong,external_model_calls=0,human_labels=0)
if __name__=='__main__':print(json.dumps(check(),indent=2))
