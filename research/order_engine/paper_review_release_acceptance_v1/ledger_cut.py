"""Evidence reader only: given already pinned, closed native SQLite bytes, summarize without executing an economic path."""
import base64,hashlib,json,math,sqlite3
from decimal import Decimal
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from pathlib import Path
def need(ok,why):
    if not ok:raise ValueError(why)
def sha(b):return hashlib.sha256(b).hexdigest()
def number(x):
    need(type(x) in (float,int) and math.isfinite(x) and 0<x<100000000 and Decimal(str(x)).as_tuple().exponent>=-8,'unsupported money lexeme')
    return int(x) if x==int(x) else x
def cut(path,pin):
    """Hash-chain verifier + direct material/status snapshot for the small signed-policy paper fixture, not production ledger audit."""
    path=path.resolve(strict=True)
    need(path.suffix=='.sqlite' and not Path(str(path)+'-wal').exists() and not Path(str(path)+'-journal').exists(),'requires sealed checkpointed SQLite file, no sidecar')
    raw=path.read_bytes()
    need(sha(raw)==pin,'unregistered SQLite bytes')
    need(raw[:16]==b'SQLite format 3\0' and len(raw)<64*1024*1024,'not bounded closed native bytes')
    db=sqlite3.connect(path.as_uri()+'?mode=ro&immutable=1',uri=True);db.row_factory=sqlite3.Row
    try:
        db.execute('PRAGMA query_only=ON');db.execute('PRAGMA trusted_schema=OFF')
        need(db.execute('pragma quick_check').fetchone()[0]=='ok','sqlite integrity')
        selected={r['k']:r['v'] for r in db.execute("SELECT k,v FROM meta WHERE k IN ('mandate_id','paper_policy','revoked_seq')")}
        pol=json.loads(selected['paper_policy']); need(pol['parentId']==selected['mandate_id'],'parent not native mandate id')
        prev='0'*64; events=[]; holds={}; book={}
        for e in db.execute('SELECT seq,type,order_id,payload,prev_hash,hash FROM events ORDER BY seq'):
            s,t,i,p,pr,h=e
            need(s==len(events)+1 and pr==prev and h==sha('|'.join([pr,str(s),t,i or '',p]).encode()),'broken native chain')
            body=json.loads(p)
            events.append({'seq':s,'type':t,'order_id':i,'hash':h})
            if t=='held':holds[i]=body
            if t=='approved':book.setdefault(i,[]).append(body['actionHash'])
            prev=h
        rows={}
        for r in db.execute('SELECT * FROM orders ORDER BY seq'):
            oid=r['order_id'];need(oid not in rows,'duplicate order')
            mat={'m':selected['mandate_id'],'symbol':r['symbol'],'side':r['side'],'quantity':r['quantity'],'limitPrice':number(r['limit_price'])}
            need(sha(json.dumps(mat,ensure_ascii=False,separators=(',',':')).encode())==r['action_hash'],'native terms digest mismatch')
            need('og_'+sha((selected['mandate_id']+'|'+r['client_order_id']).encode())[:16]==oid,'native order identity mismatch')
            need(Decimal(str(r['trusted_price']))*r['quantity']*100==Decimal(r['notional_cents']),'fixture notional differs')
            if oid in holds:
                h=holds[oid]
                need(h['clientOrderId']==r['client_order_id'] and h['symbol']==r['symbol'] and h['side']==r['side'] and h['quantity']==r['quantity'] and h['notionalCents']==r['notional_cents'] and h['limitPrice']==r['limit_price'] and h['trustedPrice']==r['trusted_price'],'hold/row material differs')
            need(all(d==r['action_hash'] for d in book.get(oid,[])),'approved wrong material')
            need((r['status']=='filled' and r['fill_price']==r['trusted_price']) or (r['status'] in ('held','cancelled') and r['fill_price'] is None),'unexpected local fill/status')
            rows[oid]={'client_order_id':r['client_order_id'],'symbol':r['symbol'],'side':r['side'],'quantity':r['quantity'],'limit_price':r['limit_price'],'trusted_price':r['trusted_price'],'notional_cents':r['notional_cents'],'action_hash':r['action_hash'],'status':r['status'],'fill_price':r['fill_price'],'approved_events':len(book.get(oid,[]))}
        return {'file_sha256':sha(raw),'ledger':pol['ledgerId'],'parent':pol['parentId'],'policy_revision':pol['revision'],'revoked_seq':selected.get('revoked_seq'),'head':{'seq':len(events),'hash':prev},'events':events,'orders':rows}
    finally:
        db.close();need(sha(path.read_bytes())==pin,'source changed during read')
def signed(envelope,public):
    """Verify the exact publicly enrolled fixture owner bytes. Do not infer the human, assertion or consent."""
    if public.startswith(b'-----BEGIN PUBLIC KEY-----'):
        key=load_pem_public_key(public);need(isinstance(key,Ed25519PublicKey),'unexpected signer')
    else:key=Ed25519PublicKey.from_public_bytes(base64.b64decode(public,validate=True))
    doc=base64.b64decode(envelope['payload'],validate=True)
    key.verify(base64.b64decode(envelope['signature'],validate=True),doc)
    return {'body':json.loads(doc),'payload_sha256':sha(doc)}
