"""Separate-process, supervised, fixed-frontier witness; not a throughput benchmark."""
from multiprocessing import get_context
from pathlib import Path
import json,os,sqlite3,tempfile,time,hashlib
from run import Memory,explain_cell

CUT='2028-01-31T00:00:00Z'; WAIT_MS=120
def recv(p):
    if not p.poll(10):raise TimeoutError('bounded process handshake timed out')
    return p.recv()
def cell(v,q):return {'value':v,'quote':q}
def seed(path):
    m=Memory(path)
    m.apply([{'op':'add_table','table':'batches','key':['job'],'columns':[{'name':'job','type':'text'},{'name':'rate','type':'number'},{'name':'desk','type':'text'}]}])
    for sid,cut,txt in [('original','2028-01-01T00:00:00Z','price 125 cents'),('rollover',CUT,'window green'),('amendment','2028-01-15T00:00:00Z','price 145 cents')]:
        m.add(sid,cut,'paper','synthetic-print','Notice',f'Café Iris; {txt}.')
        if sid=='amendment':break  # document staged; no cell filing or claim of projection completion yet
        cols={'job':cell('Iris','Iris')}
        if sid=='original':cols['rate']=cell(125,txt)
        else:cols['desk']=cell('green',txt)
        m.file(sid,'batches',cols)
    assert m.verify()
    return m
def snapshot(m,phase):
    t=time.perf_counter_ns()
    r=m.query("SELECT row_id,rate FROM batches WHERE job='Iris'",as_of=CUT)
    assert len(r['rows'])==1,r
    rid,rate=r['rows'][0]
    x=explain_cell(m,rid,'rate',as_of=CUT)
    sid=x['supplier']['source_id']
    assert x['status']=='exact_source' and x['mode']=='inherited' and x['row_version_source']=='rollover'
    source=m.get(sid)
    span=x['span'];raw=source['body'].encode()[span['start_byte']:span['end_byte']]
    assert span['quote']==raw.decode()==f'price {int(rate)} cents' and span['span_sha256']==hashlib.sha256(raw).hexdigest()
    # "Frontier" is this isolated fixture's committed materialized state, not a trusted external checkpoint.
    versions=m.db.execute('SELECT count(*) FROM rows').fetchone()[0]
    return dict(phase=phase,during_observed_writer=phase=='staged',local_committed_row_versions=versions,value_cents=rate,supplier=sid,span=[span['start_byte'],span['end_byte']],ms=round((time.perf_counter_ns()-t)/1e6,3))
def reader(path,link):
    db=sqlite3.connect(Path(path).as_uri()+'?mode=ro',uri=True,isolation_level=None,timeout=WAIT_MS/1000)
    db.execute('PRAGMA query_only=ON');m=Memory(path,db)
    link.send({'reader_pid':os.getpid(),'query_only':db.execute('PRAGMA query_only').fetchone()[0]})
    try:
        while True:
            cmd=recv(link)
            if cmd=='end':break
            if cmd=='pin':
                db.execute('BEGIN')
                link.send(snapshot(m,'before'))
            elif cmd=='staged':
                assert db.in_transaction
                link.send(snapshot(m,'staged'))
            elif cmd=='release':
                db.rollback();link.send('released')
            elif cmd=='committed':
                db.execute('BEGIN');v=snapshot(m,'after_commit');db.rollback();link.send(v)
            else:raise RuntimeError(cmd)
    finally:db.close();link.close()
def run(path,hold):
    writer=seed(path)
    assert writer.db.execute('PRAGMA journal_mode').fetchone()[0]=='delete'
    writer.db.execute(f'PRAGMA busy_timeout={WAIT_MS}')
    ctx=get_context('spawn');a,b=ctx.Pipe();p=ctx.Process(target=reader,args=(str(path),b));p.start();b.close()
    def cmd(q):a.send(q);return recv(a)
    try:
        ready=recv(a);assert ready['reader_pid']!=os.getpid() and ready['query_only']==1
        reads=[cmd('pin')]
        writer.db.execute('BEGIN IMMEDIATE')
        writer.file('amendment','batches',{'job':cell('Iris','Iris'),'rate':cell(145,'price 145 cents')})
        assert writer.db.in_transaction
        private_view=writer.db.execute("SELECT rate FROM batches WHERE source='rollover'").fetchone()[0];assert private_view==145
        reads.append(cmd('staged')) # other process genuinely read while uncommitted, old pinned view legal
        attempts=[]
        if hold:
            t=time.perf_counter_ns()
            try:writer.db.commit()
            except sqlite3.OperationalError as e:
                assert e.sqlite_errorname=='SQLITE_BUSY' and writer.db.in_transaction,(e,writer.db.in_transaction)
                attempts.append(dict(status=e.sqlite_errorname,ms=round((time.perf_counter_ns()-t)/1e6,3)))
            else:raise AssertionError('commit succeeded while retained rollback-journal reader transaction remained open')
        assert cmd('release')=='released'
        t=time.perf_counter_ns();writer.db.commit()
        attempts.append(dict(status='committed',ms=round((time.perf_counter_ns()-t)/1e6,3)))
        reads.append(cmd('committed'))
        assert [(r['local_committed_row_versions'],r['value_cents'],r['supplier']) for r in reads]==[(2,125,'original'),(2,125,'original'),(3,145,'amendment')]
        assert writer.db.execute('SELECT count(*) FROM rows').fetchone()[0]==3 and writer.verify()
        a.send('end');p.join(10);assert p.exitcode==0,p.exitcode
        return dict(held_through_first_commit=hold,reader_process_distinct=True,reader_sqlite_uri_mode='ro',journal_mode='delete',busy_timeout_ms=WAIT_MS,
            reads_attempted=3,reads_completed=len(reads),reads_blocked_or_rejected=0,filings_attempted=1,filings_committed=1,
            private_uncommitted_carrier_cents=private_view,commit_attempts=attempts,verified_reads=reads)
    finally:
        a.close();writer.db.close()
        if p.is_alive():p.terminate();p.join(5)
if __name__=='__main__':
    results=[]
    for held in (False,True,True,False):
        with tempfile.TemporaryDirectory(prefix='og-cell-overlap-') as t:
            results.append(run(Path(t)/'paper.sqlite',held))
    print(json.dumps(results,indent=2))
