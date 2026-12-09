"""Read only: independently verify native v2 original, scoped material, native hash and pinned Ed25519 publisher."""
from pathlib import Path
from contextlib import closing
from hashlib import sha256
from decimal import Decimal,ROUND_HALF_UP
import base64,json,re,sqlite3,sys
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import load_pem_public_key,Encoding,PublicFormat
from cryptography.exceptions import InvalidSignature
D=Path(__file__).resolve().parent;P=D.parent/'paper_corrective_lifecycle_v1/original-v1'
ROOT_PIN='e8f73de7fcec8c0bbde9464c5201b29d6ffd3785d2b8db1f84470c8438b9ad96'
class Unavailable(ValueError):pass
def need(x,code):
    if not x:raise Unavailable(code)
def h(b):return sha256(b).hexdigest()
def blob(p,limit,want):
    need(type(want) is str and re.fullmatch('[a-f0-9]{64}',want),'independent_source_pin_required')
    need(p.is_file() and not p.is_symlink() and 0<p.stat().st_size<=limit,'source_not_available')
    b=p.read_bytes();need(h(b)==want,'source_pin_mismatch');return b
def unique(pairs):
    x={}
    for k,v in pairs:need(k not in x,'duplicate_fields');x[k]=v
    return x
def decode(b):return json.loads(b,object_pairs_hook=unique,parse_constant=lambda _: (_ for _ in ()).throw(Unavailable('not_finite')))
def wire(v,sort=True):return json.dumps(v,sort_keys=sort,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
def dec(n):
    need(type(n) in (int,float) and 0<n<=1e7,'unsupported_local_price');v=Decimal(str(n))
    # Deliberately exclude exponent and fractions finer than a currency cent in this independently implemented consumer.
    need(v*100==(v*100).to_integral_value(),'unsupported_price_precision')
    return format(v.normalize(),'f')
def out(reason):return {'schema':'og.read-local-original-occurrence/1','status':'unknown','reason':reason,'scope':None,'original':None,'source_cut':None,'occurrence':None,
    'execution_correction':None,'venue_ack':None,'settlement':None,'reserved_capacity_change':None,'may_act':False}
def check(path,pin,public_pem,pubpin,expected):
    try:
        need(not any(Path(str(path)+x).exists() for x in ('-wal','-shm','-journal')),'database_not_closed')
        blob(path,32<<20,pin)
        pk=load_pem_public_key(blob(public_pem,4096,pubpin));need(isinstance(pk,Ed25519PublicKey),'unsupported_publisher_key')
        fingerprint=h(pk.public_bytes(Encoding.DER,PublicFormat.SubjectPublicKeyInfo));scope=expected['scope']
        need(scope['sourceKeySha256']==fingerprint,'wrong_enrolled_publisher')
        with closing(sqlite3.connect(path.resolve().as_uri()+'?mode=ro&immutable=1',uri=True,isolation_level=None)) as db:
            db.row_factory=sqlite3.Row;db.execute('PRAGMA trusted_schema=OFF');db.execute('PRAGMA query_only=ON');db.execute('BEGIN')
            need(db.execute('PRAGMA integrity_check(2)').fetchone()[0]=='ok','sqlite_integrity_unavailable')
            def meta(k):
                r=db.execute('SELECT v FROM meta WHERE k=?',(k,)).fetchone();return r[0] if r else None
            need(meta('schema')=='2','legacy_or_unenrolled_schema_no_original_receipt')
            need(decode(meta('paper_execution_source_v1'))==scope and meta('mandate_id')==scope['mandateId'],'scope_not_bound')
            policy=decode(meta('paper_policy'));need(policy['ledgerId']==scope['ledgerId'] and policy['parentId']==scope['parentId'],'native_policy_incarnation_mismatch')
            seq=0;prev='0'*64;seen=[];occ_ids={}
            for e in db.execute('SELECT seq,type,order_id,payload,prev_hash,hash FROM events ORDER BY seq'):
                seq+=1
                need(e['seq']==seq and e['prev_hash']==prev and h('|'.join([prev,str(seq),e['type'],e['order_id'] or '',e['payload']]).encode())==e['hash'],'native_event_chain_invalid')
                prev=e['hash'];payload=decode(e['payload']);raw=payload.get('paperExecutionOriginalV1')
                if raw is not None:
                    oid=raw['body']['executionOccurrenceId'];need(oid not in occ_ids,'duplicate_execution_occurrence');occ_ids[oid]=seq
                if e['order_id']==expected['orderId']:seen.append((e,payload))
            head={'seq':seq,'hash':prev};need(wire(head)==wire(expected['exactHead']),'exact_head_not_observed')
            rows=db.execute('SELECT * FROM orders WHERE order_id=? AND client_order_id=? AND action_hash=?',(expected['orderId'],expected['clientOrderId'],expected['actionHash'])).fetchall()
            need(len(rows)==1,'requested_original_not_at_cut');r=rows[0]
            need(r['status']=='filled' and r['fill_price'] is not None,'no_completed_local_effect_at_pinned_cut')
            create=[(e,p) for e,p in seen if e['type'] in ('held','filled')];filled=[(e,p) for e,p in seen if e['type'] in ('filled','approved')]
            need(len(create)==len(filled)==1,'no_unique_native_creation_and_fill');ce,cp=create[0];e,ep=filled[0]
            need(r['seq']==ce['seq'] and (ce['type'],e['type']) in (('held','approved'),('filled','filled')) and ce['seq']<=e['seq'],'invalid_native_state_sequence')
            qty=r['quantity'];symbol=r['symbol'];side=r['side'];price=dec(r['fill_price']);notional=r['notional_cents']
            need(type(qty) is int and 0<qty<=2**53-1 and type(notional) is int and 0<notional<=2**53-1 and side in ('buy','sell') and price==dec(r['trusted_price']) and
                 notional==int((qty*Decimal(price)*100).to_integral_value(rounding=ROUND_HALF_UP)),'incorrect_persisted_fill_material')
            need(r['order_id']=='og_'+h((scope['mandateId']+'|'+r['client_order_id']).encode())[:16],'native_order_id_not_scoped')
            limit=dec(r['limit_price']);act={'m':scope['mandateId'],'symbol':symbol,'side':side,'quantity':qty,'limitPrice':int(limit) if '.' not in limit else float(limit)}
            need(h(wire(act,False))==r['action_hash'],'native_action_hash_not_reproduced')
            names={'clientOrderId':'client_order_id','symbol':'symbol','side':'side','quantity':'quantity','limitPrice':'limit_price','trustedPrice':'trusted_price','notionalCents':'notional_cents'}
            need(all(cp[k]==r[v] for k,v in names.items()),'native_creation_does_not_match_order')
            if e['type']=='approved':need(ep['actionHash']==r['action_hash'],'approval_not_bound_to_action')
            env=ep['paperExecutionOriginalV1'];need(set(env)=={'body','signature'},'unsupported_receipt_envelope')
            b=env['body'];oid=b['executionOccurrenceId'];when=b['sourceReportedAtMs']
            need(type(when) is int and 0<=when<2**53 and re.fullmatch('[a-f0-9]{32}',oid) and occ_ids[oid]==e['seq'],'invalid_source_occurrence')
            order={'id':r['order_id'],'clientId':r['client_order_id'],'actionHash':r['action_hash'],'symbol':symbol,'side':side}
            expectedbody={'type':'orderguard.local-paper.original-execution.v1','source':'L8_local_full_at_trusted_price','scope':scope,'executionOccurrenceId':oid,'revision':1,
                'order':order,'executed':{'units':qty,'unit':'instrument_units','priceUsdPerUnit':price,'notionalUsdCents':notional},'sourceReportedAtMs':when,
                'knownBy':{'eventType':e['type'],'seq':e['seq'],'previousHash':e['prev_hash']}}
            need(wire(b)==wire(expectedbody),'signed_claim_does_not_match_native_event_and_row')
            sig=env['signature'];need(type(sig) is str and re.fullmatch('[A-Za-z0-9_-]{86}',sig),'invalid_publisher_signature')
            rawsig=base64.urlsafe_b64decode(sig+'==');need(base64.urlsafe_b64encode(rawsig).decode().rstrip('=')==sig,'noncanonical_signature')
            pk.verify(rawsig,wire(b))
            result=out(None)|{'status':'verified_local_original_occurrence','scope':scope,'original':order,'source_cut':{'physical_sha256':pin,'native_head':head,'order_creation_seq':ce['seq'],'order_creation_hash':ce['hash']},
                'occurrence':{'id':oid,'revision':1,'source_event_type':e['type'],'source_event_seq':e['seq'],'source_event_hash':e['hash'],'executed':b['executed'],
                    'source_reported_at_ms':when,'signed_body_sha256':h(wire(b)),'publisher_public_key_spki_sha256':fingerprint,'signature_verified':True}}
        blob(path,32<<20,pin)
        return result
    except Unavailable as ex:return out(str(ex))
    except InvalidSignature:return out('publisher_signature_refused')
    except (OSError,sqlite3.Error,ValueError,TypeError,KeyError,IndexError,AttributeError,OverflowError):return out('source_material_not_verifiable')
def case(case_name='original'):
    try:
        need(case_name in ('original','approved','held'),'unknown_case');pins=decode(blob(P/'pins.json',16384,ROOT_PIN))
        qp='read-'+case_name+'.json';db='held-cut.sqlite' if case_name=='held' else 'paper.sqlite'
        q=decode(blob(P/qp,8192,pins[qp]))
        return check(P/db,pins[db],P/'source-public.pem',pins['source-public.pem'],q)
    except (OSError,KeyError,TypeError,ValueError):return out('trusted_case_unavailable')
if __name__=='__main__':print(json.dumps(case(*(sys.argv[1:])),indent=2))
