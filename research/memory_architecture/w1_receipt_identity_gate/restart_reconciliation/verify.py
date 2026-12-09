"""Independent SQL observations before/after clean process restarts; no imports from receiver/consumer."""
from pathlib import Path
import sqlite3,json,sys,hashlib,subprocess,tempfile
HERE=Path(__file__).resolve().parent
def read(p,sql):
    c=sqlite3.connect(p.resolve().as_uri()+'?mode=ro',uri=True)
    try:return c.execute(sql).fetchall()
    finally:c.close()
def worker(prog,*args):
    r=subprocess.run([sys.executable,'-B',str(HERE/prog),*map(str,args)],check=True,capture_output=True)
    return json.loads(r.stdout)
def scenario(h,entry):
    case,decision,state,nconfirmed,ns,ne=entry
    c=h/'caller.db';r=h/'receiver.db';seed=worker('setup_fixture.py',h,case)
    expectA=lambda:read(c,"SELECT state,reserved_cents FROM jobs WHERE book='A'")[0]
    assert expectA()==('unresolved',2000)
    start=read(r,'SELECT n,book,req,digest FROM effects ORDER BY n')
    assert len(start)==1 and start[0][1]=='A'
    observed=[]
    for _ in range(2):
        out=worker('recovery.py',c,h/'delivered.json');observed.append(out)
        assert out['decision']==decision and expectA()==(state,2000)
        assert read(c,"SELECT count(*) FROM sends WHERE book='A'")==[(ns,)]
        assert len(read(c,'SELECT * FROM confirmations'))==nconfirmed
        assert read(r,'SELECT n,book,req,digest FROM effects ORDER BY n')==start and len(start)==ne
    assert len({seed['pid'],*[o['pid'] for o in observed]})==3
    assert [r[0] for r in read(c,'SELECT decision FROM observations ORDER BY rowid')]==[decision]*2
    confirm=read(c,'SELECT ref,receipt_sha FROM confirmations')
    if confirm:
        rec=json.loads((h/'delivered.json').read_text())['receipt']
        assert confirm==[(f'mock-source-1/{start[0][0]}',hashlib.sha256(json.dumps(rec,sort_keys=True,separators=(',',':')).encode()).hexdigest())]
    worker('setup_fixture.py',h,'clean_B')
    assert read(r,'SELECT book,count(*) FROM effects GROUP BY book ORDER BY book')==[('A',1),('B',1)]
    assert read(c,'SELECT book,count(*) FROM sends GROUP BY book ORDER BY book')==[('A',1),('B',1)]
    assert expectA()==(state,2000) and read(c,"SELECT state FROM jobs WHERE book='B'")==[('confirmed',)]
    return {'case':case,'result':decision,'A_state':state,'A_confirmations':nconfirmed,'A_dispatches':1,'A_effects':1,
     'A_reserved_cents':2000,'B_effects':1,'B_dispatches':1,'repeat_lookup_observations':2,'receiver_unchanged_by_recovery':True,'new_caller_pids_checked':True}
def main():
    gold=(HERE/'expected.json').read_bytes()
    assert hashlib.sha256(gold).hexdigest()==(HERE/'EXPECTED.sha256').read_text().split()[0]
    rows=[]
    for entry in json.loads(gold)['cases']:
        with tempfile.TemporaryDirectory(dir=HERE) as td:rows.append(scenario(Path(td),entry))
    print(json.dumps({'scope':'offline pinned paper snapshot, no integration','rows':rows},indent=2,sort_keys=True))
if __name__=='__main__':main()
