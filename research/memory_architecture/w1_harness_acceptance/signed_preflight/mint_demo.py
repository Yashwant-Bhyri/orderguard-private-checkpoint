"""ONE-TIME test-only fixture creation. Refuses replacement; private key never leaves tempdir."""
import hashlib,json,subprocess,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
if any((HERE/x).exists() for x in ('synthetic_issuer.pub.pem','mandate.json','mandate.sig')):raise SystemExit('fixture already exists')
t=(HERE.parent/'frozen/capacity.tape.jsonl').read_bytes();b=json.loads(t.splitlines()[0])
m=dict(format='og-accept-fixture-cap/1',authority='SYNTHETIC_SINGLE_ISSUER_FOR_TESTS_ONLY',intent='offline-paper-acceptance',fixture_tape_sha256=hashlib.sha256(t).hexdigest(),tenant=b['tenant'],book=b['book'],cap_cents=b['cap_cents'],position_cents=b['position_cents'],currency='SIM_CENT',side_effects=False)
with tempfile.TemporaryDirectory() as td:
 priv=Path(td)/'test-only-ephemeral.pem';pub=HERE/'synthetic_issuer.pub.pem';doc=HERE/'mandate.json'
 doc.write_text(json.dumps(m,sort_keys=True,separators=(',',':'))+'\n')
 def run(*args):subprocess.run(['openssl',*map(str,args)],check=True,capture_output=True,timeout=5)
 run('genpkey','-algorithm','EC','-pkeyopt','ec_paramgen_curve:P-256','-out',priv)
 run('pkey','-in',priv,'-pubout','-out',pub)
 run('dgst','-sha256','-sign',priv,'-out',HERE/'mandate.sig',doc)
 print('public key fixture pin',hashlib.sha256(pub.read_bytes()).hexdigest())
