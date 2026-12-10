"""Independent historical #19 acceptance. Run from checkout via PYTHONPATH=<checkout>.
Synthetic process-local syscall observation; no edits to producer or model calls.
"""
import asyncio, hashlib, json, os, select, signal, sqlite3, stat, subprocess as sp, sys, tempfile
from dataclasses import asdict
from pathlib import Path
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from research.decision_memory_routes import routes
from research.memory_source_intake.intake import Enrollment, Event, Intake, Span
from research.memory_native_tool import server

PIN='a95c0404e2e7ba5f10d4c06f7b18e4b2f0eae302'
def need(val,why):
    if not val: raise AssertionError(why)
def sha(b): return hashlib.sha256(b).hexdigest()
def raw(x): return json.dumps(x, ensure_ascii=False, sort_keys=True, separators=(',',':')).encode()
def inode(path): return (path.stat().st_dev,path.stat().st_ino)
def env():
    return {**os.environ,'PYTHONDONTWRITEBYTECODE':'1','PYTHONPATH':os.environ['PYTHONPATH']}
def child():
    # Transparent wrapper around real os.fsync: file fsync runs normally. Only
    # after a directory FD is actually opened and passed to fsync do we pause.
    # In normal tracing mode both real syscall returns are observed, not simulated.
    from research.memory_publication import publisher
    mode,fd,argv=sys.argv[2],int(sys.argv[3]),sys.argv[4:]
    fsync=os.fsync;replace=os.replace
    target=Path(argv[argv.index('--publication')+1])
    def traced_replace(src,dst,*a,**kw):
        result=replace(src,dst,*a,**kw)
        need(Path(dst)==target,'unexpected replacement target')
        os.write(fd,b'REPLACED_TARGET\n')
        return result
    os.replace=traced_replace
    def traced(filefd):
        st=os.fstat(filefd);directory=stat.S_ISDIR(st.st_mode)
        if directory or mode=='trace':
            need((st.st_dev,st.st_ino)==inode(target.parent if directory else target),'fsync on incorrect directory or pointer')
        if directory and mode=='pause':
            os.write(fd,b'DIR_BEFORE\n')
            while True: signal.pause()
        fsync(filefd)
        os.write(fd,b'DIR_DONE\n' if directory else b'FILE_DONE\n')
    os.fsync=traced
    raise SystemExit(publisher.main(argv))
class Lab:
    def __init__(self,d,index):
        self.d=d;self.db=d/'catalog.sqlite';self.en=d/'host.json';self.ptr=d/'current.json'
        self.scope=routes.Scope('archive-study','frontier-'+str(index),'book-2026')
        self.producer='source-team'; self.nums=[37+index,29+index,21+index]
        # Predeclare the future acceptable fixture frontiers in a distinct file.
        self.front=[self.ingest(d/'plan.sqlite',i) for i in range(3)]
        self.en.write_bytes(raw(dict(schema=server.ENROLLMENT_SCHEMA,scope=asdict(self.scope),producer=self.producer,effective_tick=9,
                                     roots=['review'],query='',optional_limit=0,byte_budget=12000,publications=self.front)))
        self.pin=sha(self.en.read_bytes())
        self.pc=['--db',str(self.db),'--enrollment',str(self.en),'--enrollment-sha256',self.pin,'--publication',str(self.ptr)]
        self.replies=0
    def ingest(self,p,i):
        s=self.scope;prod=self.producer
        def ev(key,claim,kind,text,lit,prev=None,requires=()):
            b=text.encode();z=lit.encode();offset=b.index(z)
            return Event(s,prod,key,claim,kind,text,Span(offset,offset+len(z),sha(z)),
                         target_arrival_id=prev,requires=requires)
        ref='signal'+str(i); rd='assessment'+str(i);qt=self.quote(i); phrase='Café de test: '+qt
        with Intake(p,Enrollment(s,prod)) as writer:
            for x in [ev(ref,'count','source' if not i else 'revision',phrase,qt,'signal'+str(i-1) if i else None),
                      ev(rd,'review','decision','Review of '+ref,ref,'assessment'+str(i-1) if i else None,(ref,))]:
                need(writer.ingest(x).status=='APPLIED','new evidence event must commit')
            cut=writer.store.capture(s,9)
        return dict(committed_seq=cut.committed_seq,head_sha256=cut.head_sha256)
    def quote(self,i): return 'Consignment: '+str(self.nums[i])+' crates.'
    def apply(self,i):
        need(self.ingest(self.db,i)==self.front[i],'actual and enrolled scope frontiers differ')
    def ptrdata(self,i):
        return raw(dict(enrollment_sha256=self.pin,schema=server.PUBLICATION_SCHEMA,**self.front[i]))
    def args(self,i,prev):
        f=self.front[i]
        return self.pc+['--sequence',str(f['committed_seq']),'--head-sha256',f['head_sha256']]+(['--initialize'] if prev is None else ['--previous-sha256',prev])
    def cli(self,i,prev,status):
        res=sp.run([sys.executable,'-B','-m','research.memory_publication.publisher',*self.args(i,prev)],
                   env=env(),capture_output=True,timeout=15)
        got=json.loads(res.stdout)
        need((res.returncode,got['status'])==(0 if status in ['PUBLISHED','ALREADY_PUBLISHED'] else 2,status),got)
        if res.returncode==0: need(got['publication_sha256']==sha(self.ptrdata(i))==sha(self.ptr.read_bytes()),'bad publication acknowledgement')
        return got
    def fork(self,mode,i,prev):
        r,w=os.pipe()
        try:
            proc=sp.Popen([sys.executable,'-B',__file__,'child',mode,str(w),*self.args(i,prev)],pass_fds=(w,),
                          env=env(),stdin=sp.DEVNULL,stdout=sp.PIPE,stderr=sp.PIPE)
        finally:os.close(w)
        return proc,os.fdopen(r,'rb',buffering=0)
    def interrupt(self,i,prev):
        proc,obs=self.fork('pause',i,prev)
        try:
            with obs:
                for wanted in [b'FILE_DONE\n',b'REPLACED_TARGET\n',b'DIR_BEFORE\n']:
                    need(select.select([obs],[],[],15)[0] and obs.readline()==wanted,'exact file-sync/directory barrier not observed')
            need(proc.poll() is None,'publisher exited before barrier check')
            need(self.ptr.read_bytes()==self.ptrdata(i),'replacement not visible before dir fsync')
            os.kill(proc.pid,signal.SIGKILL);out,err=proc.communicate(timeout=8)
            need(proc.returncode==-signal.SIGKILL and out==b'','original emitted status or failed to terminate as expected')
        finally:
            if proc.poll() is None:proc.kill();proc.wait(timeout=8)
    def retry(self,i,prev):
        proc,obs=self.fork('trace',i,prev)
        try:
            out,err=proc.communicate(timeout=15)
            with obs: flags=obs.read().decode().splitlines()
            need(proc.returncode==0 and flags==['FILE_DONE','DIR_DONE'],('retry syncs',flags,err))
            res=json.loads(out);need((res['status'],res['publication_sha256'])==('ALREADY_PUBLISHED',sha(self.ptrdata(i))),res)
        finally:
            if proc.poll() is None:proc.kill();proc.wait(timeout=8)
    async def one_read(self):
        params=StdioServerParameters(command=sys.executable,args=['-B','-m','research.memory_native_tool.server',*self.pc],
                                     env=env())
        async with stdio_client(params) as ps,ClientSession(*ps) as c:
            await c.initialize()
            r=await c.call_tool('read_src_memory_current',{})
            need(not r.isError,'MCP transport error')
            x=json.loads(r.content[0].text)
            need(not x['authorizes_action'],'read result conferred authority')
            self.replies+=1
            return x
    def check(self,i):
        obj=asyncio.run(asyncio.wait_for(self.one_read(),20))
        if i is None:need((obj['status'],obj['packet'])==('PUBLICATION_LAG',None),obj)
        else:
            pack=obj['packet'];need(obj['status']=='RESOLVED' and pack['cut']['committed_seq']==self.front[i]['committed_seq'],'bad evidence cut')
            need(self.quote(i) in [t['quote'] for t in pack['required']],'missing newest exact quote')
            need(all(self.quote(k) not in str(pack['required']) for k in range(3) if k!=i),'another cut leaked')
def arm(i):
    with tempfile.TemporaryDirectory() as td:
        l=Lab(Path(td),i);l.apply(0);l.cli(0,None,'PUBLISHED')
        old=sha(l.ptr.read_bytes());l.check(0)
        with l.ptr.open('rb') as old_fd:
            old_id=inode(l.ptr)
            l.apply(1);l.interrupt(1,old)
            new_id=inode(l.ptr);need(old_id!=new_id and old_fd.read()==l.ptrdata(0),'no independent replacement witness')
            need(l.ptr.read_bytes()==l.ptrdata(1),'pointer wrong after process was reaped')
            l.check(1)
            if i==1:
                l.retry(1,old)
                need(inode(l.ptr)==new_id,'retry replaced pointer despite matching target')
                l.check(1)
                end='fresh retry synced file and directory, ALREADY_PUBLISHED; no new inode'
            else:
                l.apply(2);before=l.ptr.read_bytes();need(before==l.ptrdata(1),'advanced fixture implicitly published')
                l.check(None)
                fail=l.cli(1,old,'FRONTIER_CHANGED')
                need(fail['publication_sha256'] is None and not fail['head_sha256'] and not fail['committed_seq'],'old retry got an ACK')
                need(inode(l.ptr)==new_id and l.ptr.read_bytes()==before,'refusal mutated pointer')
                l.check(None)
                l.cli(2,sha(before),'PUBLISHED');l.check(2)
                end='advanced real writer before retry; old retry FRONTIER_CHANGED, lag until new target published'
            return dict(arm=i,mcp_reads=l.replies,original_success_acknowledgments=0,changed_inode_and_exact_new_bytes_before_directory_sync=True,
                        killed_reaped=True,old_open_handle_retained_original_bytes=True,original_target_replacements_observed=1,
                        retry_replacements_observed=0 if i==1 else None,end=end)
if __name__=='__main__':
    if len(sys.argv)>1:child()
    else: print(json.dumps({'base':PIN,'cases':[arm(1),arm(2)]},sort_keys=True))
