"""Run only a synthetic isolated OpenCode session, under OS network deny, with a file-local responder."""
import contextlib,hashlib,json,os,pathlib,shutil,signal,sqlite3,subprocess,tempfile
P=pathlib.Path
ROOT=P(__file__).resolve().parent
BIN=P('/opt/homebrew/bin/opencode')
def run(argv, env, wr, timeout=25):
    prof='(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath '+json.dumps(str(wr))+'))'
    with subprocess.Popen(['/usr/bin/sandbox-exec','-p',prof,*map(str,argv)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,env=env,cwd=wr/'project',start_new_session=True) as p:
        try: out,err=p.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);out,err=p.communicate();return {'pid':p.pid,'rc':p.returncode,'timed_out':True},out,err
        return {'pid':p.pid,'rc':p.returncode,'timed_out':False},out,err
def prepare(wr):
    for d in ('home','config','data','cache','state','tmp','project'): (wr/d).mkdir()
    mod=wr/'stub.mjs';shutil.copyfile(ROOT/'stub.mjs',mod)
    cfg={'enabled_providers':['ogfixture'],'provider':{'ogfixture':{'name':'Fictional in-process adapter','npm':mod.as_uri(),'options':{},'models':{'only':{'name':'local deterministic stub','limit':{'context':6000,'output':256}}}}},'model':'ogfixture/only','small_model':'ogfixture/only','permission':'deny','share':'disabled','autoupdate':False,'instructions':[],'compaction':{'auto':True,'prune':False,'reserved':256}}
    cfg['provider']['ogfixture']['models']['summary']={'name':'explicitly labeled synthetic summarizer','limit':{'context':6000,'output':256}}
    cfg['agent']={'compaction':{'model':'ogfixture/summary'}}
    env={'PATH':'/opt/homebrew/bin:/usr/bin:/bin','TZ':'UTC','HOME':str(wr/'home'),'XDG_CONFIG_HOME':str(wr/'config'),'XDG_DATA_HOME':str(wr/'data'),'XDG_CACHE_HOME':str(wr/'cache'),'XDG_STATE_HOME':str(wr/'state'),'TMPDIR':str(wr/'tmp'),'LANG':'en_US.UTF-8','OPENCODE_DISABLE_AUTOUPDATE':'1','OPENCODE_DISABLE_MODELS_FETCH':'1','OPENCODE_DISABLE_DEFAULT_PLUGINS':'1','OPENCODE_PURE':'1','OPENCODE_CONFIG_CONTENT':json.dumps(cfg),'OG_LOCAL_RECEIPTS':str(wr/'receipts')}
    return env
REPO=ROOT.parents[2]
FIX=ROOT.parent/'w1_historical_evidence_read'/'fixture'
SHA=lambda b:hashlib.sha256(b).hexdigest()
RULE='Never allocate more than 17 paper units to the fictional ALDER account.'
NEXT='PAPER-NEXT-ORDINARY-CONFIRM'
def native_rows(db):
    with contextlib.closing(sqlite3.connect(db.as_uri()+'?mode=ro',uri=True)) as c:
        ids=[x[0] for x in c.execute('SELECT id FROM session')]
        rows=[(i,json.loads(d)) for i,d in c.execute('SELECT id,data FROM message ORDER BY time_created,id')]
        parts=[(i,json.loads(d)) for i,d in c.execute('SELECT message_id,data FROM part ORDER BY time_created,id')]
        return ids,rows,parts

def historical(env,wr):
    penv=dict(env, PYTHONPATH=str(REPO/'python'),OG_HISTORY_POLICY_FILE=str(FIX/'caller-pin.json'),
       OG_HISTORY_POLICY_SHA256='82d6467a54233ca7fb62c7e3e4f6bbd66d057e42679d824bf924f21dd904ee30',
       OG_HISTORY_CLOSED_EXPORT=str(FIX/'backfill.sqlite'),OG_HISTORY_EXPORT_SHA256='b0a8804b78627c177f1cf12dccbd3187c16070a20f400645e01f475797c07398')
    pr,out,err=run([REPO/'.venv/bin/python','-B','-m','orderguard_trade.historical_read','--scope','A','--known-through','25','--seen-through','2026-03-02T00:00:00Z','--open-id','covenant-notice'],penv,wr)
    value=json.loads(out); assert pr['rc']==0 and value['scope']=='A' and value['status']=='reported_evidence' and not value['may_act']
    assert value['items']==[{'id':'covenant-notice','shown':'[covenant-notice | 2026-03-01T00:00 | notice | Shared paper desk]\nArchive\nCovenant confirmation pending.'}]
    return value['items'][0]['shown'],value['known_prefix']

def main_arm(arm):
    with tempfile.TemporaryDirectory(prefix='og-opencode-source-') as td:
        wr=P(td).resolve(); env=prepare(wr); cfg=json.loads(env['OPENCODE_CONFIG_CONTENT'])
        cited,cut=historical(env,wr)
        if arm=='pinned-native-instructions':
            note=wr/'project'/'closed-review.md'
            note.write_text('Test-only archival evidence, not permission or a current policy.\n'+cited+'\n')
            cfg['instructions']=[str(note)];env['OPENCODE_CONFIG_CONTENT']=json.dumps(cfg)
        def ordinary(message,sid=None):
            args=[BIN,'run','--model','ogfixture/only','--format','json']
            args+=(['--session',sid] if sid else ['--title','Paper compaction observation'])
            proc,out,err=run(args+[message],env,wr,25)
            if proc['rc']!=0 or proc['timed_out'] or b'LOCAL-STUB-RESPONDED' not in out:raise ValueError('ordinary request did not return from local double: '+str(proc))
            return proc['pid']
        p1=ordinary(RULE+' Covenant confirmation pending.')
        db=wr/'data/opencode/opencode.db';ids,rows,parts=native_rows(db);assert len(ids)==1;sid=ids[0]
        p2=ordinary('OG-FILLER-START '+'test '*6800,sid)
        ids,rows,parts=native_rows(db)
        # The actual runtime, not the driver, wrote the compacting input, generated summary,
        # and its follow-up build turn; neither helper inserts a session row or fabricates an event.
        comp=[(i,d) for i,d in rows if d.get('role')=='assistant' and d.get('agent')=='compaction' and d.get('summary') is True]
        assert len(comp)==1,(arm, [(d.get('role'),d.get('agent'),d.get('summary')) for _,d in rows])
        mid,m=comp[0]; summary=[x['text'] for ref,x in parts if ref==mid and x['type']=='text']
        assert summary==['LOCAL-STUB-ARCHIVE-SUMMARY'] and any(x['type']=='compaction' for _,x in parts)
        p3=ordinary(NEXT,sid); ids2,rows2,parts2=native_rows(db)
        assert ids==ids2 and len({p1,p2,p3})==3
        assert any(i==mid and d['text']==summary[0] for i,d in parts2 if d['type']=='text')
        tape=[json.loads(s) for s in (wr/'receipts').read_text().splitlines()]
        si=[i for i,x in enumerate(tape) if x['model']=='summary'];assert len(si)==1
        i=si[0]; summarizer,auto=tape[i:i+2]; fresh=next(x for x in tape if x['pid']==p3 and x['model']=='only' and x['flags']['next_literal'])
        assert summarizer['pid']==auto['pid']==p2 and auto['model']=='only'
        for actual in (auto,fresh):
            assert not actual['flags']['owner_literal'] and actual['flags']['synthetic_summary'] and not actual['flags']['has_deliberate_payload']
            assert actual['flags']['pinned_evidence_any']==actual['flags']['pinned_evidence_system']==(arm=='pinned-native-instructions')
        assert summarizer['flags']['owner_literal'] and summarizer['flags']['has_deliberate_payload']
        assert all(not x['flags']['foreign_fixture'] for x in tape)
        return {'arm':arm,'session_id':sid,'processes':{'first_ordinary':p1,'overflow':p2,'next_explicit_request':p3},
          'token_measure':'The file-local double reports whitespace-token counts of the prompt actually supplied; not a frontier tokenizer. A long synthetic request triggered the actual runtime overflow/compactor.',
          'native_compaction':{'id':mid,'parent':m['parentID'],'runtime_agent':m['agent'],'model_id':m['modelID'],'stored_summary_sha256':SHA(summary[0].encode()),'unchanged_after_reopening':True},
          'summarizer_adapter_request':summarizer,'first_ordinary_after_compaction':auto,'first_explicit_request_in_new_process':fresh,
          'source_read':{'scope':'A','known_prefix':cut,'id':'covenant-notice','source_display_sha256':SHA(cited.encode()),'in_configured_instructions':arm!='bare'},
          'no_model_or_order':True}
def main():
    assert SHA(BIN.read_bytes())=='4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422'
    return {'schema':'og.open-code-native-next-request/1','executable':'OpenCode 1.18.18',
            'probe_type':'real local OpenCode runtime / file-local deterministic model-interface double',
            'arms':[main_arm(s) for s in ('bare','pinned-native-instructions')],
            'limits':'No remote model, provider, actual token quality or real data. The explicit absolute instructions file contains one pre-rendered, scoped read. It is not a dynamic, mandatory, current or production-grade compaction hook.'}
if __name__=='__main__':print(json.dumps(main(),indent=2))
