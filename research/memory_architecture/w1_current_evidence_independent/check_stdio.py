import sys, os, subprocess, sqlite3, json, hashlib, tempfile
from pathlib import Path
from contextlib import closing
root=Path(sys.argv[1]).resolve()
sys.path[:0]=[str(root/'python'),str(root/'research/memory_architecture/w1_mcp_received_manifest')]
from orderguard_memory.store import Memory
from observe_mcp import Wire
digest=lambda x:hashlib.sha256(x.encode() if isinstance(x,str) else x).hexdigest()
scope='synthetic/replay/orbit'; stream='stream/orbit'; when='2026-11-02T00:00:00Z'
key='carton_count'; old='Prior count: 22 Ω cartons'; new='Corrected count: 19 Ω cartons'
tool='read_current_memory_evidence'
with tempfile.TemporaryDirectory(prefix='og-independent-') as tmp:
 d=Path(tmp)
 writer=d/'writer.sqlite'; ptr=d/'published.json'
 w=Memory(writer); w.db.execute('PRAGMA journal_mode=WAL'); w.db.execute('PRAGMA wal_autocheckpoint=0')
 w.add('orderguard/writer-enrollment/v1',when,'memory-writer-enrollment-v1',scope,'entry',json.dumps(dict(scope=scope,stream=stream)))
 w.add('v1',when,'counter-source',scope,key,old)
 def sample():
  with closing(sqlite3.connect(writer.as_uri()+'?mode=ro',uri=True)) as ro:
   return ro.execute('SELECT n,hash FROM log ORDER BY n DESC LIMIT 1').fetchone()
 def write(p):
  a=ptr.with_suffix('.next'); a.write_text(json.dumps(p)); a.replace(ptr)
 def gen(name):
  seq,head=sample(); rev=[]
  dest=d/(name+'.sqlite')
  with closing(Memory(dest).db) as c:
   m=Memory(db=c)
   for n,s,t in w.db.execute("SELECT n,id,body FROM log WHERE kind='counter-source' ORDER BY n"):
    m.add(s,when,'memory-evidence-source-v1',scope,key,t)
    rev.append(dict(key=key,revision=s,previous='v1' if s=='v2' else None,known_from=n,valid_from=5,valid_until=23,deps=[],pointer=dict(source_id=s,source_sha256=digest(t),start=0,end=len(t.encode()),span_sha256=digest(t))))
   body=json.dumps(dict(schema='orderguard.memory.pinned-catalog/v1',scope=scope,through_cut=seq,revisions=rev))
   m.add('catalog',when,'memory-evidence-catalog-v1',scope,'manifest',body)
  p=dict(schema='orderguard.memory.publication/v1',scope=scope,stream=stream,through=seq,source_head=head,export=dest.name,export_sha256=digest(dest.read_bytes()),catalog_id='catalog',catalog_sha256=digest(body))
  write(p);return p
 g1=gen('initial')
 prefix='ORDERGUARD_MEMORY_EVIDENCE_'
 env=dict(PATH=os.getenv('PATH',''),PYTHONPATH=str(root/'python'),HOME=tmp,ORDERGUARD_HOME=tmp,OG_LLM='replay',ORDERGUARD_RECEIVER_URL='')
 env.update({prefix+k:str(v) for k,v in dict(WRITER_DB=writer,WRITER_STREAM=stream,SCOPE=scope,PUBLICATION=ptr).items()})
 with subprocess.Popen([sys.executable,'-B','-m','orderguard_mcp'],cwd=tmp,env=env,stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.DEVNULL) as p:
  c=Wire(p); c.send('initialize',dict(protocolVersion='2025-03-26',capabilities={},clientInfo=dict(name='independent',version='1')),1);c.result(1)
  c.send('notifications/initialized',{});c.send('tools/list',{},2)
  _,r=c.result(2); t=next(x for x in r['tools'] if x['name']==tool)
  assert t['annotations']['readOnlyHint'] and set(t['inputSchema']['properties'])=={'claim_key','valid_at'}
  i=2
  def call(label,status,quote=None):
   global i
   i+=1; before=sample(); ptr_before=ptr.read_bytes() if ptr.exists() else None
   c.send('tools/call',dict(name=tool,arguments=dict(claim_key=key,valid_at=12)),i); line,r=c.result(i)
   assert not r.get('isError'),r
   z=r['structuredContent'];assert z==json.loads(r['content'][0]['text']) and z['authorizes_action'] is False
   assert z['status']==status,(label,z)
   assert tmp.encode() not in line and b'PRIVATE_MARKER' not in line and b'Traceback' not in line
   assert sample()==before and (ptr.read_bytes() if ptr.exists() else None)==ptr_before
   if quote:
    q,=z['evidence']['proofs'];assert (q['quote'],q['span_sha256'],q['start'],q['end'])==(quote,digest(quote),0,len(quote.encode()))
    assert (z['sampled_writer_frontier']['sequence'], z['sampled_writer_frontier']['head_sha256'])==before
   else: assert z['evidence'] is None and old.encode() not in line and new.encode() not in line
   print(label,status)
  try:
   call('initial','EVIDENCE_RESOLVED',old)
   w.db.execute('BEGIN IMMEDIATE'); w.add('v2',when,'counter-source',scope,key,new); assert w.db.execute('SELECT max(n) FROM log').fetchone()==(3,) and sample()[0]==2;call('open uncommitted transaction','EVIDENCE_RESOLVED',old);w.db.rollback()
   call('after rollback','EVIDENCE_RESOLVED',old)
   (d/'receipt.json').write_text(json.dumps(g1))
   w.add('v2',when,'counter-source',scope,key,new)
   assert sample()[0]==3 and writer.with_suffix('.sqlite-wal').exists()
   call('durable correction, publication+receipt stale','PUBLICATION_LAG')
   g2=gen('replayed')
   call('coherent publication','EVIDENCE_RESOLVED',new)
   write(dict(g2,source_head='a'*64));call('equal sequence, wrong hash','FRONTIER_HASH_MISMATCH')
   write(dict(g2,stream='stream/sibling'));call('same scope, wrong stream','PUBLICATION_BINDING_MISMATCH')
   write(dict(g2,scope='synthetic/other'));call('wrong scope','PUBLICATION_BINDING_MISMATCH')
   write(g1);call('publication rollback','PUBLICATION_LAG')
   ptr.write_bytes(b'PRIVATE_MARKER'+b'x'*8192);call('oversized regular file','PUBLICATION_INVALID')
   ptr.write_bytes(b'{"PRIVATE_MARKER":');call('incomplete regular file','PUBLICATION_INVALID')
   ptr.unlink();call('absent publication','PUBLICATION_UNAVAILABLE')
   write(g2);call('valid control after negatives','EVIDENCE_RESOLVED',new)
  finally: p.stdin.close();p.wait(timeout=5)
 w.db.close()
