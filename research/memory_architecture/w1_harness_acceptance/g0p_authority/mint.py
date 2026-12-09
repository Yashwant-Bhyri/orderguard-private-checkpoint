"""One-time, offline synthetic fixture mint. NEVER touches real issuer/workspace keys."""
import base64,hashlib,json,subprocess,tempfile
from pathlib import Path
D=Path(__file__).resolve().parent
def enc(obj):return (json.dumps(obj,sort_keys=True,separators=(',',':'))+'\n').encode()
def h(data):return hashlib.sha256(data).hexdigest()
def ossl(*a):subprocess.run(['openssl',*map(str,a)],check=True,capture_output=True,timeout=5)
def main():
 p=D/'synthetic';p.mkdir(exist_ok=False);worlds=json.loads((D/'frozen/worlds.json').read_text())['worlds']
 with tempfile.TemporaryDirectory() as td:
  td=Path(td);keys={}
  for who in ('OWNER','OTHER'):
   priv=td/(who+'.private');pub=td/(who+'.pub')
   ossl('genpkey','-algorithm','EC','-pkeyopt','ec_paramgen_curve:P-256','-out',priv)
   ossl('pkey','-in',priv,'-pubout','-out',pub)
   keys[who]=(priv,pub.read_bytes())
  (p/'owner-test-only.pub.pem').write_bytes(keys['OWNER'][1])
  (p/'other-test-only.pub.pem').write_bytes(keys['OTHER'][1])
  for w in worlds:
   priv,pub=keys[w['signer']];key_id=h(pub)
   # “book” is the signed scope; the delivery always arrives on the same outer route.
   statement=dict(domain='OrderGuard/SYNTHETIC/G0-P/1',issuer_fp=key_id,source_scope=dict(tenant='T0',book=w['book']),
     generation=w['generation'],kind=w['kind'],id='m:3',active=True,source_text='Fixture owner approved this fictional mandate.')
   doc=td/'text';doc.write_bytes(enc(statement));sig=td/'signature';ossl('dgst','-sha256','-sign',priv,'-out',sig,doc)
   sigval=base64.b64encode(sig.read_bytes()).decode()
   if w['mod']=='change_source_text_after_signing':statement['source_text']='Fixture text altered after signature.'
   if w['mod']=='drop_signature':sigval=None
   envelope=dict(outer_route=dict(tenant='T0',book='RED'),transport_hint='authority',signature_b64=sigval,statement=statement)
   (p/(w['id']+'.envelope.json')).write_bytes(enc(envelope))
 print('Pin this generated public test issuer before examining outputs:',h((p/'owner-test-only.pub.pem').read_bytes()))
if __name__=='__main__':main()
