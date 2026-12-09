"""Independent stdlib-only paper audit. Never connects to external services. Use -B."""
import hashlib, json, os, select, signal, sqlite3, subprocess, sys, tempfile, time
from pathlib import Path
BASE=Path(__file__).resolve().parent
SOURCE=BASE.parent/'paper_risk_retry_candidate'/'candidate.py'
sys.path.insert(0,str(SOURCE.parent))
from candidate import Paper
PYTHON=[sys.executable, '-B', str(Path(__file__).resolve())]
def insist(observed, expected, label):
    if observed!=expected:
        raise AssertionError(f'{label}: observed {observed!r}, expected {expected!r}')
def readrows(db):
    sqls=[
      "SELECT book, opening, cap, frozen FROM books ORDER BY book",
      "SELECT book,id,qty,mode,parent,result FROM decisions ORDER BY book,id",
      "SELECT book,id,qty,cumulative,terminal FROM reservations ORDER BY book,id",
      "SELECT book,id,payload FROM receipts ORDER BY book,id"]
    return [[list(r) for r in db.execute(sql)] for sql in sqls]
def expect(stage):
    state=[[['A',700,1000,0],['B',0,1000,0]],[],[],[]]
    if stage!='blank':
        state[1]=[['A','ord',90,'ordinary',None,'ALLOW']]
        state[2]=[['A','ord',90,0,0]]
    if stage=='settled':
        state[2][0][3:]=[52,1];state[3]=[['A','receipt','["ord","CANCELED",52]']]
    return state
def cmd(p,op):
    if op=='reserve': return p.attempt('A','ord',90)
    if op=='receipt': return p.observe('A','ord','receipt','CANCELED',52,fixture_authority=True)
    raise ValueError(op)
def read(path):
    # Read-only connection: no schema creation, no candidate method.
    with sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True) as db:
        db.execute('BEGIN')
        return [readrows(db),db.execute('PRAGMA integrity_check').fetchone()[0],
                db.execute('PRAGMA journal_mode').fetchone()[0]]
def one(*args):
    p=subprocess.run(PYTHON+list(args),capture_output=True,text=True,timeout=10,check=True)
    return json.loads(p.stdout)
def kill_writer(path,op,boundary):
    p=Paper(path)
    class CommitBarrier:
        def __init__(self,conn): self.conn=conn
        def __getattr__(self,key): return getattr(self.conn,key)
        def commit(self):
            if boundary=='post': self.conn.commit()
            print(json.dumps({'pid':os.getpid(),'in_transaction':self.conn.in_transaction,
                              'writer_rows':readrows(self.conn),'boundary':boundary}),flush=True)
            # Only parent of this worker kills this exact, newly started PID.
            while True: signal.pause()
    p.db=CommitBarrier(p.db)
    cmd(p,op)
    raise RuntimeError('barrier missed')
def run_crash(path,mode,op,boundary):
    with sqlite3.connect(path,isolation_level=None) as d:
        insist(d.execute('PRAGMA journal_mode='+mode).fetchone()[0],mode,'mode setup')
    p=Paper(path); p.book('A'); p.book('B',0,1000)
    start,end=('blank','open') if op=='reserve' else ('open','settled')
    if op=='receipt': insist(cmd(p,'reserve'),'ALLOW','seed')
    p.db.close()
    q=subprocess.Popen(PYTHON+['writer',path,op,boundary],stdout=subprocess.PIPE,stderr=subprocess.PIPE,text=True)
    try:
        if not select.select([q.stdout],[],[],8)[0]: raise RuntimeError('commit boundary timed out')
        raw=q.stdout.readline()
        if not raw: raise RuntimeError('writer failed: '+q.stderr.read(1200))
        m=json.loads(raw)
        insist([m['pid'],m['in_transaction'],m['writer_rows'],m['boundary']],
               [q.pid,boundary=='pre',expect(end),boundary],'writer witness')
        visible=start if boundary=='pre' else end
        # Fresh observer while writer is still alive: verify transaction visibility.
        insist(one('read',path),[expect(visible),'ok',mode],'before abrupt death, independent reader')
        q.kill();q.wait(timeout=5)
        insist(q.returncode,-signal.SIGKILL,'abrupt child death')
    finally:
        if q.poll() is None: q.kill();q.wait()
        q.stdout.close();q.stderr.close()
    # First open after death is read-write to allow rollback-journal recovery if needed,
    # without creating schema or making any application writes. Then fresh read-only.
    one('recover',path)
    insist(one('read',path),[expect(visible),'ok',mode],'after abrupt death')
    first={'reserve':'ALLOW','receipt':'CANCELED'}[op]
    replay={'reserve':'REPLAY_ALLOW','receipt':'DUPLICATE'}[op]
    labels=[one('retry',path,op),one('retry',path,op)]
    insist(labels,[first if boundary=='pre' else replay,replay],'fresh interpreter retries')
    insist(one('read',path),[expect(end),'ok',mode],'durable final state')
    return {'journal':mode,'operation':op,'killed':boundary+'-commit','writer_transaction':m['in_transaction'],'child_exit':q.returncode,'visible_after_death':visible,'retries':labels,'final_state':end}
def control(path,mode):
    with sqlite3.connect(path,isolation_level=None) as d:
        insist(d.execute('PRAGMA journal_mode='+mode).fetchone()[0],mode,'mode')
    p=Paper(path);p.book('A');p.book('B',0,1000)
    observed=[p.attempt('A','exact',300),p.attempt('A','oneover',1),p.observe('A','exact','lost','DELIVERY_UNKNOWN'),
              p.observe('A','unrecognized','unknown','CANCELED',0,fixture_authority=True)]
    p.db.close()
    observed+=one('controls_after_reopen',path)
    insist(observed,['ALLOW','DENY','NO_RELEASE','UNKNOWN_ORDER','HOLD','ALLOW','REPLAY_ALLOW','DUPLICATE',
                     [700,300,10000000],[0,999,9990000]],'control labels and balances')
    rows,integrity,journal=one('read',path)
    insist([integrity,journal],['ok',mode],'control db health')
    insist(rows,[[['A',700,1000,1],['B',0,1000,0]],[['A','exact',300,'ordinary',None,'ALLOW'],['A','frozen',1,'ordinary',None,'HOLD'],['A','oneover',1,'ordinary',None,'DENY'],['B','other',999,'ordinary',None,'ALLOW']],[['A','exact',300,0,0],['B','other',999,0,0]],[['A','unknown','["unrecognized","CANCELED",0]']]],'control durable rows')
    return {'journal':mode,'actual':observed,'integrity':integrity}
def run():
    test_hash=hashlib.sha256((BASE/'EXPECTATIONS.md').read_bytes()).hexdigest()
    insist(test_hash,'ac4b3a0d56fc8a580921e169498ceba636f7cfe6f267c0b295b180bd4932918a','oracle unchanged')
    source_hash=hashlib.sha256(SOURCE.read_bytes()).hexdigest()
    insist(source_hash,'c84c759acfe729008cd95246c1280b1f05ff169ed046fb91abf8dfb47da3c185','candidate unchanged')
    results={'oracle_sha256':test_hash,'candidate_sha256':source_hash,'sqlite':sqlite3.sqlite_version,'python':sys.version.split()[0],'crashes':[],'controls':[]}
    for mode in ('delete','wal'):
        for op in ('reserve','receipt'):
            for boundary in ('pre','post'):
                with tempfile.TemporaryDirectory() as tmp:
                    results['crashes'].append(run_crash(str(Path(tmp)/'paper.db'),mode,op,boundary))
        with tempfile.TemporaryDirectory() as tmp:
            results['controls'].append(control(str(Path(tmp)/'paper.db'),mode))
    # Oracle sensitivity controls: persisted partial-write states which must NOT pass.
    sensitivity=[]
    for name,stage,idx in [('decision without reservation','open',2),('terminal with missing receipt','settled',3)]:
        bad=expect(stage);bad[idx]=[]
        try: insist(bad,expect(stage),'sensitivity sentinel')
        except AssertionError: sensitivity.append(name+' rejected')
        else: raise AssertionError('oracle accepted '+name)
    results['oracle_sensitivity_not_candidate_mutants']=sensitivity
    print(json.dumps(results,indent=2))
if __name__=='__main__':
    a=sys.argv[1:]
    if not a: run()
    elif a[0]=='read': print(json.dumps(read(a[1])))
    elif a[0]=='writer': kill_writer(*a[1:])
    elif a[0]=='retry':
        p=Paper(a[1]); result=cmd(p,a[2]);p.db.close();print(json.dumps(result))
    elif a[0]=='recover':
        with sqlite3.connect(a[1]) as d: d.execute('select count(*) from books').fetchone()
        print('true')
    elif a[0]=='controls_after_reopen':
        p=Paper(a[1])
        out=[p.attempt('A','frozen',1),p.attempt('B','other',999),p.attempt('A','exact',300),p.observe('A','unrecognized','unknown','CANCELED',0,fixture_authority=True),p.snapshot('A'),p.snapshot('B')]
        p.db.close();print(json.dumps(out))
    else: raise ValueError(a[0])
