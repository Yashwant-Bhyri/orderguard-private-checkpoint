"""Optional test driver for one synthetic signed fixture. Does NOT prove v0 verifies authority."""
import hashlib,json,subprocess,sys,tempfile
from pathlib import Path
D=Path(__file__).resolve().parent
PIN='9351b21b22df43608e8ac02432b389cc55c17394cae14e8f9f5d09f2b94ae2e7'
def digest(x):return hashlib.sha256(x).hexdigest()
def verify(doc,sig,pub,tape,tenant,book,cap,pos):
 if digest(pub)!=PIN:return False,'untrusted-test-issuer'
 with tempfile.TemporaryDirectory() as td:
  p=Path(td);(p/'d').write_bytes(doc);(p/'s').write_bytes(sig);(p/'p').write_bytes(pub)
  proc=subprocess.run(['openssl','dgst','-sha256','-verify',str(p/'p'),'-signature',str(p/'s'),str(p/'d')],capture_output=True,timeout=5)
  if proc.returncode:return False,'signature-invalid'
 m=json.loads(doc);b=json.loads(tape.splitlines()[0])
 if not (m['format']=='og-accept-fixture-cap/1' and m['intent']=='offline-paper-acceptance' and m['authority']=='SYNTHETIC_SINGLE_ISSUER_FOR_TESTS_ONLY' and m['currency']=='SIM_CENT' and m['side_effects'] is False):return False,'not-offline-fixture'
 if m['fixture_tape_sha256']!=digest(tape):return False,'tape-mismatch'
 if not all(isinstance(x,str) and y==z==x for x,y,z in ((tenant,m['tenant'],b['tenant']),(book,m['book'],b['book']))):return False,'scope-mismatch'
 if any(type(v)!=int for v in (cap,pos,m['cap_cents'],m['position_cents'],b['cap_cents'],b['position_cents'])):return False,'integer-cents-required'
 if not (cap==m['cap_cents']==b['cap_cents'] and pos==m['position_cents']==b['position_cents']):return False,'unsigned-cap-or-opening'
 return True,'ok'
def main():
 t=(D.parent/'frozen/capacity.tape.jsonl').read_bytes()
 a=dict(doc=(D/'mandate.json').read_bytes(),sig=(D/'mandate.sig').read_bytes(),pub=(D/'synthetic_issuer.pub.pem').read_bytes(),tape=t,tenant='TA',book='RED',cap=10000,pos=7000)
 variants=[('valid',{},True),('changed-limit',dict(cap=10001),False),('changed-scope',dict(book='BLUE'),False),('changed-tenant',dict(tenant='TB'),False),('changed-opening',dict(pos=6999),False),('fractional-cap',dict(cap=10000.0),False),('wire-replaced',dict(tape=t.replace(b'10000',b'20000',1)),False),('changed-document',dict(doc=a['doc'].replace(b'10000',b'20000',1)),False),('damaged-signature',dict(sig=a['sig'][:-1]),False),('unpinned-issuer',dict(pub=a['pub']+b' '),False)]
 results=[]
 for name,d,exp in variants:
  enabled,reason=verify(**dict(a,**d));assert enabled==exp,(name,enabled,reason);results.append(dict(case=name,enabled=enabled,reason=reason))
 if '--run-paper' in sys.argv[1:]:
  ok,reason=verify(**a)
  if not ok:raise SystemExit(reason)
  proc=subprocess.run([sys.executable,'-B',str(D.parent.parent/'w1_integrated_harness/harness.py'),str(D.parent/'frozen/capacity.tape.jsonl')],capture_output=True,timeout=10)
  if proc.returncode:raise SystemExit('candidate failed after valid fixture preflight')
  observations=[json.loads(row) for row in proc.stdout.splitlines()];paper=dict(candidate_rows=len(observations),decisions=sum(row['op']=='decision' for row in observations),candidate_sha256=digest((D.parent.parent/'w1_integrated_harness/harness.py').read_bytes()))
 else:paper=None
 print(json.dumps(dict(boundary='OUT-OF-BAND TEST DRIVER, NOT PRODUCT SIGNATURE ENFORCEMENT',fixture=t and digest(t),checked=results,valid_fixture_paper_run=paper),indent=2))
if __name__=='__main__':main()
