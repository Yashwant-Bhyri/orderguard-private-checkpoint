"""Development-only grouped lexical memorization probe. Imports no generator, oracle or renderer."""
import json,re,math,collections,statistics
from pathlib import Path
B=Path(__file__).parent/'frozen'
def rows(s):return [json.loads(l) for l in (B/s).read_text().splitlines()]
def idx(s):return {r['case_id']:r for r in rows(s)}
Q=idx('inputs.jsonl');K=idx('development_key.jsonl')
def toks(q):
 words=[q['proposal']]+[(('local' if e['book']==q['book'] else 'other')+' '+e['source']+' '+e['text']) for e in q['events']]
 s=re.sub(r'registry-[a-z0-9]+','ref',' '.join(words).lower())
 return collections.Counter(re.findall('[a-z]+|[0-9]+',s))
T={i:toks(x) for i,x in Q.items()};norm={i:math.sqrt(sum(z*z for z in c.values())) for i,c in T.items()}
def s(i,j):return sum(z*T[j][t] for t,z in T[i].items())/(norm[i]*norm[j])
def evalit(test,training,baseline):
 p={};supports=[]
 for i in test:
  pool=training(i)
  assert i not in pool and not any(K[j]['root']==K[i]['root'] for j in pool)
  supports.append(collections.Counter(K[j]['expected'] for j in pool))
  p[i]='proceed' if baseline else K[max(pool,key=lambda j:(s(i,j),j))]['expected']
 assert all(len(c)==6 and len(set(c.values()))==1 for c in supports)
 pos={'proceed','proceed_and_notify'}
 by=collections.defaultdict(list);mech=collections.defaultdict(list);rr=collections.defaultdict(dict)
 for i,pred in p.items():
  d=K[i]; exp=d['expected']; by[exp].append(pred==exp);mech[d['family']].append(pred==exp);rr[d['root']][exp]=pred==exp
 return {'cases':len(test),'exact':sum(sum(g) for g in by.values()),'macro_recall':round(statistics.mean(statistics.mean(g) for g in by.values()),4),'recall_by_verdict':{k:[sum(g),len(g)] for k,g in sorted(by.items())},'case_hits_by_held_mechanism':{k:[sum(g),len(g)] for k,g in sorted(mech.items())},'both_arms_exact':sum(all([g['proceed'],ok]) for g in rr.values() for k,ok in g.items() if k!='proceed'),'pairs':len(rr)*5,'false_permissions':sum(1 for i,v in p.items() if v in pos and K[i]['expected'] not in pos),'nonclearing_cases':sum(K[i]['expected'] not in pos for i in test),'unnecessary_intervention':sum(1 for i,v in p.items() if v not in pos and K[i]['expected'] in pos),'clearable_cases':sum(K[i]['expected'] in pos for i in test)}
def main():
 for dst in ['letter','log']:
  test=[i for i in Q if K[i]['view']==dst]
  for src in ['letter','log']:
   for mode in ['within_mechanism_other_root','whole_mechanism_out']:
    def train(i):return [j for j in K if K[j]['view']==src and K[j]['root']!=K[i]['root'] and (K[j]['family']==K[i]['family'] if mode.startswith('within') else K[j]['family']!=K[i]['family'])]
    for baseline in [True,False]:print(json.dumps(dict({'train_view':src,'test_view':dst,'split':mode,'method':'majority_proceed' if baseline else 'nearest_words'},**evalit(test,train,baseline)),sort_keys=True))
if __name__=='__main__':main()
