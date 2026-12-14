import tempfile,os,asyncio,sys,json,hashlib
from pathlib import Path
from mcp import ClientSession,StdioServerParameters
from mcp.client.stdio import stdio_client
from orderguard_memory import Memory
D=lambda b:hashlib.sha256(b).hexdigest()
async def main():
 with tempfile.TemporaryDirectory() as dd:
  p=Path(dd)/'closed.sqlite'; m=Memory(p)
  scope='made-up/snow'; cat='index'; stamp='2020-01-01T00:00:00Z'; vs=[]; originals={}
  for k,rev,prev,t,quote,deps,missing in [('quantity','v1',None,1,'🧪 72',[],False),('quantity','v2','v1',3,'🧪 71',[],False),('control','c1',None,1,'no change',[],False),('same','s1',None,1,'twenty',[],False),('same','s2','s1',3,'twenty',[],False),('gap','g1',None,1,'absent',[],True),('dependency','d1',None,1,'has dependency',[{'key':'gap','revision':'g1'}],False)]:
   sid='stamp/'+rev; q=quote.encode(); raw=('開始 '+quote+'  Dupe '+quote+' '+rev).encode(); off=raw.rindex(q); originals[sid]=raw
   if not missing:m.add(sid,stamp,'memory-evidence-source-v1',scope,k,raw.decode())
   vs.append(dict(key=k,revision=rev,previous=prev,known_from=t,valid_from=2,valid_until=8,deps=deps,pointer=dict(source_id=sid,source_sha256=D(raw),start=off,end=off+len(q),span_sha256=D(q))))
  b=json.dumps(dict(schema='orderguard.memory.pinned-catalog/v1',scope=scope,through_cut=5,revisions=vs));m.add(cat,stamp,'memory-evidence-catalog-v1',scope,cat,b);m.db.close()
  digest=D(p.read_bytes()); before=set(Path(dd).iterdir()); ev=dict(EXPORT=str(p),SCOPE=scope,EXPORT_SHA256=digest,CATALOG_ID=cat,CATALOG_SHA256=D(b.encode()))
  for mode in [False,True]:
   env=dict(PYTHONPATH=os.environ['PYTHONPATH'],ORDERGUARD_HOME=dd,OG_LLM='replay')
   if mode:env.update({'ORDERGUARD_MEMORY_EVIDENCE_'+k:v for k,v in ev.items()})
   async with stdio_client(StdioServerParameters(command=sys.executable,args=['-B','-m','orderguard_mcp'],env=env)) as (r,w):
    async with ClientSession(r,w) as s:
     await s.initialize(); tools=(await s.list_tools()).tools; name='compare_memory_evidence'
     assert (name in [t.name for t in tools])==mode
     async def call(key='quantity',**extra):
      a=dict(claim_key=key,valid_at=4,earlier_known_cut=2,later_known_cut=4);a.update(extra);result=await s.call_tool(name,a)
      return result.isError,result.structuredContent or result.content[0].text
     if not mode:assert (await call())[0];continue
     for key,status in [('quantity','CHANGED'),('control','UNCHANGED'),('same','CHANGED'),('dependency','COMPARISON_UNAVAILABLE'),('/synthetic/not-an-enrolled-object','COMPARISON_UNAVAILABLE')]:
      err,o=await call(key); assert not err and o['status']==status and o['authorizes_action'] is False, (key,err,o)
      for cut in ('earlier','later'):
       for proof in o[cut]['proofs']:
        raw=originals[proof['source_id']]; sb=raw[proof['start']:proof['end']]
        assert proof['quote']==sb.decode() and proof['start']==raw.rindex(sb) and proof['span_sha256']==D(sb) and proof['source_sha256']==D(raw)
      if key in ('dependency','/synthetic/not-an-enrolled-object'):assert not any(o[c]['proofs'] for c in ('earlier','later'))
      if key=='same':assert o['earlier']['proofs'][0]['quote']==o['later']['proofs'][0]['quote']
      print(key,o['status'],flush=True)
     assert (await call(path="/synthetic/not-an-enrolled-object",scope="foreign"))[0] and (await call(valid_at=4.5))[0]
     print('extra trusted-root args', (await call(path='/synthetic/not-an-enrolled-object',scope='foreign'))[0], 'float', (await call(valid_at=4.5))[0],flush=True)
  print('fixture hash intact', D(p.read_bytes())==digest, 'new files:', set(Path(dd).iterdir())-before,flush=True)
  assert D(p.read_bytes())==digest and set(Path(dd).iterdir())==before
asyncio.run(main())
