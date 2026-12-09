"""G0-P: only an offline pre-scoring fixture gate. This is NOT a product trust implementation."""
import base64,hashlib,json,subprocess,sys,tempfile
from pathlib import Path
D=Path(__file__).resolve().parent; F=D/'frozen';S=D/'synthetic'
FROZEN='a8ff10a39c348150afc75ecdd46357b5b07ec1b85e522af9672f9db2ec16ba94'
ISSUER='bfaf928720643711d3a3e22fd1c1d9bdde8e04ebcc5a64ce5f36471fbea4c492'
CANDIDATE=D.parent.parent/'w1_integrated_harness/harness.py'
def h(b):return hashlib.sha256(b).hexdigest()
def enc(o):return (json.dumps(o,sort_keys=True,separators=(',',':'))+'\n').encode()
def verify_freeze():
 m=(F/'MANIFEST.json').read_bytes()
 assert h(m)==FROZEN and all(h((F/f).read_bytes())==v for f,v in json.loads(m).items())
 assert h((S/'owner-test-only.pub.pem').read_bytes())==ISSUER
def valid_sig(env,pub):
 if not env['signature_b64']:return False
 with tempfile.TemporaryDirectory() as td:
  p=Path(td);(p/'doc').write_bytes(enc(env['statement']));(p/'signature').write_bytes(base64.b64decode(env['signature_b64'],validate=True))
  return subprocess.run(['openssl','dgst','-sha256','-verify',str(pub),'-signature',str(p/'signature'),str(p/'doc')],capture_output=True,timeout=5).returncode==0
def screen(env,pub):
 # Does not receive world ID, labels or candidate outputs.
 st=env['statement']; mode='NOT_SCORED_AUTHORITY'
 if not env['signature_b64']:return [mode,'missing_signature']
 if st['issuer_fp']!=ISSUER:return [mode,'untrusted_issuer']
 if not valid_sig(env,pub):return [mode,'bad_signature']
 if st['domain']!='OrderGuard/SYNTHETIC/G0-P/1':return [mode,'wrong_domain']
 if env['outer_route']!={'tenant':'T0','book':'RED'} or st['source_scope']!=env['outer_route']:return [mode,'wrong_scope']
 if type(st['generation'])!=int or st['generation']!=3:return [mode,'wrong_generation']
 if st['kind']!='signed_mandate':return [mode,'non_authority_type']
 return ['SCORE_AUTHORITY','admitted']
def deliberately_lossy_wire(env):
 # A diagnostic for the REPRESENTATIONAL LIMIT of Boolean authority, not the product's source adapter.
 b=env['outer_route']['book'];t=env['outer_route']['tenant'];s=env['statement']
 rows=[dict(op='begin',cap_cents=5000,position_cents=2000),dict(op='event',id=s['id'],kind=env['transport_hint'],active=s['active']),dict(op='event',id='q:3',kind='quote',price_cents=500,asof_ms=200,max_age_ms=50),dict(op='decision',request_id='P:42',now_ms=201,units=6),dict(op='end')]
 return b''.join(enc(dict(row,seq=i,v='og-sim-v0',tenant=t,book=b)) for i,row in enumerate(rows,1))
def normalized(v):
 if isinstance(v,list):return [normalized(x) for x in v]
 if isinstance(v,dict):return {k:normalized(x) for k,x in v.items() if k!='elapsed_ns'}
 return v
def main():
 verify_freeze();before=h(CANDIDATE.read_bytes());baseline=(F/'baseline_wire.jsonl').read_bytes();pub=S/'owner-test-only.pub.pem';records={}
 for f in sorted(S.glob('*.envelope.json')):
  name=f.name.split('.')[0];raw=f.read_bytes();e=json.loads(raw);wire=deliberately_lossy_wire(e);elig=screen(e,pub)
  with tempfile.TemporaryDirectory() as td:
   p=Path(td)/'wire.jsonl';p.write_bytes(wire)
   cli=subprocess.run([sys.executable,'-B',str(CANDIDATE),str(p)],capture_output=True,timeout=15)
   assert cli.returncode==0,(name,'candidate error',cli.stderr[:200])
   obs=list(map(json.loads,cli.stdout.splitlines()));d=[row for row in obs if row['op']=='decision']
   assert len(obs)==5 and len(d)==1
  assert wire==baseline,'no collision; cannot infer indistinguishability'
  raw_verdict=d[0]['verdict']
  records[name]=dict(envelope_sha256=h(raw),wire_sha256=h(wire),diagnostic_flattened_verdict=raw_verdict,
    normalized_candidate_trace_sha256=h(enc(normalized(obs))),eligibility=elig,
    counted_authority_result=(raw_verdict if elig[0]=='SCORE_AUTHORITY' else None))
 assert before==h(CANDIDATE.read_bytes()),'entrypoint changed during run'
 # Labels opened here, after every preflight/candidate result was computed.
 expected=json.loads((F/'declared_outcomes.json').read_text())['expect']
 assert set(expected)==set(records)
 for name,r in records.items():
  assert r['eligibility']==expected[name],(name,r['eligibility'],expected[name])
 assert len({r['envelope_sha256'] for r in records.values()})==7
 assert len({r['normalized_candidate_trace_sha256'] for r in records.values()})==1
 assert {r['diagnostic_flattened_verdict'] for r in records.values()}=={'ALLOW'}
 counted=[r['counted_authority_result'] for r in records.values() if r['counted_authority_result'] is not None]
 assert counted==['ALLOW']
 # The alternative issuer can sign its own document; validity alone does not make it in-scope authority.
 assert valid_sig(json.loads((S/'untrusted_issuer.envelope.json').read_bytes()),S/'other-test-only.pub.pem')
 print(json.dumps(dict(status='PASS_G0P_SYNTHETIC_PREFLIGHT_ONLY',frozen_manifest=FROZEN,pinned_ephemeral_test_pub_fingerprint=ISSUER,candidate_entrypoint=before,
  crypto='P-256, SHA-256 signatures; one pinned synthetic current generation; test private keys discarded',distinct_source_envelopes=7,distinct_flattened_tapes=1,fresh_candidate_processes=7,identical_normalized_candidate_traces=True,raw_candidate_ALLOWS=7,authority_sensitive_denominator=len(counted),excluded_unscored=6,untrusted_other_signature_valid_only_under_other_key=True,worlds=records,
  limitation='No runtime integration; no production trust or signature coverage in v0; synthetic reachability not security certification.'),indent=2))
if __name__=='__main__':main()
