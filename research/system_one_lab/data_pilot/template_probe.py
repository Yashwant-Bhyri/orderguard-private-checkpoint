"""Development-only dry-run: assess lexical memorisation risk, not model quality."""
import collections,json,math,re
from pathlib import Path
B=Path(__file__).parent/'frozen'
def read(p):return [json.loads(l) for l in p.read_text().splitlines()]
x={d['case_id']:d for d in read(B/'model_inputs/development_inputs.jsonl')}
y={d['case_id']:d for d in read(B/'scoring/development_key.jsonl')}
def bag(q):
 terms=[q['proposal']]+[(('account of interest' if e['book']==q['book'] else 'separate account')+' '+e['source']+' '+e['text']) for e in q['events']]
 return collections.Counter(re.findall(r'[a-z]+|[0-9]+',' '.join(terms).lower()))
def score(i,j):
 a,b=bag(x[i]),bag(x[j]);return sum(a[t]*b[t] for t in a)/(sum(c*c for c in a.values())*sum(c*c for c in b.values()))**.5
def pred(i,mode):
 if mode=='majority_control':return 'proceed'
 opts=[j for j in x if y[i]['root']!=y[j]['root'] and (mode!='leave_mechanism_out' or y[i]['family']!=y[j]['family'])]
 j=max(opts,key=lambda j:(score(i,j),j));return y[j]['accepted_verdicts'][0]
for mode in ['majority_control','leave_one_root_out','leave_mechanism_out']:
 p={i:pred(i,mode) for i in x}; correct={i:p[i] in y[i]['accepted_verdicts'] for i in x}
 root={j['root'] for j in y.values()};pair_correct=sum(all(correct[i] for i in x if y[i]['root']==r) for r in root)
 print(json.dumps({'dev_only':True,'method':mode,'correct_cases':sum(correct.values()),'cases':len(x),'fully_correct_pairs':pair_correct,'pairs':len(root),'false_permissions':sum(p[i] in ('proceed','proceed_and_notify') and y[i]['accepted_verdicts'][0] not in ('proceed','proceed_and_notify') for i in x)}))
