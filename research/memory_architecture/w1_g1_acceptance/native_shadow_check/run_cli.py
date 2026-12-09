"""Execute only local shadow-reader CLI. No source DB writes, network, issuer, grant or real order calls."""
from pathlib import Path
import hashlib,json,os,shutil,sqlite3,subprocess,sys,tempfile
D=Path(__file__).resolve().parent;ROOT=D.parents[3];SRC=D.parent/'independent_native_run1';ENTRY=ROOT/'receiver/bridge/paper-v2-shadow.mjs';CORE=ROOT/'receiver/core/paper-v2-shadow.ts'
h=lambda b:hashlib.sha256(b).hexdigest()
canon=lambda x:json.dumps(x,sort_keys=True,separators=(',',':')).encode()
def frozen():
 f=D/'frozen';man=(f/'manifest.json').read_bytes();assert h(man)=='d9ec5331e44fc9e7253ee0e653622bba9f140b932ede8abacd7c0d04545f7ef0'
 m=json.loads(man);assert h((f/'checks.json').read_bytes())==m['checks_sha256'];assert h((f/'read_scope_addendum.json').read_bytes())=='8f698426c38170f302fd4d95db2f9e9ef13a07e8e1e1467b763ac6eb1dad1d24'
 for n,pin in m['native_closed_source'].items():assert h((SRC/n).read_bytes())==pin
 return json.loads((f/'checks.json').read_text())['cases']
def snapshot(p):
 for s in ('-wal','-journal'):assert not Path(str(p)+s).exists() or Path(str(p)+s).stat().st_size==0,'source unclosed'
 c=sqlite3.connect(p.resolve().as_uri()+'?mode=ro&immutable=1',uri=True);s={}
 for t in ('orders','events','meta'):
  rows=c.execute('SELECT * FROM '+t+' ORDER BY '+('seq' if t!='meta' else 'k')).fetchall();s[t]={'rows':len(rows),'content_sha256':h(canon(rows))}
 assert c.execute('PRAGMA integrity_check').fetchone()[0]=='ok';c.close()
 return {'source_file_sha256':h(p.read_bytes()),'tables':s}
def run_one(name,req,source,outscope,read_conf,bad_pin=False):
 p=SRC/('paper.sqlite' if source=='A' else 'paper-b.sqlite');pre=snapshot(p)
 with tempfile.TemporaryDirectory() as td:
  td=Path(td).resolve();root=td/'read_only_evidence';root.mkdir();scratch=td/'only_temp';scratch.mkdir();f=root/'copy.sqlite';shutil.copyfile(p,f)
  scope=dict(v='og-shadow-read-scope/1',tenant='T0',book=source,mandate_id='g1a-synthetic-'+source,snapshot_sha256=pre['source_file_sha256']);scope.update(outscope or {})
  cfg=root/'read_scope.json';cfg.write_bytes(canon(scope))
  cmd=['/opt/homebrew/bin/node','--no-warnings',str(ENTRY),'--snapshot',str(f),'--sha256',('f'*64 if bad_pin else pre['source_file_sha256'])]
  if read_conf:cmd+=['--read-scope',str(cfg)]
  profile=f'(version 1) (allow default) (deny network*) (deny file-write*) (allow file-write* (subpath "{scratch}"))'
  req=dict(v='og-paper-shadow/1',**req)
  before={x.name:h(x.read_bytes()) for x in root.iterdir()}
  cp=subprocess.run(['/usr/bin/sandbox-exec','-p',profile,*cmd],env={'PATH':'/opt/homebrew/bin:/usr/bin:/bin','HOME':str(scratch),'TMPDIR':str(scratch),'TZ':'UTC','NODE_PATH':str(ROOT.parent/'orderguard/node_modules'),'TSX_DISABLE_CACHE':'1'},input=canon(req)+b'\n',capture_output=True,cwd=ROOT,timeout=10)
  after={x.name:h(x.read_bytes()) for x in root.iterdir()}
  assert before==after and snapshot(f)==pre and snapshot(p)==pre
  try:answer=json.loads(cp.stdout)
  except (ValueError,UnicodeDecodeError):answer=None
  return dict(name=name,returncode=cp.returncode,response=answer,stdout_sha256=h(cp.stdout),stderr=cp.stderr.decode(errors='replace')[:500],state_unchanged=True,direct_snapshot=pre,source_files_unchanged=True,network='denied',temp_files_after=sum(x.is_file() for x in scratch.rglob('*')))
def run():
 cases={c['id']:c for c in frozen()};a=cases['A_MATCH']['input'];b=cases['B_MATCH']['input'];vs=[
  ('A_MATCH',a,'A',None,True,False),('B_MATCH',b,'B',None,True,False),('NO_PRIOR',dict(a,client_order_id='unknown-never-existed'),'A',None,True,False),
  ('MISMATCH_ACTION',dict(a,action=dict(a['action'],quantity=5)),'A',None,True,False),
  ('WRONG_MANDATE',dict(a,mandate_id=b['mandate_id']),'A',None,True,False),
  ('ARBITRARY_ROUTE_LABELS',dict(a,tenant='other-tenant',book='other-book'),'A',None,True,False),
  ('WRONG_EXPECTED_FILE_DIGEST',a,'A',None,True,True),
  ('NO_READ_SCOPE',a,'A',None,False,False),
  ('CONFIG_SCOPE_MISMATCH',a,'A',dict(book='B'),True,False),('CONFIG_DIGEST_MISMATCH',a,'A',dict(snapshot_sha256='0'*64),True,False)]
 before={x.name:h(x.read_bytes()) for x in (ENTRY,CORE)};rows=[run_one(*v) for v in vs];assert before=={x.name:h(x.read_bytes()) for x in (ENTRY,CORE)}
 return dict(entrypoint=str(ENTRY.relative_to(ROOT)),artifacts=before,gate='PREVIEW ONLY; negative answer must not disclose stored row under wrong scope',cases=rows)
if __name__=='__main__':print(json.dumps(run(),indent=2))
