from pathlib import Path
import hashlib,json,sqlite3,sys,subprocess
D=Path(__file__).resolve().parent;ROOT=D.parents[3];G=D/'generated';B=ROOT/'research/memory_architecture/w1_memory_evidence_bundle/observed';L=D.parent/'independent_native_run1/memory.sqlite';API=ROOT/'python/orderguard_memory/evidence_bundle.py'
h=lambda x:hashlib.sha256(x).hexdigest()
def snapshot(f):
 for suff in ('-wal','-journal'):assert not Path(str(f)+suff).exists() or Path(str(f)+suff).stat().st_size==0
 c=sqlite3.connect(f.resolve().as_uri()+'?mode=ro&immutable=1',uri=True);tables={}
 for t, in c.execute("SELECT name from sqlite_master where type='table' and name NOT LIKE 'sqlite_%' ORDER BY name"):
  ident='"'+t.replace('"','""')+'"';rows=c.execute('select * from '+ident).fetchall()
  def cell(v):return [type(v).__name__,('bytes:'+v.hex()) if isinstance(v,bytes) else v]
  enc=sorted(json.dumps([cell(v) for v in r],sort_keys=True,ensure_ascii=False,separators=(',',':')) for r in rows);tables[t]=(len(enc),h(('\n'.join(enc)).encode()))
 assert c.execute('pragma integrity_check').fetchone()==('ok',);c.close()
 return {'file_sha256':h(f.read_bytes()),'logical_tables':tables}
def sources(f):
 c=sqlite3.connect(f.resolve().as_uri()+'?mode=ro&immutable=1',uri=True)
 src={id:b.encode('utf-8') for id,b in c.execute('select id,body from log')};c.close();return src
def main():
 before=h(API.read_bytes());assert before=='56fcdce7c72836de75eb74277f7a29b972a697538a3dd9317fd085da822b1d0c'
 assert h((D/'frozen/independent.json').read_bytes())=='2e4a82bd3967d9dd4fa8eb0d9dfded9151c207ec39554df313335b51bc784bb9'
 pins=json.loads((G/'pins.json').read_text());dbs={k:G/(k+'.sqlite') for k in pins};pins['nominated']=json.loads((B/'fixture-pins.json').read_text());dbs['nominated']=B/'native-memory.sqlite'
 assert pins['nominated']['snapshot_sha256']=='3e8ff4685185d0877fa07789092a7f54de811ec46b990735017e31d67b9297a9'
 dbs['original_legacy']=L;pins['original_legacy']=dict(scope='T0/A',catalog_id=None,catalog_sha256=None,snapshot_sha256=h(L.read_bytes()))
 obs=[];sem=json.loads((D/'frozen/independent.json').read_text())['semantic_test_design']
 old=sem['source_old']['bytes_utf8'];late=sem['source_late']['bytes_utf8']
 def case(id,db,req,valid,known,status,quotes=[],change={},unrepr=False):
  f=dbs[db];pre=snapshot(f);src=sources(f);pin=dict(pins[db],**change)
  q=dict(db=str(f),pin=pin,requests=req,valid=valid,known=known)
  c=subprocess.run(['/usr/bin/sandbox-exec','-p','(version 1) (allow default) (deny network*) (deny file-write*)',sys.executable,'-B',str(D/'read_once.py')],input=json.dumps(q),text=True,capture_output=True,timeout=5,
    cwd=D,env={'PATH':'/usr/bin:/bin','PYTHONDONTWRITEBYTECODE':'1','TZ':'UTC'})
  if c.returncode:raise RuntimeError(c.stderr[:600])
  out=json.loads(c.stdout);post=snapshot(f);assert pre==post
  assert out['authorizes_action'] is False
  assert out['status']==status,(id,out['status'],status)
  if status=='EVIDENCE_RESOLVED':
   assert out['preview_evidence_ready'] is True and out['catalog_authenticity']=='trusted_caller_pin_not_signature_verification'
   pp=out['proofs'];assert [p['quote'] for p in pp]==quotes
   for p in pp:
    raw=src[p['source_id']];qbytes=p['quote'].encode('utf-8');start,end=p['start'],p['end']
    assert raw[start:end]==qbytes and h(raw)==p['source_sha256'] and h(qbytes)==p['span_sha256']
    if db=='equal_interval':
     assert start==raw.rfind(qbytes)!=raw.find(qbytes),'did not resolve specifically second repeated occurrence'
    assert p['known_from']<=known and p['valid_from']<=valid and (p['valid_until'] is None or valid<p['valid_until'])
  else:assert out['proofs']==[] and out['preview_evidence_ready'] is False
  obs.append(dict(id=id,source=db,requested=dict(claims=req,valid=valid,known=known),status=out['status'],
    grading='UNREPRESENTABLE_REQUIRED_CASE' if unrepr else 'PASS_SUPPORTED_ASSERTION',source_unchanged=True,source_file_sha256=pre['file_sha256'],logical_tables_checked=len(pre['logical_tables']),reported=out))
 eq='equal_interval';limit=[['limit',None]]
 case('independent-before-correction',eq,limit,25,1,'EVIDENCE_RESOLVED',[old])
 case('independent-after-correction',eq,limit,25,3,'EVIDENCE_RESOLVED',[late])
 case('not-yet-known-revision',eq,[['limit','v2']],25,1,'NOT_YET_KNOWN')
 case('before-valid-start',eq,limit,9,3,'OUTSIDE_VALIDITY')
 case('exclusive-valid-end',eq,limit,90,3,'OUTSIDE_VALIDITY')
 case('wrong-scope',eq,limit,25,3,'SOURCE_BINDING_MISMATCH',change={'scope':'T1/B'})
 case('wrong-source-origin','bad_origin',limit,25,3,'SOURCE_BINDING_MISMATCH')
 case('bad-pinned-db',eq,limit,25,3,'SNAPSHOT_DIGEST_MISMATCH',change={'snapshot_sha256':'e'*64})
 case('bad-pinned-catalog',eq,limit,25,3,'CATALOG_DIGEST_MISMATCH',change={'catalog_sha256':'e'*64})
 case('bad-span','bad_span',limit,25,3,'PROOF_MISMATCH')
 case('missing-source','missing',limit,25,3,'MISSING_EVIDENCE')
 case('no-partial-when-one-claim-missing',eq,[['limit',None],['missing',None]],25,3,'MISSING_EVIDENCE')
 case('outside-coverage',eq,limit,25,5,'COVERAGE_GAP')
 case('fresh-noncatalogued-source','legacy',limit,25,3,'NATIVE_BITEMPORAL_CATALOG_NOT_REPRESENTED')
 case('genuine-older-native-no-catalog','original_legacy',limit,25,3,'NATIVE_BITEMPORAL_CATALOG_NOT_REPRESENTED')
 # Exact originally frozen shifted-effective-window corpus, not relabeled a positive.
 for lab,v,k in [('before_correction_known',25,1),('after_correction_known',25,3),('earlier_valid_after_both_known',15,3)]:
  case('frozen-moving-boundary-'+lab,'moving_boundary',limit,v,k,'INVALID_CORRECTION_LINK',unrepr=True)
 case('nominated-before-correction','nominated',[['brief',None]],50,14,'EVIDENCE_RESOLVED',['900','用核定读数'])
 case('nominated-after-correction','nominated',[['brief',None]],50,20,'EVIDENCE_RESOLVED',['450','用更正读数'])
 case('nominated-stale-dependency','nominated',[['brief',None]],50,15,'SUPERSEDED')
 case('nominated-future-effective','nominated',[['future',None]],50,20,'OUTSIDE_VALIDITY')
 assert h(API.read_bytes())==before
 report=dict(api='orderguard_memory.evidence_bundle.read_evidence_bundle',api_sha256=before,nominated_manifest=str((B/'fixture-pins.json').relative_to(ROOT)),frozen_oracle_sha256=h((D/'frozen/independent.json').read_bytes()),
     conditions='Each call in fresh OS process with all network AND filesystem writes denied; direct on-disk immutable SQL logical tables and full-file digest checked before/after every invocation.',
     fresh_processes=len(obs),supported_assertions=sum(x['grading'].startswith('PASS') for x in obs),required_but_unrepresentable=sum(x['grading'].startswith('UNREPRESENTABLE') for x in obs),
     limitations='Temporal catalog externally constructed/pinned, not proof of issuer authority, completeness or delivery. Linked corrected revisions must retain equal valid windows. No admission, live integration, large-corpus or service-level verdict.',
     observations=obs)
 print(json.dumps(report,ensure_ascii=False,sort_keys=True,indent=2))
if __name__=='__main__':main()
