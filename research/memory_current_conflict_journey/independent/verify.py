"""Independent public-MCP oracle. Needs checkout's python/ on PYTHONPATH on Linux."""
import asyncio,ctypes,hashlib,json,os,sqlite3,sys,subprocess,tempfile
from contextlib import closing
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from orderguard_memory.store import Memory
from orderguard_memory import current_evidence as cur
from orderguard_memory.evidence_bundle import CATALOG
from orderguard_memory.evidence_comparison import ENV

DATA=Path(__file__).with_name('frozen.json')
def h(b):return hashlib.sha256(b).hexdigest()
def raw(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(',',':')).encode()
def ok(v,m):
    if not v:raise AssertionError(m)
ok(h(DATA.read_bytes())=='0da30e57269e36e662a7cf503dca3b89709eade9e6fd3520d8f16cd729b7db2e','oracle changed')
F=json.loads(DATA.read_bytes());R={r['revision']:r for r in F['records']}; 
TS='2041-06-05T00:00:00Z';CAT='coop-terms';S=F['book'];K=F['claim'];V=F['effective'];STREAM=F['stream']
CURRENT='read_current_memory_evidence'; HIST='inspect_historical_memory_conflict'
A={'calls':0,'processes':0,'phase_order':[]}
def wt(p,n):
    m=Memory(p)
    with closing(m.db):
        if n==4: m.add(cur.HEADER_ID,TS,cur.HEADER_KIND,S,'init',raw({'scope':S,'stream':STREAM}).decode())
        for rev in (('charter','guide','oral') if n==4 else ('next',)):
            r=R[rev];m.add(r['source_id'],TS,'memory-evidence-source-v1',S,rev,r['source'])
        ok(m.verify(),'bad writer')
        sq,head=m.db.execute('SELECT n,hash FROM log ORDER BY n DESC LIMIT 1').fetchone();ok(sq==n,'wrong writer seq')
    return sq,head
def head(d):
    with closing(sqlite3.connect((d/'writer.sqlite').as_uri()+'?mode=ro',uri=True)) as rd:
        q,head=rd.execute('SELECT n,hash FROM log ORDER BY n DESC LIMIT 1').fetchone()
    return q,head
def build_export(d,seq,fault=None):
    x=d/('capture'+str(seq)+'.sqlite');m=Memory(x)
    arr=[]
    def add(r,key,known,prev=None,deps=(),*,skip=False,scope=S):
        if not skip:m.add(r['source_id'],TS,'memory-evidence-source-v1',scope,key,r['source'])
        arr.append(dict(key=key,revision=r['revision'],known_from=known,valid_from=1,valid_until=20,
                        previous=prev,deps=list(deps),pointer={k:r[k] for k in ('source_id','source_sha256','start','end','span_sha256')}))
    with closing(m.db):
        add(R['charter'],'grade',2)
        add(R['guide'],K,3)
        deps=[{'key':'grade','revision':'charter'}]
        if fault=='budget':
            rest=32769-sum(len(R[k]['expected_quote'].encode()) for k in ('guide','oral','charter'))
            for i in range(8):
                n=min(rest,4096);rest-=n;b='d'*n;key=f'appendix{i}'
                add(dict(source_id=key,revision='v1',source=b,source_sha256=h(b.encode()),start=0,end=n,span_sha256=h(b.encode())),key,2)
                deps.append(dict(key=key,revision='v1'))
            ok(rest==0,'resource oracle')
        if fault=='missing_dep':deps.append(dict(key='permit',revision='missing'))
        add(R['oral'],K,4,deps=deps,skip=fault=='missing',scope='tenant/orchard/longan' if fault=='wrong_book' else S)
        if seq==5:add(R['next'],K,5,prev='oral',deps=[{'key':'grade','revision':'charter'}])
        catalog=raw(dict(schema=CATALOG,scope=S,through_cut=seq,revisions=arr))
        m.add(CAT,TS,'memory-evidence-catalog-v1',S,'host',catalog.decode());ok(m.verify(),'bad image')
    im=h(x.read_bytes())
    if fault=='unreadable_export':x.unlink()
    return dict(export=x.name,export_sha256=im,catalog_id=CAT,catalog_sha256=h(catalog))
def prepare(d,fault=None):
    wt(d/'writer.sqlite',4); info=build_export(d,4,fault);publish_fixture(d,info);return info
def publish_fixture(d,im):
    n,g=head(d);p=d/'publication.json';tmp=d/'staged.tmp'
    tmp.write_bytes(raw(dict(schema=cur.PUBLICATION_SCHEMA,scope=S,stream=STREAM,through=n,source_head=g,**im)));tmp.replace(p)
def cfg(d,im):
    os_env={**os.environ,'PYTHONDONTWRITEBYTECODE':'1','HOME':str(d),'ORDERGUARD_HOME':str(d),'OG_LLM':'replay','ORDERGUARD_RECEIVER_URL':''}
    vals={'CONFLICT_INSPECTION':'1','SCOPE':S,'CATALOG_ID':CAT,'CATALOG_SHA256':im['catalog_sha256'],'EXPORT':str(d/im['export']),
          'EXPORT_SHA256':im['export_sha256'],'WRITER_DB':str(d/'writer.sqlite'),'WRITER_STREAM':STREAM,'PUBLICATION':str(d/'publication.json')}
    return {**os_env,**{ENV+k:v for k,v in vals.items()}}
def stamp(d):
    return {p.name:(p.stat().st_ino,p.stat().st_mtime_ns,h(p.read_bytes())) for p in d.iterdir() if p.is_file()}
class Watch:
    def __init__(self,d):
        self.lib=ctypes.CDLL(None,use_errno=True);self.fd=self.lib.inotify_init1(os.O_NONBLOCK|os.O_CLOEXEC)
        ok(self.fd>=0,'no inotify');self.before=stamp(d);self.d=d
        ok(self.lib.inotify_add_watch(self.fd,os.fsencode(d),0x2|0x4|0x8|0x40|0x80|0x100|0x200|0x400|0x800)>=0,'watch failed')
    def close(self):
        try:
            try:z=os.read(self.fd,65536)
            except BlockingIOError:z=b''
            ok(z==b'' and stamp(self.d)==self.before,'observer fixture change')
        finally:os.close(self.fd)
async def run(d,im,q,tools):
    mon=Watch(d)
    try:
        async with stdio_client(StdioServerParameters(command=sys.executable,args=['-B','-m','orderguard_mcp'],env=cfg(d,im))) as tr,ClientSession(*tr) as cli:
            await cli.initialize();A['processes']+=1;out={}
            for name in tools:
                args={'claim_key':K,'valid_at':V}
                if name==HIST:args['known_cut']=q
                resp=await cli.call_tool(name,args);ok(not resp.isError,resp)
                v=resp.structuredContent;ok(v==json.loads(resp.content[0].text) and v['authorizes_action'] is False,'surface mismatch')
                out[name]=v;A['calls']+=1
            return out
    finally:mon.close()
def calls(d,im,q,*names):
    return asyncio.run(asyncio.wait_for(run(d,im,q,names),25))
def hist(v,im,q,which,er=None):
    ok(v['known_cut']==q and v['scope']==S and v['valid_at']==V and v['winner'] is None and not v['operative_evidence'] and not v['currentness_established'],'wrong historical boundary')
    if er:
        ok(v['candidate_spans']==[] and v['status'] in er,(v,er))
        zz=raw(v);ok(not any(R[k]['expected_quote'].encode() in zz for k in ('guide','oral','next')),'lone quote')
    else:
        ok(v['status']=='HISTORICAL_CONFLICT_INSPECTED' and v['snapshot_sha256']==im['export_sha256'] and v['catalog_sha256']==im['catalog_sha256'],'pins')
        ok(len(v['candidate_spans'])==2,'not exactly two')
        for candidate,rev in zip(v['candidate_spans'],sorted(which)):
            z=R[rev]; stated=(z['source_id'],rev,z['start'],z['end'],z['source_sha256'],z['span_sha256'],z['expected_quote'])
            ok(tuple(candidate[k] for k in ('source_id','revision','start','end','source_sha256','span_sha256','quote'))==stated,(rev,candidate))
def curcheck(d,v,status):
    n,g=head(d);ok(v['status']==status and v['evidence'] is None and v['scope']==S and v['stream']==STREAM and v['sampled_writer_frontier']==dict(sequence=n,head_sha256=g),v)
def check_joint(d,im,n,vs):
    # Oracle checks separate stock host references, not a model-selected scope.
    f=vs[CURRENT]['sampled_writer_frontier'];pub=json.loads((d/'publication.json').read_bytes())
    return (vs[CURRENT]['status']=='AMBIGUOUS_EVIDENCE' and vs[CURRENT]['evidence'] is None and
           (f['sequence'],f['head_sha256'])==head(d)==(pub['through'],pub['source_head']) and
           (pub['scope'],pub['stream'],pub['catalog_id'])==(S,STREAM,CAT) and
           all(pub[k]==v for k,v in im.items()) and pub['through']==n==vs[HIST]['known_cut'] and
           vs[HIST].get('snapshot_sha256')==pub['export_sha256']==h((d/pub['export']).read_bytes()) and
           vs[HIST].get('catalog_sha256')==pub['catalog_sha256'] and vs[HIST]['valid_at']==V and vs[HIST]['scope']==S)
def main():
    with tempfile.TemporaryDirectory() as tt:
        d=Path(tt);im=prepare(d)
        before=head(d);v=calls(d,im,4,CURRENT,HIST);curcheck(d,v[CURRENT],'AMBIGUOUS_EVIDENCE');hist(v[HIST],im,4,['guide','oral'])
        ok(check_joint(d,im,4,v),'fixture-only pin binding disagrees')
        expected_h=raw(v[HIST]);A['phase_order'].append('original_pair_prepared_cut4')
        proc=subprocess.run([sys.executable,'-B',str(Path(__file__).resolve()),'commit',str(d)],capture_output=True,timeout=15)
        ok(proc.returncode==0 and int(proc.stdout)==5,'writer failed to commit')
        after=head(d);ok(before!=after and after[0]==5,'no real writer advance');A['phase_order'].append('new_process_committed_cut5')
        w=calls(d,im,4,CURRENT,HIST);curcheck(d,w[CURRENT],'PUBLICATION_LAG');hist(w[HIST],im,4,['guide','oral'])
        ok(raw(w[HIST])==expected_h and not check_joint(d,im,4,w),'stale pair accepted')
        A['phase_order'].append('final_recheck_refused_cut4_current_historical_exact')
        new=build_export(d,5);publish_fixture(d,new)
        at5=calls(d,new,5,CURRENT,HIST);curcheck(d,at5[CURRENT],'AMBIGUOUS_EVIDENCE');hist(at5[HIST],new,5,['guide','next']);ok(check_joint(d,new,5,at5),'cut5 incorrectly bound')
        A['phase_order'].append('newly_enrolled_cut5_distinct_pair_only_no_winner')
    controls={}
    for fault,out in [('missing',['MISSING_EVIDENCE']),('wrong_book',['SOURCE_BINDING_MISMATCH']),('missing_dep',['MISSING_EVIDENCE']),('budget',['RESOURCE_LIMIT']),('unreadable_export',None)]:
        with tempfile.TemporaryDirectory() as tt:
            d=Path(tt);im=prepare(d,fault);v=calls(d,im,4,CURRENT,HIST)
            ok(v[CURRENT]['evidence'] is None,'current evidence disclosed')
            if fault=='unreadable_export':
                ok(v[HIST]['status']!='HISTORICAL_CONFLICT_INSPECTED' and v[HIST]['candidate_spans']==[] and v[HIST]['winner'] is None,'unreadable export')
            else:hist(v[HIST],im,4,[],out)
            controls[fault]=[v[CURRENT]['status'],v[HIST]['status']]
    report={'pin':F['pin'],'oracle_sha256':h(DATA.read_bytes()),'active_control_status':[v for v in ('AMBIGUOUS_EVIDENCE','no evidence/no winner')],
        'controls_current_then_historical':controls,'stock_current_ambiguous_exposes_catalog_or_publication_digest':False,'observer_writes_detected':0,'observer_publish_retry_calls':0,**A}
    print(json.dumps(report,sort_keys=True))
if __name__=='__main__':
    if len(sys.argv)>1 and sys.argv[1]=='commit':print(wt(Path(sys.argv[2])/'writer.sqlite',5)[0])
    else:main()
