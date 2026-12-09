"""Closed synthetic fixture: first-time discovery vs exact path reopen. Run with repo .venv."""
from pathlib import Path
import argparse,hashlib,json,sqlite3,statistics,subprocess,sys,tempfile,time
HERE=Path(__file__).resolve().parent;AD=HERE.parent/'w1_retrieval_scope_adapter';ROOT=HERE.parents[2]
sys.path[:0]=[str(AD),str(ROOT/'python')]
from adapter import candidate_links
from orderguard_memory import Memory
h=lambda data:hashlib.sha256(data).hexdigest()
wire=lambda o:json.dumps(o,sort_keys=True,separators=(',',':'),ensure_ascii=False).encode()
pretty=lambda o:(json.dumps(o,sort_keys=True,ensure_ascii=False,indent=2)+'\n').encode()
load=lambda p:json.loads(p.read_bytes())
def save(p,o):p.write_bytes(wire(o)+b'\n')
def address(ref):return 'envelope/'+h(wire(ref))
def fixture(d,count):
    c=load(AD/'samples/corpus.json');q=load(AD/'samples/queries/fork.json')
    c['nodes']=[n for n in c['nodes'] if n['occurrence']['scope'] in (q['scope'],'fictional/mirror-2')]
    assert len(c['nodes'])==15
    for i in range(count-15):
        scope=q['scope'] if i%3==0 else 'fictional/other-'+str(i%5);part=f'[unrelated-{i}]'.encode()
        body='库房 '+part.decode()+': '+('Fictional archive with no revision link. '*20);raw=body.encode();lo=raw.index(part)
        ref={'scope':scope,'source_id':f'other-{i}','source_sha256':h(raw)}
        c['nodes'].append({'occurrence':ref,'source_span':[ref['source_id'],ref['source_sha256'],lo,lo+len(part),h(part)],'origin_role':'issuer-register','known_from':2,
                           'valid_interval':[0,100],'body_utf8':body,'revises':None})
    save(d/'corpus.json',c);save(d/'request.json',q);tag=h(wire(c))
    m=Memory(d/'sources.sqlite');m.add('fixture-snapshot','2027-01-01','snapshot','fixture','Fixture tag',tag)
    for n in c['nodes']:
        r=n['occurrence'];m.add(address(r),'2027-01-01','source-envelope',r['scope'],'Scoped envelope',wire(n).decode())
    m.db.close()
    return c,q,tag
class Counted(list):
    def __iter__(self):
        for item in list.__iter__(self):self.visits+=1;yield item
def count_visits(c,q):
    arr=Counted(c['nodes']);arr.visits=0;out=candidate_links(c|{'nodes':arr},**q);return out,arr.visits
def replay(d):
    # The input receipt must be from a previous scan of this very export, not from a gold file.
    r=load(d/'receipt.json');q=load(d/'request.json')
    assert len(r['path_refs'])<=32
    conn=sqlite3.connect((d/'sources.sqlite').absolute().as_uri()+'?mode=ro&immutable=1',isolation_level=None,uri=True)
    try:
        conn.execute('PRAGMA query_only=ON');m=Memory(db=conn);mark=m.get('fixture-snapshot')
        assert mark['kind']=='snapshot' and mark['body']==r['fixture_tag']
        rows=[];source_bytes=0
        for ref in r['path_refs']:
            rec=m.get(address(ref))
            if not rec or rec['kind']!='source-envelope' or rec['origin']!=q['scope']:raise ValueError('missing scoped envelope')
            node=json.loads(rec['body'])
            if node['occurrence']!=ref:raise ValueError('wrong occurrence')
            rows.append(node);source_bytes+=len(rec['body'].encode())
        result=candidate_links(r['envelope']|{'nodes':rows},**q)
        sys.stdout.buffer.write(pretty(result))
        sys.stderr.write(json.dumps({'primary_key_gets':len(rows)+1,'source_envelopes_loaded':len(rows),'source_payload_utf8_bytes':source_bytes,'fixture_marker_bytes':len(mark['body'].encode())}))
    finally:conn.close()
def timed(d,mode):
    cmd=([sys.executable,'-B',str(AD/'adapter.py'),str(d/'corpus.json'),str(d/'request.json')] if mode=='scan' else [sys.executable,'-B',str(HERE/'bench.py'),'replay',str(d)])
    start=time.perf_counter_ns();p=subprocess.run(cmd,capture_output=True,check=True,timeout=6)
    return p.stdout,(time.perf_counter_ns()-start)/1e6,(json.loads(p.stderr) if mode=='reopen' else None)
def stats(v):return {'n':len(v),'median_ms':round(statistics.median(v),3),'min_ms':round(min(v),3),'max_ms':round(max(v),3),'samples_ms':[round(x,3) for x in v]}
def trial(n):
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);start=time.perf_counter_ns();c,q,tag=fixture(d,n);setup=(time.perf_counter_ns()-start)/1e6
        baseline,initial,_=timed(d,'scan');packet=json.loads(baseline)
        counted,visits=count_visits(c,q);assert packet==counted
        inputbytes=(d/'corpus.json').stat().st_size
        if n>128:
            assert packet['status']=='CORPUS_BUDGET_EXCEEDED' and not packet['candidate_refs'] and visits==0
            return {'records':n,'status':packet['status'],'nodes_iterated_after_parse':visits,'input_corpus_bytes_parsed':inputbytes,'note':'No discovery receipt available on this call; no scaling claim.'}
        assert {(v['occurrence']['source_id'],v['quote']) for v in packet['candidate_refs']}=={('folio-7','[five lamps]'),('folio-11','[violet lamp]')}
        assert packet['status']=='COMPETING_REFS' and packet['corpus_completeness']=='NOT_ESTABLISHED'
        refs={}
        for v in packet['candidate_refs']:
            ref=v['occurrence'];sid,source,lo,hi,span=v['source_span']
            raw=next(row['body_utf8'].encode() for row in c['nodes'] if row['occurrence']==ref)
            assert (sid,source,span,v['quote'])==(ref['source_id'],h(raw),h(raw[lo:hi]),raw[lo:hi].decode())
            assert v['origin_role']=='issuer-register' and v['scope']==q['scope']
            for z in v['path_from_dependency']:
                assert z['scope']==q['scope'];refs[address(z)]=z
        # Derive from actual prior output, never from the expected candidate list or an index of children.
        save(d/'receipt.json',{'fixture_tag':tag,'envelope':{k:v for k,v in c.items() if k!='nodes'},'path_refs':list(refs.values())})
        slim,slimvis=count_visits(c|{'nodes':[v for v in c['nodes'] if address(v['occurrence']) in refs]},q);assert slim==packet
        wall={'scan':[],'reopen':[]};last=None
        for i in range(8):
            for mode in (('scan','reopen') if i%2==0 else ('reopen','scan')):
                buf,ms,meter=timed(d,mode);assert buf==baseline;wall[mode].append(ms)
                if meter:last=meter
        return {'records':n,'status':packet['status'],'setup_ms_excluded':round(setup,3),'first_discovery_ms_excluded':round(initial,3),
                'scan':{'wall':stats(wall['scan']),'nodes_iterated':visits,'input_corpus_bytes':inputbytes},
                'known_refs':{'wall':stats(wall['reopen']),'slim_nodes_iterated':slimvis,**last,'receipt_bytes':(d/'receipt.json').stat().st_size,'sqlite_total_bytes_not_bytes_read':(d/'sources.sqlite').stat().st_size},
                'common_query_bytes':(d/'request.json').stat().st_size,'both_emitted_stdout_bytes':len(baseline),'both_stdout_sha256':h(baseline),'no_cross_book':True,
                'exact_refs':[{'scope':v['scope'],'source_span':v['source_span'],'quote':v['quote']} for v in packet['candidate_refs']]}
def main():
    a=argparse.ArgumentParser();sp=a.add_subparsers(dest='mode',required=True);b=sp.add_parser('replay');b.add_argument('dir',type=Path)
    b=sp.add_parser('bench');b.add_argument('--output',type=Path);args=a.parse_args()
    if args.mode=='replay':return replay(args.dir)
    result={'schema':'orderguard.dev.candidate-read-scale/v1','basis':'closed synthetic export: first discovery vs repeat known exact refs only',
            'python':sys.version.split()[0],'sqlite':sqlite3.sqlite_version,'adapter_sha256':h((AD/'adapter.py').read_bytes()),'tiers':[trial(n) for n in (16,128,129)]}
    if args.output:
        with args.output.open('xb') as f:f.write(pretty(result))
    else:sys.stdout.buffer.write(pretty(result))
if __name__=='__main__':main()
