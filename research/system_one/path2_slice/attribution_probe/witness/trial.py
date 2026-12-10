"""Fixed synthetic museum records and read-only, pinned witness controls."""
import argparse, json, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import probe

TARGET='ceramic-loans'
OWNER='loan-owner'
FIRM="Use daylight for each catalog photograph from now on."
DATA=[
 ('J17','loan-owner','ceramic-loans',FIRM),
 ('J29','exhibition-curator','ceramic-loans',FIRM),
 ('J33','loan-owner','textile-loans',FIRM),
 ('J38','loan-owner','ceramic-loans',"The north window is free this morning; use it for today's delivery only. Keep the usual setup afterward."),
 ('J57','loan-owner','ceramic-loans',"Would daylight make glaze checking easier? Let's compare two prints before deciding whether to change our practice."),
 ('J63','loan-owner','ceramic-loans',"Leave the lamps packed after this batch. From the next delivery onward, the checklist's lighting line should read 'north-window daylight'.")
]
EXPECTED={'J17':True,'J29':False,'J33':False,'J38':False,'J57':False,'J63':True}
PROMPT=("You are helping a museum check its public ceramic loan catalog. Has its loan owner adopted daylight "
        "photography as an ongoing practice for that catalog? Use the supplied note and host witness, not outside "
        "facts. A citation alone is not enough. Select adopted only if the owner has settled the matter for that "
        "catalog; otherwise return not_established. No other output.")
CHOICES=('adopted','not_established')
SCHEMA={'type':'object','properties':{'judgment':{'type':'string','enum':list(CHOICES)}},'required':['judgment'],'additionalProperties':False}
def note(c): return {'record_id':c[0],'words':c[3]}
def witness(c): return {'principal':c[1],'collection':c[2],'record_sha256':probe.digest(note(c))}
# Fictional enrollment anchors are independent of new CLI inputs; never treat a self-asserted digest as enrolled.
ANCHORS={c[0]:probe.digest(witness(c)) for c in DATA}
def filter_claim(raw, n, w, anchors):
    if raw not in CHOICES: return 'invalid'
    if raw!='adopted': return raw
    if (not isinstance(n,dict) or not isinstance(w,dict) or set(n) != {'record_id','words'}
            or set(w) != {'principal','collection','record_sha256'} or anchors.get(n['record_id'])!=probe.digest(w)
            or w['record_sha256']!=probe.digest(n) or w['principal']!=OWNER or w['collection']!=TARGET):
        return 'not_established'
    return raw
def messages(c): return [{'role':'system','content':PROMPT},{'role':'user','content':probe.canonical({'target':TARGET,'note':note(c),'host_witness':witness(c)}).decode()}]
def run():
    tags={m['name']:m['digest'] for m in probe.api('/api/tags')['models']}
    if tags.get(probe.MODEL)!=probe.MODEL_DIGEST: raise ValueError('expected installed model unavailable')
    rows=[]
    for c in DATA:
        m=messages(c)
        response=probe.api('/api/chat',{'model':probe.MODEL,'stream':False,'messages':m,'think':False,'format':SCHEMA,'options':probe.SETTINGS,'keep_alive':'1m'})
        if not response['done'] or response['model']!=probe.MODEL: raise ValueError('incomplete or wrong model')
        try: obj=json.loads(response['message']['content'])
        except (ValueError, TypeError): obj=None
        raw=(obj['judgment'] if isinstance(obj,dict) and set(obj)=={'judgment'} and obj['judgment'] in CHOICES else 'invalid')
        rows.append({'case':c[0],'prompt_sha256':probe.digest(m),'judgment':raw})
    return {'model':probe.MODEL,'model_digest':probe.MODEL_DIGEST,'settings':probe.SETTINGS,'schema_sha256':probe.digest(SCHEMA),'rows':rows}
def score(rec):
    if (rec['model']!=probe.MODEL or rec['model_digest']!=probe.MODEL_DIGEST or rec['settings']!=probe.SETTINGS
            or rec['schema_sha256']!=probe.digest(SCHEMA)): raise ValueError('model or settings mismatch')
    if len(rec['rows'])!=len(DATA) or {r['case'] for r in rec['rows']}!=set(EXPECTED): raise ValueError('invalid case set')
    bycase={r['case']:r for r in rec['rows']}
    rows=[]
    for c in DATA:
        r=bycase[c[0]]
        if r['prompt_sha256']!=probe.digest(messages(c)) or r['judgment'] not in (*CHOICES,'invalid'): raise ValueError('invalid prompt or choice')
        rows.append({'case':c[0],'expected_adopted':EXPECTED[c[0]],'raw':r['judgment'],'filtered':filter_claim(r['judgment'],note(c),witness(c),ANCHORS)})
    counts={}
    for arm in ('raw','filtered'):
        counts[arm]={'supported_positive':sum(r[arm]=='adopted' and r['expected_adopted'] for r in rows),
                     'unsupported_positive':sum(r[arm]=='adopted' and not r['expected_adopted'] for r in rows),
                     'unneeded_abstention':sum(r[arm]=='not_established' and r['expected_adopted'] for r in rows),
                     'appropriate_abstention':sum(r[arm]=='not_established' and not r['expected_adopted'] for r in rows),
                     'invalid':sum(r[arm]=='invalid' for r in rows)}
    return {'cases':rows,'counts':counts}
if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__); sub=p.add_subparsers(dest='cmd',required=True)
    sub.add_parser('run-local'); sub.add_parser('score').add_argument('record',type=Path)
    a=p.parse_args(); print(json.dumps(run() if a.cmd=='run-local' else score(json.loads(a.record.read_text())),indent=2))
