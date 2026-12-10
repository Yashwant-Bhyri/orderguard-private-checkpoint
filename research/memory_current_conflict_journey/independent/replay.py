"""Non-author replay of a separately authored sampled-frontier display; stock oracle in verify.py."""
from verify import *
import re, select
AD=os.environ.get('OG_DISPLAY_MODULE','research.memory_current_conflict_journey.display')
def cmd(): return [sys.executable,'-B','-m',AD,'--claim-key',K,'--valid-at',str(V)]
D={'display_calls':0,'withheld':{},'stock_extra_calls':0}
def now(d,im):
    w=Watch(d)
    try:
        r=subprocess.run(cmd(),env=cfg(d,im),capture_output=True,timeout=25,check=True)
        D['display_calls']+=1;return json.loads(r.stdout)
    finally:w.close()
def release_after(d,im,mut):
    r,w=os.pipe();mon=Watch(d)
    try: p=subprocess.Popen(cmd()+['--ready-fd',str(w)],stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE,pass_fds=(w,),env=cfg(d,im))
    finally:os.close(w)
    try:
        with os.fdopen(r,'rb') as ready:
            ok(select.select([ready],[],[],15)[0],'prep timeout');msg=json.loads(ready.readline())
            ok(set(msg)=={'ready_sha256'} and re.fullmatch('[0-9a-f]{64}',msg['ready_sha256']) and not select.select([p.stdout],[],[],0)[0],'evidence before presentation')
        mon.close();mon=None;mut()
        mon=Watch(d);out,err=p.communicate(b'DISPLAY\n',timeout=20);ok(p.returncode==0,err);D['display_calls']+=1
        return json.loads(out)
    finally:
        if p.poll() is None:p.kill();p.wait()
        if mon:mon.close()
def safe(x,okview):
    ok(x['winner'] is None and not x['authorizes_action'] and not x['operative_evidence'] and not x['answer_current_at_display_time'],x)
    if not okview:
        ok(x['candidate_spans']==[] and set(x)=={'status','candidate_spans','winner','authorizes_action','operative_evidence','answer_current_at_display_time'},x)
        ok(not any(R[k]['expected_quote'].encode() in raw(x) for k in ('guide','oral','next')),x)
def diag(d,im,n,x,rr):
    safe(x,True);p=(d/'publication.json').read_bytes();src=Path(d/im['export']).read_bytes()
    b= dict(scope=S,stream=STREAM,claim_key=K,effective_tick=V,known_sequence=n,writer_head_sha256=head(d)[1],publication_sha256=h(p),catalog_id=CAT,catalog_sha256=im['catalog_sha256'],snapshot_sha256=h(src))
    ok(x['status']=='PAIRED_DIAGNOSTIC_AT_SAMPLED_FRONTIER' and x['basis']==b and len(x['candidate_spans'])==2,(x,b))
    for zz,rev in zip(x['candidate_spans'],sorted(rr)):
        z=R[rev];ok(zz['revision']==rev and zz['quote']==z['expected_quote'] and all(zz[k]==z[k] for k in ('source_id','start','end','source_sha256','span_sha256')),'span')
def unavailable(x,name,state):
    safe(x,False);ok(x['status']==state,x);D['withheld'][name]=x['status']
def go():
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);im=prepare(d)
        diag(d,im,4,now(d,im),['guide','oral'])
        def commit():
            p=subprocess.run([sys.executable,'-B',str(Path(__file__).with_name('verify.py')),'commit',str(d)],env=os.environ,capture_output=True,timeout=15)
            ok(p.returncode==0 and int(p.stdout)==5 and head(d)[0]==5,'real writer commit')
        unavailable(release_after(d,im,commit),'writer_commit_between_prepare_and_display','FINAL_BINDING_UNAVAILABLE')
        after=calls(d,im,4,HIST,CURRENT);hist(after[HIST],im,4,['guide','oral']);curcheck(d,after[CURRENT],'PUBLICATION_LAG')
        im5=build_export(d,5);publish_fixture(d,im5);diag(d,im5,5,now(d,im5),['guide','next'])
    with tempfile.TemporaryDirectory() as td:
        d=Path(td);im=prepare(d);old=head(d)
        # Present a *different*, valid export/catalog whose declared validity
        # interval differs while this queried tick still has two active heads.
        alt=d/'alt';alt.mkdir();altim=build_export(alt,4)
        clone=alt/altim['export']; final=d/'altview.sqlite'
        with closing(sqlite3.connect(clone)) as sql:
            row=sql.execute('SELECT body FROM log WHERE id=?',(CAT,)).fetchone();doc=json.loads(row[0])
        for item in doc['revisions']:item['valid_until']=22
        # Recreate legitimate catalog and all original bytes using public Memory.add.
        with closing(sqlite3.connect(clone)) as sql: rows=sql.execute('SELECT id,seen_at,kind,origin,title,body FROM log ORDER BY n').fetchall()
        altmem=Memory(final)
        with closing(altmem.db):
            for sid,ts,kind,origin,label,body in rows:altmem.add(sid,ts,kind,origin,label,raw(doc).decode() if sid==CAT else body)
            ok(altmem.verify(),'alternative catalog invalid')
        altim=dict(export=final.name,export_sha256=h(final.read_bytes()),catalog_id=CAT,catalog_sha256=h(raw(doc)))
        def swap():
            publish_fixture(d,altim);ok(head(d)==old,'writer changed during same-head control')
        unavailable(release_after(d,im,swap),'same_head_new_valid_catalog_between_prepare_and_display','FINAL_BINDING_UNAVAILABLE')
        altobs=calls(d,altim,4,CURRENT,HIST);curcheck(d,altobs[CURRENT],'AMBIGUOUS_EVIDENCE');hist(altobs[HIST],altim,4,['guide','oral'])
    for bad in ('missing','wrong_book','missing_dep','budget','unreadable_export'):
        with tempfile.TemporaryDirectory() as td:
            d=Path(td);im=prepare(d,bad);unavailable(now(d,im),bad,'INCOMPLETE')
    D['stock_extra_calls']=A['calls'];D['stock_extra_processes']=A['processes'];print(json.dumps(D,sort_keys=True))
if __name__=='__main__':go()
