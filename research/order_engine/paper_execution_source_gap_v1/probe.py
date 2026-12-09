"""Observe existing closed development files; never source a corrective execution from a price/position delta."""
from pathlib import Path
import hashlib,json,sqlite3,subprocess,sys
D=Path(__file__).resolve().parent;R=D.parents[2]
sys.path.insert(0,str(R/'python'))
from orderguard_guard.broker import ReceiverPaperBroker,SnapshotUnavailable
SOURCE=D.parent/'paper_revocation_race_v1';C=SOURCE/'cases/clean';POOL=D.parent/'paper_shared_capacity_v1/observed'
TAPE=R/'research/memory_architecture/w1_paper_order_lifecycle/fixture/tape/events.jsonl'
def sha(b):return hashlib.sha256(b).hexdigest()
def verify(p,want):
    assert p.is_file() and not p.is_symlink() and sha(p.read_bytes())==want
def native():
    pin=(SOURCE/'pins.txt').read_bytes()
    assert sha(pin)=='07c6378165367b6cd0afd1bf3b579c9dd04a234b42cb2b2703b469c06509bb11'
    pins={n:h for h,n in [s.split() for s in pin.decode().splitlines()]}
    for n in ('custody.json','caller-enrollment.json','receiver.sqlite'):verify(C/n,pins['cases/clean/'+n])
    c=json.loads((C/'custody.json').read_bytes())
    v=json.loads(subprocess.check_output(['node',str(SOURCE/'closed.mjs'),str(C)],timeout=12))
    assert v['chain_verified'] and v['cut']==c['head'] and v['physical_sha256']==c['physical_sha256'] and v['orders_total']==1
    r,=v['orders_for_original'];e,=v['events']
    assert e['type']==r['status']=='filled' and e['order_id']==r['order_id'] and e['hash']==v['cut']['hash']
    return c,v,r,e
def run():
    c,v,r,e=native()
    # Reconstruct *only* the public ReceiverCore.orders() row projection of the actual verified closed row.
    surface={'orderId':r['order_id'],'clientOrderId':r['client_order_id'],'symbol':r['symbol'],'side':r['side'],'quantity':r['quantity'],
             'status':r['status'],'limitPrice':r['limit_price'],'fillPrice':r['fill_price'],'notionalUsd':r['notional_cents']/100,'seq':e['seq']}
    class Read:
        def __init__(self,row):self.row=row
        def snapshot(self):return {'orders':[self.row],'ledgerIntegrity':v['chain_verified']}
    broker=lambda row:ReceiverPaperBroker(Read(row))
    assert broker(surface).positions()=={'SYN':40}
    out={'scope':{k:c[k] for k in ('tenant','book','mandate_id','receiver_epoch')},'original':{'client_order_id':r['client_order_id'],'native_order_id':r['order_id']},
     'source':{'physical_sha256':v['physical_sha256'],'native_head':v['cut'],'local_event_type':e['type'],'native_event_seq':e['seq'],'native_event_hash':e['hash']},
     'local_simulated_full_fill':{'units':r['quantity'],'unit':v['quantity_unit'],'price':r['fill_price'],'price_unit':v['price_unit']},
     'venue_execution_id':None,'active_execution_revision':None,'replacement_or_bust':None,'external_outcome':None,'accounting_adjustment':None}
    verify(TAPE,'7a2d403ffc2e23090280cfbac8e6ac090e5eb297bd8e0ca7654d7e09e1d60658')
    fixes=[x for x in map(json.loads,TAPE.read_bytes().splitlines()) if x['fact']['type']=='fill_corrected']
    fix,=fixes;assert fix['fact']['revises']=='E2' and fix['fact']['units']==18
    assert fix['binding']['native_order_id']!=r['order_id'] and fix['binding']['native_creation_sha256']!=e['hash']
    # Read-only shape-boundary control: a separately authored, correction-shaped observation
    # cannot be appended as evidence to the existing legacy all-or-none SDK contract.
    augmented={**surface,'executionCorrection':fix['fact']};stops={}
    for op in ('positions','cash'):
        try:getattr(broker(augmented),op)()
        except SnapshotUnavailable as ex:stops[op]=ex.code
        else:raise AssertionError('legacy reader incorrectly promoted an unrepresented execution schema')
    assert set(stops.values())=={'unsupported_execution_schema'}
    # Newly implemented R5 cap path: genuine durable charge, not execution evidence.
    pins=json.loads((POOL/'pins.json').read_bytes());assert sha((POOL/'pins.json').read_bytes())=='0fdf2a030dcf174575a31fb6eaa1bde3d716e63d5eecd2c878a9d893280907a6'
    f=POOL/'paper.sqlite';verify(f,pins['paper.sqlite']);assert not any(Path(str(f)+s).exists() for s in ('-wal','-shm','-journal'))
    db=sqlite3.connect(f.as_uri()+'?mode=ro&immutable=1',uri=True)
    try:
        db.execute('PRAGMA query_only=ON')
        x=db.execute("SELECT execution_json,budget_notional_minor,budget_currency FROM paper_orders WHERE idempotency_key='p-red'").fetchall()
        assert len(x)==1;payload=json.loads(x[0][0]);assert payload=={'kind':'paper_order_accounting_only'}
    finally:db.close()
    verify(f,pins['paper.sqlite']);assert native()[1]==v
    return out,{'source_question':'Does one named existing paper output own an amendable per-execution history?',
        'answer':'not_established_for_surveyed_sources','r5_actual_typed_record':{'source_sha256':pins['paper.sqlite'],'kind':payload['kind'],'recorded_charge_minor':x[0][1],'currency':x[0][2],'execution_units':None},
        'authored_tape_only':{'occurrence':fix['occurrence'],'effect_id':fix['fact']['effect_id'],'revises':fix['fact']['revises'],'tape_sha256':sha(TAPE.read_bytes()),'bound_to_same_native_order':False},
        'existing_sdk_read_on_unrepresented_correction':stops,'native_reader_before_and_after_equal':True,'transaction_writer_tested':False,
        'corrected_execution_total':None,'corrected_cash_or_release':None,'unaffected_second_order_after_real_correction':None}
if __name__=='__main__':
    src,cap=run();print(json.dumps(src if sys.argv[1:]==['native'] else cap,indent=2))
