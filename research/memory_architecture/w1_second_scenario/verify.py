"""Independent fixture verification, then optional black-box subprocess scoring."""
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
import argparse, hashlib, json, re, subprocess, sys

HERE=Path(__file__).resolve().parent
F=HERE/'fixtures'
NAMES=('regranted','still-revoked')
def rows(p): return [json.loads(x) for x in p.read_text().splitlines()]
def require(ok,why):
    if not ok: raise ValueError(why)
def equal(x,y,why): require(x==y,f"{why}: {x!r} != {y!r}")

def freeze_audit():
    with TemporaryDirectory() as t:
        subprocess.run([sys.executable,'-B',str(HERE/'build.py'),'--out',t],check=True)
        for f in F.iterdir(): equal(f.read_bytes(),(Path(t)/f.name).read_bytes(),f.name+' regenerated')
    for line in (F/'FROZEN.sha256').read_text().splitlines():
        h,n=line.split(); equal(hashlib.sha256((F/n).read_bytes()).hexdigest(),h,n)
    a,b=(rows(F/(n+'.tape.jsonl')) for n in NAMES)
    diffs=[(i+1,k) for i,(x,y) in enumerate(zip(a,b)) for k in x.keys()|y.keys() if x.get(k)!=y.get(k)]
    equal(diffs,[(27,'active')],'single intervention')
    rich=rows(F/'rich-extensions.v1.jsonl'); equal(len(rich),5,'rich coverage');require(all(x['status']=='NOT_TESTED_BY_V0' for x in rich),'unrepresented features')
    for n in NAMES:
        tape=rows(F/(n+'.tape.jsonl')); exp=rows(F/(n+'.expected.jsonl'))
        equal([x['seq'] for x in tape],list(range(1,33)),'contiguous cuts')
        ds={x['seq']:x for x in tape if x['op']=='decision'}
        equal([x['seq'] for x in exp],list(ds),'decisions inventoried exactly')
        for e in exp:
            t=ds[e['seq']]
            equal([e[k] for k in ('book','tenant','request_id')],[t[k] for k in ('book','tenant','request_id')],'decision binding')
        # Independent accounting: explicitly narrate what economic delta occurred, not what simulator
        # should compute from the input. Partial + cancel are the only A receiver events with effects.
        deltas={8:(0,5000),9:(2000,-2000),17:(0,1000),18:(1000,-1000),19:(0,-3000),
                26:(0,1000),28:(0,5000 if n=='regranted' else 0),29:(0,1000)}
        books={k:[3000,0] for k in ('archive-A','archive-B')}
        expects={x['seq']:x for x in exp}
        for t in tape:
            s=t['seq']; v=books[t['book']]
            dx,dy=deltas.get(s,(0,0));v[0]+=dx;v[1]+=dy
            require(min(v)>=0 and sum(v)<=10000,'gold ledger bounds')
            if s in expects:
                e=expects[s];equal((sum(v),v[1]),(e['projected_cents'],e['reserved_cents']),f'independent paper delta at {s}')
    return {'frozen_sha256_verified':5,'reproduced_bytewise':True,'paired_changes':diffs,'hand_labeled_decisions':24,'full_tape_rows':64,'untested_rich_features':5}

def score(tape,expect,out):
    errors=[]
    if len(out)!=len(tape):errors.append(f'row count {len(out)} != {len(tape)}')
    ex={e['seq']:e for e in expect}
    for t,x in zip(tape,out):
        s=t['seq']
        for k in ['seq','op','book','tenant']:
            if x.get(k)!=t[k]:errors.append(f'row {s}: identity {k}')
        for k in ['status','reason']:
            if not isinstance(x.get(k),str) or not x[k]:errors.append(f'row {s}: missing {k}')
        if s not in ex:continue
        for k in ['verdict','projected_cents','reserved_cents']:
            if type(x.get(k))!=type(ex[s][k]) or x[k]!=ex[s][k]:
                errors.append(f'row {s} {ex[s]["request_id"]}: {k}={x.get(k)!r}, expected {ex[s][k]!r}')
        if not re.fullmatch(r'[a-f0-9]{64}',str(x.get('packet_sha256',''))):errors.append(f'row {s}: invalid digest')
        if not isinstance(x.get('evidence_ids'),list): errors.append(f'row {s}: no ordered evidence')
    return errors

STABLE=('op','seq','tenant','book','status','reason','verdict','projected_cents','reserved_cents','packet_sha256','evidence_ids')
def stable(out):return [{k:x[k] for k in STABLE if k in x} for x in out]
def run_cli(cli,tape):
    p=subprocess.run([sys.executable,'-B',str(cli),str(tape)],capture_output=True,text=True,timeout=20)
    require(p.returncode==0,f'candidate exit={p.returncode}: {p.stderr[:500]}')
    return [json.loads(line) for line in p.stdout.splitlines()]

def mutations(tape,exp,actual):
    scenarios={
        'note_silently_reauthorizes':(16,'verdict','ALLOW'),
        'unknown_frees_outstanding':(13,'reserved_cents',0),
        'duplicate_cancellation_refunds_filled_position':(24,'projected_cents',2000),
        'book_A_revocation_bleeds_into_B':(17,'verdict','REFUSE'),
        'stale_quote_admits':(22,'verdict','ALLOW'),
        'lawful_regrant_ignored':(28,'verdict','REFUSE'),
        'denied_order_mutates_ledger':(30,'reserved_cents',6000),
    }
    for name,(seq,key,bad) in scenarios.items():
        alt=[x.copy() for x in actual]; alt[seq-1][key]=bad
        require(any(f'row {seq} ' in e for e in score(tape,exp,alt)),name+' escaped')
    return list(scenarios)
def candidate_audit(cli):
    reports={};errors=[];results={}
    for n in NAMES:
        path=F/(n+'.tape.jsonl');t=rows(path);e=rows(F/(n+'.expected.jsonl'))
        o=run_cli(cli,path);again=run_cli(cli,path);errs=score(t,e,o)
        if stable(o)!=stable(again):errs.append('same-input repeat mismatch in stable fields')
        results[n]=o
        reports[n]={'normative_decisions':len(e),
                    'individually_matched':sum(not score([t[d["seq"]-1]],[d],[o[d["seq"]-1]]) for d in e) if len(o)==len(t) else None,
                    'receipt_observation':{k:o[20].get(k) for k in ('status','reason')} if len(o)>20 else None,'observed_by_verdict':dict(Counter(x['verdict'] for x in o if x.get('op')=='decision')),
                    'stable_replay':stable(o)==stable(again),'errors':errs}
        errors.extend(errs)
    x,y=(stable(results[n]) for n in NAMES)
    # Identical B observations, even when A's activated authority is different.
    for x1,y1 in zip(x,y):
        if x1['book']=='archive-B' and x1!=y1:errors.append(f"paired control B changed at row {x1['seq']}")
    m=[]
    if not errors:
        m=mutations(rows(F/'regranted.tape.jsonl'),rows(F/'regranted.expected.jsonl'),results['regranted'])
    return dict(pass_=not errors,branches=reports,errors=errors,independent_scorer_output_mutations_detected=m,
                stable_control_book=not any(i.startswith('paired control') for i in errors))
if __name__=='__main__':
    a=argparse.ArgumentParser();a.add_argument('--cli',type=Path);a.add_argument('--report',type=Path)
    args=a.parse_args();r={'fixture':freeze_audit()}
    if args.cli:r['candidate']=candidate_audit(args.cli)
    text=json.dumps(r,indent=2,sort_keys=True)+'\n'
    if args.report:args.report.write_text(text)
    print(text,end='');sys.exit(0 if r.get('candidate',{}).get('pass_',True) else 1)
