"""Opt-in, serialized, offline comparison on disposable fictional SQLite stores."""
from pathlib import Path
from collections import Counter,defaultdict
from datetime import datetime,timedelta
import hashlib,json,math,os,platform,sqlite3,statistics as st,sys,tempfile,time

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/'python'))
from orderguard_memory import Memory,explain_cell
from orderguard_memory.store import Rejected,DDL,CELL_DDL
JOBS=8; DEPTHS=(12,48); REPS=3
def at(d,half=False): return (datetime(2028,1,1)+timedelta(days=d,hours=12*half)).isoformat()+'Z'
def sha(b):return hashlib.sha256(b).hexdigest()
def dist(x):
    xs=sorted(x);a={'n':len(x),'p50_ms':round(st.median(xs)/1e6,4),'total_ms':round(sum(xs)/1e6,3)}
    if len(xs)>=100:a['p95_ms']=round(xs[math.ceil(.95*len(xs))-1]/1e6,4)
    return a
def one(td,mode,depth,diagnose=False):
    p=Path(td)/'paper.sqlite'
    if mode=='legacy':
        # SQL equivalent to pre-tracking schema, built before opening the writer;
        # no current or populated database is downgraded, and no writer monkeypatch.
        tail=CELL_DDL+';';assert DDL.endswith(tail)
        with sqlite3.connect(p) as old:old.executescript(DDL[:-len(tail)])
        old.close()
    m=Memory(p)
    expected_tracking=mode=='tracked'
    assert bool(m.db.execute("SELECT 1 FROM sqlite_schema WHERE name='cell_sources_v1'").fetchone())==expected_tracking
    m.apply([{'op':'add_table','table':'print_jobs','key':['job'],'columns':[{'name':n,'type':t} for n,t in [('job','text'),('batch_units','number'),('unit_cents','number'),('desk_note','text')]]}])
    source={}; row={}; counts=Counter();obs=Counter();samples=defaultdict(list)
    mid=3*depth//4
    trace=[]
    def timed(k,f,*a,**kw):
        t=time.perf_counter_ns()
        result=f(*a,**kw)
        samples[k].append(time.perf_counter_ns()-t)
        return result
    def labels(j,d=None):
        name=f'Bindery-{j:02d}';sid='paper/'+name+'/'
        return name,sid
    def doc(j,d,kind):
        name,sid=labels(j)
        sid+= 'brief' if kind=='initial' else 'late' if kind=='retro' else f'memo-{d:02d}'
        cols={'job':(name,name)};clock=at(d,kind=='retro')
        if kind=='initial':cols['batch_units']=(200+j,f'print run of {200+j} units')
        if kind in ('initial','forward','retro'):
            cents={'initial':110,'forward':170,'retro':140}[kind]+j
            cols['unit_cents']=(cents,f'price {cents} cents per unit')
        if kind in ('routine','forward'):
            note=f'time slot {d:02d}';cols['desk_note']=(note,note)
        body='Fictional café desk — '+('; '.join(q for v,q in cols.values()))+'.'
        source[sid]=(body,cols)
        vals={k:dict(value=v,quote=q) for k,(v,q) in cols.items()}
        timed('add',m.add,sid,clock,'paper','synthetic-print','Planning note',body)
        rid=timed('file_'+kind,m.file,sid,'print_jobs',vals)
        assert rid not in row.values()
        row[sid]=rid
        counts['accepted_'+kind]+=1
    def ask(j,d,col,late):
        name,prefix=labels(j);cut=at(d)
        expected=prefix+('brief' if col=='batch_units' or d<2 else (f'memo-{mid:02d}' if d>=mid else 'late' if late else 'brief'))
        body,cols=source[expected];val,q=cols[col]
        t=time.perf_counter_ns()
        r=timed('query_locate',m.query,f"SELECT row_id,{col} FROM print_jobs WHERE job='{name}'",as_of=cut)
        assert len(r['rows'])==1 and not r['more']
        rid,actual=r['rows'][0]
        ans=timed('explain_cell',explain_cell,m,rid,col,as_of=cut)
        samples['query_then_explain'].append(time.perf_counter_ns()-t)
        # Independent author-known literal including non-ASCII prefix + new subject, never read back as oracle.
        assert rid==row[prefix+('brief' if d==0 else f'memo-{d:02d}')]
        assert actual==ans['filed_value']
        if actual!=val:obs['incorrect_numeric_at_cut']+=1
        else:obs['correct_numeric_at_cut']+=1
        if mode=='tracked':
            supp,sp=ans['supplier'],ans['span'];raw=body.encode();qraw=q.encode()
            assert actual==val and ans['status']=='exact_source' and supp['source_id']==expected
            assert (supp['attesting_row_id'],sp['field'],sp['start_byte'],sp['end_byte'])==(row[expected],'body',raw.index(qraw),raw.index(qraw)+len(qraw))
            assert (sp['quote'],sp['field_sha256'],sp['span_sha256'])==(q,sha(raw),sha(qraw))
            obs['exact_original_match']+=1
            if rid!=row[expected]:obs['matched_through_carrier']+=1
        else:
            assert ans['status']=='legacy_origin_unknown' and ans['supplier'] is None and ans['span'] is None
            obs['legacy_origin_refused']+=1
            assert (actual!=val)==bool(late and col=='unit_cents' and 2<=d<mid)
    for j in range(JOBS):doc(j,0,'initial')
    for d in range(1,depth+1):
        for j in range(JOBS):doc(j,d,'forward' if d==mid else 'routine')
        if d in (1,depth):
            for j in range(JOBS):ask(j,d,'unit_cents' if d==1 else 'batch_units',False)
    if diagnose:
        cols='row_id,source,known_from,known_until,job,batch_units,unit_cents,desk_note,reopened'
        ontime_projection=list(m.db.execute('SELECT '+cols+' FROM print_jobs ORDER BY row_id'))
        pre_sha=sha(json.dumps(ontime_projection,ensure_ascii=False,separators=(',',':')).encode())
        pre_counts=dict(obs)
    for j in range(JOBS):
        capture=diagnose and j==0
        if capture: m.db.set_trace_callback(trace.append)
        try:doc(j,1,'retro')
        finally:
            if capture:m.db.set_trace_callback(None)
        sid=labels(j)[1]+'late'
        try:m.file(sid,'print_jobs',{'unit_cents':{'value':999999,'quote':'unreported price'}})
        except Rejected:counts['rejected_invalid_quote']+=1
        else:raise AssertionError('negative accepted')
    assert m.verify()
    cfg={k:m.db.execute('PRAGMA '+k).fetchone()[0] for k in ('journal_mode','synchronous','page_size')}
    m.db.close()
    m=Memory(p)
    for d in (0,2,mid-1,depth):
        for j in range(JOBS):
            for col in ('batch_units','unit_cents'):ask(j,d,col,True)
    cardinalities={n:m.db.execute('SELECT count(*) FROM '+n).fetchone()[0] for n in ('log','rows','quotes')}
    cardinalities['bindings']=m.db.execute('SELECT count(*) FROM cell_sources_v1').fetchone()[0] if expected_tracking else 0
    assert cardinalities['log']==cardinalities['rows']==len(row)==JOBS*(depth+2) and counts['rejected_invalid_quote']==JOBS
    assert len(samples['explain_cell'])==10*JOBS
    if diagnose:
        stale_carriers=0;oracle_carriers=0
        for j in range(JOBS):
            nm,base=labels(j)
            for d in range(2,mid):
                only=m.db.execute('SELECT unit_cents,batch_units FROM print_jobs WHERE source=?',(base+f'memo-{d:02d}',)).fetchall()
                assert len(only)==1 and only[0][1]==200+j
                assert only[0][0]==(140+j if mode=='tracked' else 110+j)
                stale_carriers+=only[0][0]!=140+j
                oracle_carriers+=1
        assert oracle_carriers==JOBS*(mid-2)
    m.db.close()
    assert list(p.parent.iterdir())==[p], 'unexpected durable side files; include in measure'
    witness={}
    if diagnose:
        # Trace was enabled on one synthetic retro document's add + file only.
        # Summarize executed SQL by type; do not report wall time with tracing on.
        changed=set()
        for stmt in trace:
            if stmt.startswith('UPDATE "print_jobs" SET "unit_cents"='):
                changed.add(int(stmt.split(' WHERE row_id=')[1]))
        expected={row[labels(0)[1]+f'memo-{d:02d}'] for d in range(2,mid)}
        assert changed==(expected if mode=='tracked' else set())
        witness={'arm':mode,'pre_backdate_business_rows_sha256':pre_sha,'pre_backdate_row_count':len(ontime_projection),'pre_backdate_16_read_counts':pre_counts,'post_backdate_stale_carriers_all_jobs':stale_carriers,'expected_corrected_carriers_all_jobs':oracle_carriers,'depth':depth,'carrier_rows_rewritten_price':len(changed),
                 'matched_expected_carrier_set':True,'target_binding_selects':sum(q.startswith('SELECT col,mode,attesting_row_id') for q in trace),
                 'inherited_binding_replacements':sum(q.startswith('INSERT OR REPLACE INTO cell_sources_v1') for q in trace),
                 'current_db_sql_statements_for_one_add_and_file':len(trace)}
    return dict(mode=mode,depth=depth,counts=counts,read_fidelity=obs,cardinalities=cardinalities,sqlite=cfg,closed_db_bytes=p.stat().st_size,
                timings={k:dist(v) for k,v in samples.items()}) | ({"diagnostic":witness} if diagnose else {})

def main():
    runs=[]
    for ix,depth in enumerate(DEPTHS):
        for rep in range(REPS):
            modes=('legacy','tracked') if (rep+ix)%2==0 else ('tracked','legacy')
            for mode in modes:
                with tempfile.TemporaryDirectory(prefix='og-cell-cost-') as td:
                    r=one(td,mode,depth)
                runs.append(r|{'pair':rep+1,'order_within_pair':modes.index(mode)+1})
    return {'python':platform.python_version(),'sqlite':sqlite3.sqlite_version,'machine':platform.machine(),
        'source_sha256':{n:sha((ROOT/'python/orderguard_memory'/n).read_bytes()) for n in ('store.py','cell_explanation.py','locator.py')},
        'runs':runs}
if __name__=='__main__': print(json.dumps(main(),indent=2))
