"""Read-only inspection of saved public test evidence; never import or invoke a transport or writer."""
import ast,hashlib,json,sqlite3
from contextlib import closing
from pathlib import Path
ROOT=Path(__file__).resolve().parents[3]
SDK='python/orderguard_mcp/core.py';BROKER='python/orderguard_guard/broker.py';DUTIES='python/orderguard_guard/accountability.py'
FILE='python/orderguard_guard/ledger_store.py';GATEWAY='python/orderguard_trade/gateway.py'
NATIVE='research/order_engine/sdk_recovery_boundary_v1/observed.json'
MOCK='research/memory_architecture/w1_receipt_identity_gate/unknown_adapter_candidate/durable_mock_restart/examples/strong/caller.db'
def sha(b):return hashlib.sha256(b).hexdigest()
def scope(path,qualified):
    n=ast.parse((ROOT/path).read_text())
    for name in qualified.split('.'):n=next(a for a in n.body if isinstance(a,(ast.FunctionDef,ast.ClassDef)) and a.name==name)
    return n
def calls(f):return [(c.lineno,ast.unparse(c.func)) for c in ast.walk(f) if isinstance(c,ast.Call)]
def receipt():
    native=(ROOT/NATIVE).read_bytes();assert sha(native)=='49a53407026fdf2e3cb5dbcb695a222ef383212ee633867091a38ae0fe6e1931'
    nr=json.loads(native);assert nr['sdk_durable_unknown_record']=='NOT_ESTABLISHED' and nr['native_read']['original_delivery'] is None
    p=ROOT/MOCK;pin=sha(p.read_bytes());assert pin=='e03645204539f31562ff5c52289942f23d92959a8ca62e625d1975e8fe998bf1' and not any(Path(str(p)+s).exists() for s in ['-wal','-shm','-journal'])
    with closing(sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)) as c:
        jobs=[{'fixture_intent':i,'status':s,'material_fields':sorted(json.loads(b))} for i,s,b in c.execute('select intent,status,body from jobs order by intent')]
        counts=dict(c.execute('select intent,count(*) from attempts group by intent'))
    assert pin==sha(p.read_bytes()) and counts=={'explicit-A':2} and jobs[0]['status']=='acknowledged' and jobs[1]['status']=='enrolled'
    r=calls(scope(SDK,'submit_order')); link=calls(scope(SDK,'_router')); isroute=any('.route' in s for _,s in r)
    assert isroute and any(s=='ReceiverPaperBroker' for _,s in link) and not any(s in ('_save_ledger','_load_ledger','LedgerStore','FileLog','ReservationLedger') for _,s in r+link)
    ld=[s for _,s in calls(scope(SDK,'_load_ledger'))]; sv=[s for _,s in calls(scope(SDK,'_save_ledger'))]
    assert 'ACC.Ledger.loads' in ld and 'tmp.replace' in sv
    called_before={s:no for no,s in calls(scope(GATEWAY,'Gateway._send'))}
    assert called_before['self.ledger.transition']<called_before['self.broker.place']
    return {'evidence_kind':'current-source call graph + existing closed fixture SQLite/receipt read only; NOT a send or crash test',
            'python_mcp_submit_routes_via_receiver_paper_broker':isroute,'mcp_raw_accountability_io':{'load':'ACC.Ledger.loads(raw JSON)','save':'write temp, Path.replace'},
            'test_only_mock_caller_db':{'sha256':pin,'jobs':jobs,'attempts':counts,'bound_to_python_mcp_route':False},
            'separate_practice_gateway_source_order':['ledger.transition(SUBMITTED)','PracticeBroker.place'],
            'existing_receiver_witness_sha256':sha(native),'prior_sdk_ownership_result':nr['sdk_durable_unknown_record'],
            'fresh_production_send_count':0,'source_sha256':{s:sha((ROOT/s).read_bytes()) for s in [SDK,BROKER,DUTIES,FILE,GATEWAY]}}
if __name__=='__main__':print(json.dumps(receipt(),indent=2))
