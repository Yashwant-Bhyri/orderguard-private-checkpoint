"""Structural validation only; no API, model, or project-code dependency."""
import json
from pathlib import Path
from datetime import datetime
from collections import Counter

BASE = Path(__file__).resolve().parent
def rows(name):
    return [json.loads(line) for line in (BASE / name).read_text(encoding='utf-8').splitlines()]
def need(p, why):
    if not p: raise ValueError(why)
def index(items):
    keys = [x['case_id'] for x in items]
    need(len(keys) == len(set(keys)), 'duplicate ID')
    return dict(zip(keys, items))
def when(s):
    need(s.endswith('Z'), 'non-UTC timestamp')
    return datetime.fromisoformat(s[:-1]+'+00:00')

cases=index(rows('inputs/cases.jsonl'))
key=index(rows('sealed/author_key.jsonl'))
pairs=rows('sealed/pairs.jsonl')
labels={'proceed','proceed_and_notify','revise','investigate','ask_owner','hold'}
need(len(cases)==18 and len(pairs)==9 and cases.keys()==key.keys(), 'coverage')
need(len({p['root'] for p in pairs})==len(pairs), 'duplicate root')
seen=Counter()
span_n=0
for cid,c in cases.items():
    need(len(cid)==8 and set(cid)<=set('0123456789abcdef'), 'nonopaque id')
    need(set(c)=={'case_id','review_at','proposal','evidence'}, 'case-only schema')
    evidence=c['evidence']
    cut=when(c['review_at'])
    need(all(set(e)=={'id','received_at','source','text'} for e in evidence), 'record-only schema')
    ts=[when(e['received_at']) for e in evidence]
    need(ts==sorted(ts) and len(ts)==len(set(ts)) and all(t<=cut for t in ts), 'record order/visibility')
    docs={e['id']:e for e in evidence}
    need(len(docs)==len(evidence) and all(e['source'] and e['text'] for e in evidence), 'document integrity')
    need(all('[[' not in e['text'] and ']]' not in e['text'] for e in evidence), 'unexpanded intervention')
    k=key[cid]
    need(k['author_verdict'] in labels and k['decision_note'] and k['distinction'], 'provisional judgment')
    need(len({s['evidence_id'] for s in k['support']})>=2,'insufficient evidence records')
    for s in k['support']:
        a,b,quote=s['start'],s['end'],s['quote']
        t=docs[s['evidence_id']]['text']
        need(0<=a<b<=len(t) and t[a:b]==quote, 'invalid exact quote or offset')
        span_n+=1
for p in pairs:
    x,y=p['baseline_id'],p['intervention_id']
    need(x!=y and p['before']!=p['after'], 'degenerate pair')
    seen.update([x,y])
    a,b=cases[x],cases[y]
    need(a['review_at']==b['review_at'] and a['proposal']==b['proposal'], 'unheld question')
    need(len(a['evidence'])==len(b['evidence']), 'record count mismatch')
    diffs=[]
    for e,f in zip(a['evidence'],b['evidence']):
        if e==f: continue
        need({k:e[k] for k in e if k!='text'}=={k:f[k] for k in f if k!='text'}, 'provenance mismatch')
        diffs.append(e['id'])
        need(e['text']==p['prefix']+p['before']+p['suffix'] and f['text']==p['prefix']+p['after']+p['suffix'], 'undeclared edit')
    need(diffs==[p['evidence_id']] and p['field']=='text', 'pair differs in more than one record')
    relation='invariant' if key[x]['author_verdict']==key[y]['author_verdict'] else 'switch'
    need(p['expected_relation']==relation, 'inconsistent pair relationship')
need(set(seen)==set(cases) and set(seen.values())=={1}, 'pair partition')
need(set(k['author_verdict'] for k in key.values())==labels, 'coverage of dispositions')
print(json.dumps({'pass':True,'roots':len(pairs),'inputs':len(cases),'source_records':sum(len(c['evidence']) for c in cases.values()),'verified_reference_spans':span_n,'structural_checks':['opaque input IDs','label-free input schema','matched key population','chronology and cutoff','unique source records','exact evidence offsets','one declared change per pair','pair partition','author key internal consistency'],'scope':'structure only'},sort_keys=True,indent=2))
