import asyncio, base64, hashlib, json, os, sqlite3, sys, tempfile
from contextlib import closing
from pathlib import Path
from cryptography.hazmat.primitives.asymmetric.ed25519 import Ed25519PublicKey
from cryptography.hazmat.primitives.serialization import load_pem_public_key, Encoding, PublicFormat
from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

R=Path(sys.argv[1]).resolve()
import projection as candidate
T=R/'research/order_engine/paper_corrective_lifecycle_v1/original-v1'
H=lambda x: hashlib.sha256(x).hexdigest()
canon=lambda d: json.dumps(d,sort_keys=True,separators=(',',':'),ensure_ascii=False,allow_nan=False).encode()
before={f.name:H(f.read_bytes()) for f in T.iterdir() if f.is_file()}
assert before['pins.json']=='e8f73de7fcec8c0bbde9464c5201b29d6ffd3785d2b8db1f84470c8438b9ad96'
manifest=json.loads((T/'pins.json').read_bytes())
keys={k:json.loads((T/f'read-{k}.json').read_bytes()) for k in ('held','approved','original')}
assert all(before[f]==manifest[f] for f in ('read-held.json','read-approved.json','read-original.json','held-cut.sqlite','paper.sqlite','source-public.pem'))
key=load_pem_public_key((T/'source-public.pem').read_bytes()); assert isinstance(key,Ed25519PublicKey)
assert H(key.public_bytes(Encoding.DER,PublicFormat.SubjectPublicKeyInfo))==keys['original']['scope']['sourceKeySha256']
assert keys['original']['scope']==keys['approved']['scope']==keys['held']['scope']
assert keys['held']['orderId']==keys['approved']['orderId']!=keys['original']['orderId']
raw_receipts={}; observations={}
for name, case in keys.items():
    db=T/('held-cut.sqlite' if name=='held' else 'paper.sqlite')
    with closing(sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1',uri=True)) as conn:
        conn.execute('PRAGMA query_only=ON'); conn.execute('PRAGMA trusted_schema=OFF')
        h='0'*64; n=0; creation=None; execution=None
        for seq,typ,oid,payload,previous,event_hash in conn.execute('SELECT seq,type,order_id,payload,prev_hash,hash FROM events ORDER BY seq'):
            n+=1; assert seq==n and previous==h and H('|'.join((h,str(seq),typ,oid or '',payload)).encode())==event_hash
            h=event_hash
            if oid==case['orderId'] and typ in ('held','filled'):
                assert creation is None; creation=(seq,h)
            if oid==case['orderId'] and typ in ('approved','filled'):
                assert execution is None; execution=(seq,typ,h,previous,json.loads(payload)['paperExecutionOriginalV1'])
        assert {'seq':n,'hash':h}==case['exactHead'] and creation
        q,status,price,order_action,id_by_client=conn.execute('SELECT quantity,status,fill_price,action_hash,client_order_id FROM orders WHERE order_id=?',(case['orderId'],)).fetchone()
        assert (order_action,id_by_client)==(case['actionHash'],case['clientOrderId'])
        observations[name]=(creation,execution)
        if name=='held':
            assert (q,status,price,execution)==(60,'held',None,None); continue
        assert (q,status,price)==((60 if name=='approved' else 40),'filled',10.0)
        seq,typ,event_hash,previous,env=execution; body=env['body']; raw=canon(body)
        signature=base64.urlsafe_b64decode(env['signature']+'=='); key.verify(signature,raw)
        assert body['scope']==case['scope'] and body['order']['id']==case['orderId'] and body['order']['actionHash']==case['actionHash']
        assert body['knownBy']=={'eventType':typ,'seq':seq,'previousHash':previous}
        assert body['executed']=={'units':q,'unit':'instrument_units','priceUsdPerUnit':'10','notionalUsdCents':q*1000}
        raw_receipts[name]=raw

async def main():
    with tempfile.TemporaryDirectory(prefix='independent-projection-') as p:
        p=Path(p); roots={name:candidate.enrollment(R,name) for name in keys}
        records={name:candidate.read_source(R,p,roots[name]) for name in roots}
        assert records['held'][1:]==(None,None)
        for name,raw in raw_receipts.items():
            assert records[name][2]==raw, 'native SDK canonical body not identical'
        export=p/'projected.sqlite'
        config=candidate.build_export(export,roots['original'].memory_scope,
            [records[n][1] for n in ('approved','original')],
            {records[n][1]['native_occurrence']['id']:records[n][2] for n in ('approved','original')},107)
        pin=H(export.read_bytes())
        init=StdioServerParameters(command=sys.executable,args=['-B','-m','orderguard_mcp'],cwd=p,
            env=dict(config,PYTHONPATH=str(R/'python'),HOME=str(p),ORDERGUARD_HOME=str(p),OG_LLM='replay',ORDERGUARD_RECEIVER_URL=''))
        specs=[('approved',101,102,None,None),('approved',101,103,None,'approved'),('original',103,107,None,'original'),
               ('approved',103,107,'approved','approved'),('correction',103,107,None,None)]
        async with stdio_client(init) as (r,w), ClientSession(r,w) as c:
            await c.initialize()
            for which,a,b,previous,later in specs:
                k='l8-correction/'+keys['original']['orderId'] if which=='correction' else roots[which].claim_key
                res=await c.call_tool('compare_memory_evidence',{'claim_key':k,'valid_at':1,'earlier_known_cut':a,'later_known_cut':b})
                assert not res.isError and len(res.content)==1 and res.content[0].type=='text'
                d=json.loads(res.content[0].text); assert d==res.structuredContent
                assert d['authorizes_action'] is False
                if previous==later=='approved': assert d['status']=='UNCHANGED' and d['delta']==[]
                for label,when,expected in (('earlier',a,previous),('later',b,later)):
                    cut=d[label]; assert cut['known_cut']==when and cut['scope']==roots['original'].memory_scope
                    if expected is None:
                        assert not cut['proofs'] and cut['status']==('MISSING_EVIDENCE' if which=='correction' else 'NOT_YET_KNOWN'); continue
                    assert cut['status']=='EVIDENCE_RESOLVED' and len(cut['proofs'])==2
                    signed,projected=cut['proofs']; want=raw_receipts[expected]
                    assert signed['quote'].encode()==want and (signed['start'],signed['end'])==(0,len(want))
                    assert signed['source_sha256']==signed['span_sha256']==H(want)
                    j=json.loads(projected['quote']); creation,ex=observations[expected]; seq,typ,exhash,_,_=ex
                    assert j['native_source_cut']['native_head']==keys[expected]['exactHead']
                    assert (j['native_source_cut']['order_creation_seq'],j['native_source_cut']['order_creation_hash'])==creation
                    assert (j['native_occurrence']['source_event_seq'],j['native_occurrence']['source_event_type'],j['native_occurrence']['source_event_hash'])==(seq,typ,exhash)
                    assert j['native_occurrence']['signed_body_sha256']==H(want)
                    assert j['memory_arrival_seq']=={'approved':103,'original':107}[expected]
                    assert not j['authorizes_action'] and 'execution_correction' in j['unsupported']
        assert H(export.read_bytes())==pin and not any(Path(str(export)+s).exists() for s in ('-journal','-wal','-shm'))
asyncio.run(main())
assert before=={f.name:H(f.read_bytes()) for f in T.iterdir() if f.is_file()}
print('PASS: independent native chain/order/Ed25519 + direct stdio wire comparisons: 5 cases, 10 cuts; unchanged projection and native artifact hashes')
for name,body in raw_receipts.items(): print(name,len(body),H(body))
