"""One actual opt-in test of the native R5 PaperLedgerStore with signed fixture child delegations."""
import base64,contextlib,hashlib,json,os,shutil,sqlite3,subprocess,sys,tempfile
from pathlib import Path
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from barrier import observe_and_release,setup
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2];CORE=HERE.parent/'paper_shared_capacity_v1';CLI=CORE/'fixture.cjs'
PINS={'fixture.cjs':'74c77e966be04faaed80538ac236e1db4315081c24d1418215cc750cc8a22095','adapter.cjs':'c228c8e99ee34ab9fe491f17bca49902c08faf656fbdb1ab11ad08c887cd5c59','install.sql':'1596ecec1cdb2588de208c06ef34967304784373d5e03057d465221a0eeeedf4'}
def h(x):return hashlib.sha256(x).hexdigest()
def canonical(o):return json.dumps(o,sort_keys=True,ensure_ascii=False,separators=(",",":")).encode()
def verifyenv(env,pem,domain):
    body=env['body'];load_pem_public_key(pem).verify(base64.b64decode(env['sig'],validate=True),domain.encode()+b'\0'+canonical(body));return body
def state(d):
    # Actual native charge table is the sole economic source; cap_request is intake only.
    with contextlib.closing(sqlite3.connect((d/'paper.sqlite').as_uri()+'?mode=ro',uri=True)) as db:
        db.row_factory=sqlite3.Row;db.execute("PRAGMA query_only=ON");db.execute("BEGIN")
        pools=[dict(x) for x in db.execute("SELECT pool_id,owner_id,account_id,epoch,day,currency,cap_minor,budget_key FROM cap_pool ORDER BY pool_id")]
        rows=[dict(x) for x in db.execute("SELECT o.idempotency_key AS original,o.budget_notional_minor AS cents,o.budget_key,o.intent_hash,o.cancelled,r.mandate_id FROM paper_orders o LEFT JOIN cap_request r ON o.idempotency_key=r.original_id ORDER BY o.idempotency_key")]
        intake=[dict(x) for x in db.execute("SELECT original_id,mandate_id,request_hash FROM cap_request ORDER BY original_id")]
    assert len({p['budget_key'] for p in pools})==2 and all(x['cancelled']==0 for x in rows)
    charges={p['pool_id']:sum(x['cents'] for x in rows if x['budget_key']==p['budget_key']) for p in pools}
    return {'pools':pools,'aggregate_cents':charges,'physical_rows':rows,'intakes':intake}
def run():
    assert all(h((CORE/k).read_bytes())==v for k,v in PINS.items()) and h((HERE/'expected.md').read_bytes())=='fcbf12781e401775bc9c9e491be7da923cf0aa2fee56ab05e730f5cddef166b3'
    node=shutil.which('node');assert node and sys.platform=='darwin'
    with tempfile.TemporaryDirectory(prefix="og-pair-accept-") as tmp:
        tmp=Path(tmp).resolve();d=tmp/'native';sync=tmp/'rendezvous';setup(sync)
        def spawn(*args):
            options=['/usr/bin/sandbox-exec','-p',f'(version 1)(allow default)(deny network*)(deny file-write*)(allow file-write* (subpath "{tmp}"))',node,str(CLI),args[0],str(d),*map(str,args[1:])]
            env={'PATH':str(Path(node).parent)+':/usr/bin:/bin','TMPDIR':str(tmp),'HOME':str(tmp),'NODE_PATH':str(ROOT.parent/'orderguard'/'node_modules'),'TSX_DISABLE_CACHE':'1','LANG':'en_US.UTF-8'}
            return subprocess.Popen(options,env=env,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
        def collect(proc):
            out,err=proc.communicate(timeout=23)
            if proc.returncode:raise RuntimeError(err.decode(errors='replace')[-900:])
            return json.loads(out) if out else None
        collect(spawn('create'));collect(spawn('attempt','prior-P'));collect(spawn('attempt','prior-Q'))
        opening=state(d);assert opening['aggregate_cents']=={'pool-P':2000,'pool-Q':500}
        # Re-verify only this knowingly synthetic enrollment with its explicitly trusted fixture key.
        issuer=(d/'issuer.pem').read_bytes()
        enr=verifyenv(json.loads((d/'enrollment.json').read_bytes()),issuer,'pool-enrollment/1')
        children=[verifyenv(o,issuer,'child-delegation/1') for o in enr['children']]
        children={x['mandate_id']:x for x in children}
        requests={}
        for name in ('p-red','p-blue','q-green'):
            env=json.loads((d/'requests'/(name+'.json')).read_bytes());key=children[env['body']['mandate_id']]
            requests[name]=verifyenv(env,key['public_key'].encode(),'paper-request/1')
        procs={p:spawn('attempt','p-'+p,sync) for p in ('red','blue')};per_party={}
        def check(f):
            for k,x in f.items():
                q=requests['p-'+k];g=children[k];sc=x['scope']
                assert x['original']==q['original_id'] and x['caller']==g['caller_id']==q['caller_id'] and x['mandate']==q['mandate_id']==k
                assert sc=={'owner':q['owner_id'],'account':q['account_id'],'pool':g['pool_id'],'epoch':q['epoch'],'day':q['day'],'currency':q['currency']}
                assert x['charge_minor']==q['quantity']*q['price_minor'] and x['preview']=={'individually_eligible':True,'child_used_minor':0,'parent_used_minor':2000}
                assert x['intent_hash']==h(canonical(q));per_party[k]=x
            assert len({x['caller'] for x in f.values()})==len({x['mandate'] for x in f.values()})==2
            assert f['red']['scope']==f['blue']['scope'] and f['red']['enrollment_hash']==f['blue']['enrollment_hash']
            assert {x['charge_minor'] for x in f.values()}=={5500,6000}
        def frozen():
            cut=state(d);assert cut['physical_rows']==opening['physical_rows'] and cut['aggregate_cents']==opening['aggregate_cents']
            assert {x['original_id'] for x in cut['intakes']}=={'prior-P','prior-Q','p-red','p-blue'}
            for x in per_party.values():assert any(v['original_id']==x['original'] and v['request_hash']==x['intent_hash'] for v in cut['intakes'])
            return {'actual_parent_charge_cents':cut['aggregate_cents'],'economic_row_ids':[v['original'] for v in cut['physical_rows']],'both_signed_intakes_present':True,'no_contender_economic_rows_yet':True}
        try:
            barrier=observe_and_release(sync,procs,frozen,check,timeout=12)
            pair={p:collect(v) for p,v in procs.items()}
        finally:
            for proc in procs.values():
                if proc.poll() is None:proc.kill()
                proc.wait()
        assert {r['native_kind'] for r in pair.values()}=={'inserted','budget-exceeded'}
        win=next(k for k,r in pair.items() if r['native_kind']=='inserted');lose=next(k for k in pair if k!=win)
        assert pair[lose]['reason']=='shared_ceiling' and all(r['source']=='local PaperLedgerStore.commit return' and r['venue_ack'] is None for r in pair.values())
        post=state(d)
        assert post['aggregate_cents']=={'pool-P':2000+per_party[win]['charge_minor'],'pool-Q':500} and post['aggregate_cents']['pool-P']<=10000
        assert [r['original'] for r in post['physical_rows'] if r['original'].startswith('p-')]==['p-'+win]
        green=collect(spawn('attempt','q-green'));last=state(d)
        assert green['native_kind']=='inserted' and green['charged_by_this_call_minor']==6500 and green['scope']['pool']=='pool-Q'
        assert green['scope']['owner']!=pair[win]['scope']['owner'] and last['aggregate_cents']=={'pool-P':post['aggregate_cents']['pool-P'],'pool-Q':7000}
        assert [v for v in last['physical_rows'] if v['original']!='q-green']==post['physical_rows'] and len(last['physical_rows'])==4
        return {'schema':'og.independent-paper-shared-capacity/1','scope':'opt-in same-file R5 PaperLedgerStore, synthetic signed delegated child+request intake, USD cents at one UTC day, no production two-human-mandate enrollment or broker call',
            'pinned_builder_sources':PINS,'units':'USD cents, native local charge, not cash settlement or executed quantity','fixture_signatures_verified':True,
            'barrier':barrier,'both_staged_in_same_scope':per_party['red']['scope'],'independent_funding_scopes_at_open':opening['pools'],
            'native_contender_outcomes':{k:{'original':r['original'],'caller':r['caller'],'child_mandate':r['mandate'],'intent_sha256':r['intent_hash'],'proposed_cents':r['charge_minor'],'locally_reported':r['native_kind'],'reason':r['reason'],'new_cents':r['charged_by_this_call_minor']} for k,r in pair.items()},
            'winner':win,'loser':lose,'P_after_race_cents':post['aggregate_cents']['pool-P'],'Q_after_race_cents':500,'independent_Q_control':{'submitted_after_pair':True,'original':green['original'],'new_cents':6500,'native_return':green['native_kind'],'previous_P_rows_identical_after_Q':True},
            'final_physical_charges':last['aggregate_cents'],'final_physical_rows':last['physical_rows'],'loser_intake_does_not_record_native_refusal':True,
            'unestablished':['simultaneous final database writes (the native transaction may serialize)','general multi-host concurrency, crashes/response delivery or campaign win frequencies','live multi-human enrollment, external execution, owner delivery or authority to release']}
if __name__=='__main__':print(json.dumps(run(),indent=2))
