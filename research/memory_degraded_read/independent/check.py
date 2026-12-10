"""Independent offline two-book operator / MCP acceptance. Use -B and repo on PYTHONPATH."""
from contextlib import contextmanager, ExitStack
from pathlib import Path
import sys, subprocess as sp, os, json, hashlib, select, sqlite3, tempfile, shutil
from research.decision_memory_routes import routes
from research.memory_book_shards import registry as reg, verify as fixture
from research.memory_book_shards.entrypoints import publish_shard
from research.memory_source_intake.intake import Enrollment, Event, Intake
from research.memory_source_intake.verify import selected
from research.memory_native_tool import server as native

OP='research.memory_operator_explain.inspect_layout'; AD='research.memory_degraded_read.adapter'
STOCK='research.memory_book_shards.entrypoints'; TENANT='fictional-regional-nursery'
SCOPES=(routes.Scope(TENANT,'copper','review4'),routes.Scope(TENANT,'cobalt','review5'))
NAMES=('tamarind','elder'); QUOTES=('31 seed trays.','87 seed trays.')
audit={'operator_invocations':0,'mcp_reads':0,'mcp_start_attempts':0,'receipt':[]}
def ok(x,msg='failed assertion'):
    if not x: raise AssertionError(msg)
def sha(p): return hashlib.sha256(p.read_bytes()).hexdigest()
def state(d):
    return {str(p.relative_to(d)):(p.stat().st_dev,p.stat().st_ino,p.stat().st_nlink,sha(p)) for p in sorted(d.rglob('*')) if p.is_file()}
def snapshot(f,func,*args,**kw):
    before=state(f);out=func(*args,**kw);ok(before==state(f),'persistent files changed after read');return out

class Case:
    def __init__(self,rd):
        self.rd=rd;self.layout=rd/'cohort.json'
        result=[fixture.fixture(rd,n,s,q) for n,s,q in zip(NAMES,SCOPES,(31,87))]
        self.front=[t for t,d in result]
        lst=reg.make_layout(rd,{n:(n,p[1]) for n,p in zip(NAMES,result)})
        self.layout.write_bytes(routes.raw_json(lst));self.pin=sha(self.layout)
        self.lay=reg.load_layout(self.layout,self.pin)
        for n,p in zip(NAMES,self.front):
            ok(publish_shard(self.lay,n,p,initialize=True,expected_previous_sha256=None).status=='PUBLISHED')
        self.a=rd/NAMES[0]/reg.WRITER;self.b=rd/NAMES[1]/reg.WRITER
    def args(self,route,pin=None,path=None):
        return ['--layout',str(path or self.layout),'--layout-sha256',pin or self.pin,'--shard',route]
    def revision(self,i):
        p=[self.a,self.b][i];s=SCOPES[i];n=NAMES[i]
        body='Corrected shipment: 63 trays.';label='63 trays.'
        with Intake(p,Enrollment(s,'publisher-'+n)) as cx:
            v=cx.ingest(Event(s,'publisher-'+n,'new-row','limit','revision',body,selected(body,label),target_arrival_id='source-'+n))
            ok(v.status=='APPLIED','control source not applied')
            cut=cx.store.capture(s,3)
        return native.Frontier(cut.committed_seq,cut.head_sha256)
    def pub_after_revision(self,i,fr):
        # Offline fixture owner explicitly enrolls both frontiers; construct separate fresh layout
        # before ANY fault; this is set-up for a stale-decision test, not live migration.
        fdir=[self.a,self.b][i].parent
        en=fdir/reg.ENROLLMENT
        obj=json.loads(en.read_bytes());obj['publications'].append(fr.__dict__);en.write_bytes(routes.raw_json(obj))
        (fdir/reg.PUBLICATION).unlink()
        specs={n:(n,sha(self.rd/n/reg.ENROLLMENT)) for n in NAMES}
        self.layout.write_bytes(routes.raw_json(reg.make_layout(self.rd,specs)))
        self.pin=sha(self.layout);self.lay=reg.load_layout(self.layout,self.pin)
        ok(publish_shard(self.lay,NAMES[i],fr,initialize=True,expected_previous_sha256=None).status=='PUBLISHED')
@contextmanager
def moved(p,copy=False):
    bak=p.with_name(p.name+'.held-for-fixture')
    old=sha(p);p.rename(bak)
    try:
        if copy:
            shutil.copyfile(bak,p);ok(sha(p)==old and p.stat().st_ino!=bak.stat().st_ino)
        yield
    finally:
        p.unlink(missing_ok=True);bak.rename(p)

def op(case,route,expected,**kw):
    def call():
        q=sp.run([sys.executable,'-B','-m',OP,*case.args(route,**kw)],capture_output=True,timeout=12)
        ans=json.loads(q.stdout)
        ok(ans=={'schema':'og.memory-operator.explain/v1','status':expected,'authorizes_action':False,'evidence_verified':False},(expected,ans))
        ok(q.returncode==(0 if expected=='PHYSICAL_ROUTES_MATCH' else 2));audit['operator_invocations']+=1
    snapshot(case.rd,call)
def stage1(c):
    for n in NAMES:op(c,n,'PHYSICAL_ROUTES_MATCH')
    for cp in (False,True):
        with moved(c.a,cp):
            op(c,NAMES[0],'SELECTED_WRITER_DISPLACED');op(c,NAMES[1],'OTHER_WRITER_DISPLACED')
        for n in NAMES:op(c,n,'PHYSICAL_ROUTES_MATCH')
    for n in NAMES:op(c,n,'GLOBAL_OR_UNCLASSIFIED',pin='2'*64)
    # A missing stable publisher lock is not a harmless writer displacement.
    with moved(c.a.parent/reg.LOCK):
        for n in NAMES:op(c,n,'GLOBAL_OR_UNCLASSIFIED')
    # Root manifest copied to an unenrolled directory, even with its true digest.
    (c.rd/'mirror').mkdir()
    mp=c.rd/'mirror'/c.layout.name;shutil.copyfile(c.layout,mp)
    for n in NAMES:op(c,n,'GLOBAL_OR_UNCLASSIFIED',path=mp)
    audit['receipt'].append('stage1_diagnosis_before_runtime')

class Client:
    def __init__(self,case,route,stock=False,**kw):
        cmd=['-m',STOCK,'mcp'] if stock else ['-m',AD]
        self.q=sp.Popen([sys.executable,'-B',*cmd,*case.args(route,**kw)],stdin=sp.PIPE,stdout=sp.PIPE,stderr=sp.DEVNULL)
        self.i=0;self.rd=case.rd;audit['mcp_start_attempts']+=1
    def send(self,msg):
        self.q.stdin.write((json.dumps(dict(jsonrpc='2.0',**msg))+'\n').encode());self.q.stdin.flush()
    def req(self,name,params):
        self.i+=1;self.send(dict(id=self.i,method=name,params=params))
        ok(select.select([self.q.stdout],[],[],12)[0],'stdio timeout')
        line=self.q.stdout.readline()
        if not line: raise EOFError
        rsp=json.loads(line)
        ok(rsp.get('id')==self.i and 'result' in rsp,rsp)
        return rsp['result']
    def init(self):
        self.req('initialize',{'protocolVersion':'2025-03-26','capabilities':{},'clientInfo':{'name':'memory-independent-probe','version':'1'}})
        self.send({'method':'notifications/initialized','params':{}})
        ls=self.req('tools/list',{})
        ok([x['name'] for x in ls['tools']]==['read_src_memory_current'])
    def read(self):
        r=self.req('tools/call',{'name':'read_src_memory_current','arguments':{}})
        ok(not r.get('isError',False),r)
        w=r['content'][0]['text'];v=json.loads(w)
        ok(v['authorizes_action'] is False);audit['mcp_reads']+=1
        return w,v
    def close(self):
        try:self.q.stdin.close()
        except BrokenPipeError:pass
        try:self.q.wait(timeout=3)
        except sp.TimeoutExpired:self.q.terminate();self.q.wait(timeout=3)
@contextmanager
def cli(case,route,stock=False,**kw):
    c=Client(case,route,stock,**kw)
    try:
        snapshot(case.rd,c.init);yield c
    finally:c.close()
def read(c,client):return snapshot(c.rd,client.read)
def withheld(pair,label):
    w,v=pair
    ok(v['status']!='RESOLVED' and (v['packet'] is None or not v['packet']['required'] and not v['packet']['optional']),(label,v))
    ok(not any(text in w for text in (*QUOTES,'63 trays.')),(label,w))
    return v['status']
def fresh_denial(c,n,**kw):
    try:
        with cli(c,n,**kw) as conn: return withheld(read(c,conn),'fresh fail closed')
    except (EOFError,BrokenPipeError):return 'startup refusal'
def evidence(pair,text):
    w,v=pair;ok(v['status']=='RESOLVED' and v['packet']['required'][0]['quote']==text,v);return w
def stockpub(c):
    result=sp.run([sys.executable,'-B','-m',STOCK,'publish',*c.args(NAMES[1]),'--sequence',str(c.front[1].committed_seq),'--head-sha256',c.front[1].head_sha256,'--previous-sha256',sha(c.b.parent/reg.PUBLICATION)],capture_output=True,timeout=12)
    ok(result.returncode==2 and b'PUBLISHED' not in result.stdout)
def stage2(c):
    with ExitStack() as e:
        clients=[e.enter_context(cli(c,n)) for n in NAMES]
        oldb=e.enter_context(cli(c,NAMES[1],stock=True))
        baseline=[evidence(read(c,p),s) for p,s in zip(clients,QUOTES)]
        ok(evidence(read(c,oldb),QUOTES[1])==baseline[1])
        for cp in (False,True):
            with moved(c.a,cp):
                withheld(read(c,clients[0]),'selected displaced')
                ok(evidence(read(c,clients[1]),QUOTES[1])==baseline[1])
                with cli(c,NAMES[1]) as new:ok(evidence(read(c,new),QUOTES[1])==baseline[1])
                fresh_denial(c,NAMES[0]);withheld(read(c,oldb),'strict stock B')
                snapshot(c.rd,stockpub,c)
                with moved(c.b.parent/reg.PUBLICATION):
                    withheld(read(c,clients[1]),'B pointer absent')
                with moved(c.b.parent/reg.PUBLICATION):
                    (c.b.parent/reg.PUBLICATION).write_text('{"schema":"unrecognized"}')
                    withheld(read(c,clients[1]),'B pointer altered')
                ok(evidence(read(c,clients[1]),QUOTES[1])==baseline[1])
            ok([evidence(read(c,p),s) for p,s in zip(clients,QUOTES)]==baseline)
        for n in NAMES:fresh_denial(c,n,pin='2'*64)
        # Shared identity ambiguity must not become isolated-reader permission.
        with moved(c.a.parent/reg.LOCK):
            os.link(c.b.parent/reg.LOCK,c.a.parent/reg.LOCK)
            for p in clients:withheld(read(c,p),'ambiguous physical roles')
            for n in NAMES:fresh_denial(c,n)
        tmp=c.rd/'badroot';tmp.mkdir();f=tmp/'manifest.json';shutil.copyfile(c.layout,f)
        for n in NAMES:fresh_denial(c,n,path=f)
        audit['receipt'].append('isolated_leaf_and_global_controls')
def own_fault(c):
    fr=c.revision(1)
    with moved(c.a,True),cli(c,NAMES[1]) as p:withheld(read(c,p),'B publication lag after real correction')
    c.pub_after_revision(1,fr)
    with moved(c.a),cli(c,NAMES[1]) as p:
        got=withheld(read(c,p),'actual B stale dependency at fully published head')
        ok(got=='REQUIRED_UNAVAILABLE',got)
    # A original must not reactivate a DB whose own current publication is lagged.
    c.revision(0)
    with moved(c.a):pass
    with cli(c,NAMES[0]) as p:withheld(read(c,p),'A restored, but its new head is not published')
    audit['receipt'].append('genuine_committed_correction_publication_and_decision_controls')

if __name__=='__main__':
    stage=sys.argv[1]
    with tempfile.TemporaryDirectory() as rd:
        c=Case(Path(rd))
        if stage=='operator':stage1(c)
        elif stage=='read':
            stage2(c)
            with tempfile.TemporaryDirectory() as alt:own_fault(Case(Path(alt)))
        else:raise ValueError(stage)
    print(json.dumps(audit,sort_keys=True))
