"""Independent verification of fixture enrollment/child/request; not issuer authentication outside this pinned case."""
import base64,json
from decimal import Decimal
from cryptography.hazmat.primitives.serialization import load_pem_public_key
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.exceptions import InvalidSignature
from pinned import need,obj,sha,Unknown

def norm(v):
    if isinstance(v,dict):return {k:norm(x) for k,x in v.items()}
    if isinstance(v,list):return [norm(x) for x in v]
    if type(v) is float:
        need(0.01<=v<=10_000_000 and Decimal(str(v))*100==(Decimal(str(v))*100).to_integral(),'unsupported_fractional_number')
        return int(v) if v.is_integer() else v
    if isinstance(v,str):need(v.isascii(),'unsupported_non_ascii_fixture')
    if type(v) is int:need(abs(v)<=2**53-1,'out_of_range_integer')
    return v
def canonical(v):return json.dumps(norm(v),ensure_ascii=False,allow_nan=False,sort_keys=True,separators=(',',':')).encode()
def signed(env,key,domain):
    need(isinstance(env,dict) and env.keys()=={'body','sig'},'unsigned_or_unrecognized_envelope')
    pk=load_pem_public_key(key);need(isinstance(pk,Ed25519PublicKey),'wrong_public_key_type')
    try:pk.verify(base64.b64decode(env['sig'],validate=True),domain.encode()+b'\x00'+canonical(env['body']))
    except InvalidSignature:raise Unknown('signature_not_verified')
    return env['body']
def check(db,policy,key,p,ms,rs):
    body=signed(policy,key,'pool-enrollment/1');need(body.get('issuer')=='isolated-paper-v1','unsupported_enrollment_issuer')
    identities=[tuple(row) for row in db.execute('SELECT enrollment_hash,signer_hash FROM cap_identity LIMIT 2')]
    need(identities==[(sha(canonical(policy)),sha(key))],'wrong_owner_instance_enrollment')
    wanted=[x for x in body['pools'] if x['pool_id']==p['pool_id']]
    need(len(wanted)==1,'pool_not_uniquely_enrolled');pool=wanted[0]
    ks=('owner_id','account_id','pool_id','epoch','day','currency')
    need(all(pool[k]==p[k] for k in (*ks,'cap_minor')) and p['budget_key']=='opt-in-paper-v1:'+sha(canonical([pool[k] for k in ks])),'owner_budget_key_or_policy_mismatch')
    grants={}
    for env in body['children']:
        if env['body']['pool_id']!=p['pool_id']:continue
        g=signed(env,key,'child-delegation/1');m=g['mandate_id']
        need(m not in grants and m in ms and all(g[k]==p[k] for k in ks if k!='pool_id') and all(g[k]==v for k,v in ms[m].items()),'child_mandate_not_bound')
        grants[m]=g
    need(grants.keys()==ms.keys(),'enrolled_members_not_complete')
    for k,r in rs.items():
        g=grants[r['mandate_id']]
        a=signed(obj(r['signed_request']),g['public_key'].encode(),'paper-request/1')
        need(all(a[n]==g[n] for n in ('caller_id','mandate_id','owner_id','account_id','epoch','day','currency')) and a['symbol']==pool['symbol'] and
             a['side']=='buy' and a['order_type']=='limit' and a['original_id']==k and type(a['quantity']) is type(a['price_minor']) is int and
             a['quantity']==r['quantity'] and a['price_minor']==r['price_minor'] and 0<a['quantity']*a['price_minor']<=1_000_000_000 and
             sha(canonical(a))==r['request_hash'] and r['order_id']=='paper:'+k,'signed_intent_not_bound')
        o={'market':'US','session':'regular','currency':p['currency'],'symbol':a['symbol'],'side':a['side'],'orderType':'limit',
           'quantity':r['quantity'],'limitPrice':r['price_minor']/100,'limitPriceMinor':r['price_minor']}
        need(canonical(obj(r['order_json']))==canonical(o) and sha(canonical({'order':o,'intentHash':r['request_hash']}))==r['order_hash'],'signed_material_not_bound_to_native_order')
    return sha(canonical(policy))
