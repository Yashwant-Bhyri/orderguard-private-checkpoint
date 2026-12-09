"""Independent readback of two existing paperwork images, one receiver, and six released reads. Writes nothing."""
from datetime import datetime
from pathlib import Path
from unittest.mock import patch
import hashlib,json,os,sys,subprocess
import httpx
D=Path(__file__).resolve().parent; ROOT=D.parents[2]; sys.path.insert(0,str(ROOT/'python'))
from orderguard_mcp import core
SRC=D.parent/'paper_due_after_receiver_gap_v1'; V=D.parent/'paper_original_effect_readback_v1'
PINS={'before.accountability.json':'47cdad01ba39127aa5dd5dcd2202f558dcb4645185a16a1a26ef95172bb00812',
      'after.accountability.json':'1ec4e54fa3d32313a52ba3b452a5884b5773373166a204c498612c4cf8605028',
      'observed.json':'1c91ed57360e4b7438f3825c47a4e727db414c8b29ad5940df842f5ce665a4c0'}
TARGET=('isolated-tenant','paper-book','1df121f076fc362f144dfdad2500e1d2','849c53d10430723a','849c53d10430723a',
        '169112d787a96d92acc2cad9646f2b2c756b49718504780bccea58dfc49dd40b',
        'paper-sim-approval','og_2d3f08020b9d0386','c60a1a855cd74a2f86cbac3ed9fb1a157ecf8463bccdf9ab6ae5dfc890808cce')
def read_inputs():
    acc={}
    for name,digest in PINS.items():
        b=(SRC/name).read_bytes();assert hashlib.sha256(b).hexdigest()==digest;acc[name]=json.loads(b)
    return acc
def checked(r):
    return (r['status']=='verified_local_original_occurrence' and r['occurrence']['signature_verified'] is True and
        tuple(r['scope'][k] for k in ('tenantId','bookId','ledgerId','parentId','mandateId','sourceKeySha256'))+
        tuple(r['original'][k] for k in ('clientId','id','actionHash'))==TARGET)
def run():
    assert __debug__,'verification cannot run under python -O'
    raw=read_inputs(); before=raw['before.accountability.json'];after=raw['after.accountability.json'];steps=raw['observed.json']['steps']
    assert {k:v for k,v in before.items() if k!='items'}=={k:v for k,v in after.items() if k!='items'}
    assert [x['id'] for x in before['items']]==[x['id'] for x in after['items']]==['B1','B2']
    b,s=before['items'];z,s2=after['items'];assert s==s2 and s['status']=='open'
    assert b['due']==z['due']==s['due']=='2030-02-03' and b['opened']==z['opened']==s['opened']
    assert b['status']=='open' and z['status']=='closed'
    assert sorted(k for k in set(b)|set(z) if b.get(k)!=z.get(k))==['closed','resolution','status']
    env={'PATH':os.environ['PATH'],'NODE_PATH':str(ROOT.parent/'orderguard/node_modules'),'TSX_DISABLE_CACHE':'1','NODE_NO_WARNINGS':'1'}
    def call(argv):return json.loads(subprocess.check_output(argv,env=env,timeout=12))
    facts={k:call([sys.executable,'-B',str(V/'verify_source.py'),k]) for k in ('held','original','approved')}
    assert facts['held']['reason']=='no_completed_local_effect_at_pinned_cut' and facts['held']['occurrence'] is None
    assert facts['original']['status']=='verified_local_original_occurrence' and not checked(facts['original'])
    ok=facts['approved'];assert checked(ok);e=ok['occurrence'];ev=e['source_event_hash']
    assert e['executed']['units']==60 and e['source_event_seq']==3 and e['source_event_type']=='approved'
    assert ev in z['resolution'] and facts['original']['occurrence']['source_event_hash'] not in z['resolution']
    assert z['closed']=='2030-02-04T10:05:00Z'
    wire={name:call(['node',str(V/'compat/snapshot.cjs'),filename]) for name,filename in [('early','held-cut.sqlite'),('later','paper.sqlite')]}
    def run_read(label,filename,wire_name):
        clock=datetime.fromisoformat(steps[label]['at']);bookfile=SRC/filename;gets=[]
        state=core._State();state.orders=[{'id':'stale-do-not-use','ticker':'STALE-TEST','side':'buy','qty':777,'status':'held'}]
        def fetch(req):
            assert req.method=='GET' and str(req.url)=='https://fixture.invalid/snapshot';gets.append(req.method)
            if wire_name is None: raise httpx.ConnectError('fixture disconnect',request=req)
            return httpx.Response(200,json=wire[wire_name],request=req)
        addr={'ORDERGUARD_ACCOUNT_READ_POLICY':'receiver_required','ORDERGUARD_RECEIVER_URL':'https://fixture.invalid'}
        with (patch.dict(os.environ,addr,clear=True),patch.object(core,'_ledger_path',lambda:bookfile),
              patch.object(core,'_now',lambda:clock),patch.object(core,'_S',state),
              patch.object(core,'_snapshot_http_client',lambda **kw:httpx.Client(transport=httpx.MockTransport(fetch),**kw))):
            # Exact duty lookup is bookkeeping only; it must not even perform another GET.
            ag=core.ledger_view();named=[core.ledger_view(item_id=x) for x in ('B1','B2')]
        assert ag['ok'] and all(r['ok'] for r in named) and gets==['GET']
        assert 'stale-do-not-use' not in json.dumps([ag,named]) and 'STALE-TEST' not in json.dumps([ag,named])
        recorded=steps[label]['public_agenda']
        assert {k:ag.get(k) for k in recorded}==recorded and set(recorded)==({'book_source','open','open_orders'} | ({'account_read'} if wire_name is None else set()))
        assert all(r['owner_delivery']['status']==r['independent_fulfillment']['status']=='not_established_by_this_read' for r in named)
        assert all(r['item']['due']=='2030-02-03' for r in named) and named[1]['item']['bookkeeping_status']=='open'
        if wire_name is None:
            assert ag['open_orders'] is None and ag['account_read']['reason']=='receiver_read_failed'
        if label=='overdue_gap':
            assert any(line.startswith('B1 obligation') and 'OVERDUE by 1 day(s)' in line for line in ag['digest'].splitlines())
        return {'open_orders':None if ag['open_orders'] is None else [r['id'] for r in ag['open_orders']],
                'bookkeeping':{r['item']['id']:r['item']['bookkeeping_status'] for r in named}}
    views={}
    for label,wire_name in [('start','early'),('due_gap',None),('overdue_gap',None),('wrong','later'),('restored','later'),('replay','later')]:
        views[label]=run_read(label,'after.accountability.json' if label=='replay' else 'before.accountability.json',wire_name)
    assert views['start']['open_orders']==[TARGET[-2]] and views['wrong']['open_orders']==[]
    assert views['wrong']['bookkeeping']['B1']=='open' and views['restored']['bookkeeping']['B1']=='open' and views['replay']['bookkeeping']['B1']=='closed'
    assert read_inputs()==raw
    return {'schema':'og.due-receiver-independent-read/1','original_deadline':'2030-02-03','reopened_earlier_and_later_receiver_heads':[2,3],
            'same_book_other_occurrence':{'valid_local_signature':True,'units':facts['original']['occurrence']['executed']['units'],'qualifies_for_B1_review':False},
            'restored_exact_occurrence':{'native_event_hash':ev,'units':60,'qualifies_for_B1_review':True},'phase_agendas_before_any_closure':views,
            'only_saved_changes':['B1.status','B1.closed','B1.resolution'],'B2_identical':True,'original_due_dates_preserved':True,
            'economic_discharge':None,'owner_delivery':None,'scope_binding':'separately enrolled fixture mapping, not a durable native duty foreign key'}
if __name__=='__main__': print(json.dumps(run(),indent=2))
