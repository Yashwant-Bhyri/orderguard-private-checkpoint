"""Local synthetic ledger and lookup catalog. There is no network or external receiver."""
import hashlib,json,sqlite3,sys
from pathlib import Path
def canon(x):return json.dumps(x,sort_keys=True,separators=(',',':'),allow_nan=False).encode()
def sha(x):return hashlib.sha256(canon(x)).hexdigest()
def order(book):
    return dict(tenant='museum',book=book,receiver='mock-source-1',incarnation='order-'+book+'-v1',reservation='reserve-'+book,
                generation=3,client_key='intent-'+book,symbol='SYN',quantity=2,price_cents=1000)
def db(path,ro=False):
    if ro:return sqlite3.connect(Path(path).resolve().as_uri()+'?mode=ro',uri=True)
    return sqlite3.connect(path)
def submit(remote,req):
    # Deliberately does *not* deduplicate: accidental second dispatch would create a second effect.
    conn=db(remote)
    try:
        with conn:
            conn.execute('CREATE TABLE IF NOT EXISTS effects(n INTEGER PRIMARY KEY,book TEXT,req TEXT,digest TEXT)')
            n=conn.execute('INSERT INTO effects(book,req,digest) VALUES(?,?,?)',(req['book'],canon(req).decode(),sha(req))).lastrowid
        return n
    finally:conn.close()
def lookup(remote,variant):
    c=db(remote,True); n,req,dig=c.execute("SELECT n,req,digest FROM effects WHERE book='A'").fetchone();c.close()
    o=json.loads(req)
    rc={k:o[k] for k in ('tenant','book','receiver','incarnation','reservation','generation','client_key')}
    rc.update({'command_sha256':dig,'effect_ref':f'mock-source-1/{n}','effect_status':'applied_final','filled':o['quantity'],'notional_cents':o['quantity']*o['price_cents'],'currency':'USD','fees_cents':0})
    view={'version':1,'source':'mock-source-1','query':'review-A-1','source_cut':101,'result':'found','receipt':rc}
    if variant=='authenticated_unscoped_absence':view.update(result='not_found',receipt=None)
    elif variant=='prior_cut':view['source_cut']=100
    elif variant=='wrong_receiver':view['source']='other-source'
    elif variant=='other_order_incarnation':rc['incarnation']='order-A-v2'
    elif variant=='other_book':rc['book']='B'
    elif variant=='other_client_id':rc['client_key']='different'
    elif variant=='changed_request_body':rc['command_sha256']=sha({**o,'quantity':3})
    elif variant=='other_reservation_generation':rc['generation']=4
    elif variant=='not_final':rc['effect_status']='pending'
    elif variant=='wrong_quantity':rc['filled']=1
    elif variant=='previous_lookup_challenge':view['query']='review-A-0'
    elif variant not in ('exact_link','source_bytes_modified_in_transit'):raise ValueError(variant)
    return view
