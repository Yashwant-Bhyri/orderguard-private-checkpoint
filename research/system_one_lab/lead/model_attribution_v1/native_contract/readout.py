"""Show the new native public dictionary. One tracked paper replay and its matching injected answer; no provider."""
import hashlib,json,sys
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[5];sys.path.insert(0,str(ROOT/'python'))
from orderguard_guard import decisions as D
from orderguard_review import scope_check
from orderguard_review.labelled_scope import MANDATE,SET
CACHE='516d64c7f53ace273618d3bf122d60a0.json'
pin='d72879ef8a5b453c6057cf6bfdc0f8708636791b69df8024fe0524d806fdd352'
def run():
 raw=(D.REPLAY/CACHE).read_bytes()
 if hashlib.sha256(raw).hexdigest()!=pin:raise ValueError('unrecognized test fixture')
 class LocalFake:
    def ask(self,*_):return json.loads(raw)['response']['answers']
 _,_,intent,order=SET[0]
 def denied(*a,**kw):raise AssertionError('backend forbidden')
 with patch.object(D.Decisions,'_live',denied),patch.object(D,'_key',denied):
    outputs={k:scope_check(MANDATE,order,intent,decisions=d) for k,d in [('recorded',D.Decisions('typesafe/jev-1.14',mode='replay')),('injected',LocalFake())]}
 if not all(x['advice']['available'] for x in outputs.values()):raise RuntimeError('demo did not complete')
 return outputs
if __name__=='__main__':print(json.dumps(run(),ensure_ascii=False,sort_keys=True,indent=2))
