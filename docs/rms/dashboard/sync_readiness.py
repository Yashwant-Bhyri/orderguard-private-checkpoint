"""Embed the reviewed, fixed-schema founder snapshot. No HTTP route, private-file browsing or host restart."""
from pathlib import Path
import argparse,json,math,re
ROOT=Path(__file__).resolve().parent
SCALARS=('schema','as_of','mvp_score','mvp_max','production_target','hardening_earned','hardening_max','scope_note')
COMPONENT=('id','name','weight','tier','earned','works','next','evidence')
HARDENING=('name','weight','earned','next')
RUBRIC=('tier','label','definition')
def choose(item,keys):
    if not isinstance(item,dict):raise ValueError('invalid row')
    return {k:item[k] for k in keys}
def number(x):
    return type(x) in (int,float) and math.isfinite(x)
def text_ok(x):
    return isinstance(x,str) and bool(x.strip()) and len(x)<=1900 and '\x00' not in x
def validate(d):
    if not all(text_ok(d[k]) for k in ('schema','as_of','scope_note')):raise ValueError('summary text')
    if not(d['mvp_max']==100 and d['hardening_max']==50 and d['production_target']==150):raise ValueError('scale')
    if not(0<=d['mvp_score']<=100 and 0<=d['hardening_earned']<=50):raise ValueError('score range')
    if len(d['components'])!=15 or len({c['id'] for c in d['components']})!=15:raise ValueError('exactly 15 unique components required')
    for group,earned,maximum in [('components','mvp_score',100),('hardening','hardening_earned',50)]:
        rows=d[group]
        if not all(number(r['weight']) and number(r['earned']) and 0<=r['earned']<=r['weight'] for r in rows):raise ValueError('invalid weight/earned')
        if abs(sum(r['weight'] for r in rows)-maximum)>.011 or abs(sum(r['earned'] for r in rows)-d[earned])>.11:raise ValueError('weight/credit totals disagree')
    for r in d['components']:
        if not all(text_ok(r[k]) for k in ('id','name','works','next','evidence')):raise ValueError('component text')
    for r in d['hardening']:
        if not all(text_ok(r[k]) for k in ('name','next')):raise ValueError('hardening texts')
    for r in d['rubric']:
        if not all(text_ok(r[k]) for k in ('label','definition')):raise ValueError('rubric texts')
    if not all(type(row['tier']) in (str,int,float) for row in d['components']+d['rubric']):raise ValueError('tier')
    cp=d['next_checkpoint']
    if not text_ok(cp['title']) or not text_ok(cp['why']) or not cp['proof'] or not all(text_ok(x) for x in cp['proof']):raise ValueError('next checkpoint')
    return d
def render(obj):
    d=choose(obj,SCALARS)
    for k,fields in [('components',COMPONENT),('hardening',HARDENING),('rubric',RUBRIC)]:
        d[k]=[choose(item,fields) for item in obj[k]]
    d['next_checkpoint']=cp=choose(obj['next_checkpoint'],('title','why','proof'))
    if isinstance(cp['proof'],str):cp['proof']=[cp['proof']]
    if not isinstance(cp['proof'],list):raise ValueError('proof')
    # Exclude extra fields even if supplied. Inert text must not terminate its script element.
    return json.dumps(validate(d),ensure_ascii=True,separators=(',',':'),allow_nan=False).replace('<',r'\u003c').replace('>',r'\u003e').replace('&',r'\u0026')
def main():
    ap=argparse.ArgumentParser(description=__doc__);ap.add_argument('--check',action='store_true');args=ap.parse_args()
    raw=(ROOT/'readiness.json').read_bytes()
    if len(raw)>156000:raise ValueError('snapshot exceeds size limit')
    block=render(json.loads(raw));p=ROOT/'index.html';prior=p.read_text()
    marker=r'(<script type="application/json" id="readiness-snapshot">).*?(</script>)'
    matches=list(re.finditer(marker,prior,flags=re.S))
    if len(matches)!=1:raise ValueError('expected one inert readiness block')
    desired=re.sub(marker,lambda m:m[1]+block+m[2],prior,flags=re.S)
    if args.check and desired!=prior:raise SystemExit('Readiness snapshot has changed. Run sync_readiness.py.')
    if not args.check and desired!=prior:
        from tempfile import NamedTemporaryFile
        import os
        with NamedTemporaryFile(mode='w',dir=ROOT,prefix='.fieldnotes-ready-',delete=False) as tmp:tmp.write(desired);t=Path(tmp.name)
        try:t.chmod(p.stat().st_mode & 0o777);os.replace(t,p)
        finally:t.unlink(missing_ok=True)
    print('Readiness data matches the embedded public-to-localhost field list.')
if __name__=='__main__':main()
