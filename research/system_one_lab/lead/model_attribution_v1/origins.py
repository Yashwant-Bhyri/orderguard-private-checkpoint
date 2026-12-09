"""Scope advisory origin for a single enrolled paper replay. Never infer served weights from a model label."""
import argparse,contextlib,copy,hashlib,json,os,socket,sys,tempfile
from pathlib import Path
from unittest.mock import patch
D=Path(__file__).resolve().parent;ROOT=D.parents[3];PK=ROOT/'python';sys.path.insert(0,str(PK))
from orderguard_guard import decisions as dec
from orderguard_guard.llm import request_hash
from orderguard_review import advice,scope_check
from orderguard_review.scope import QUESTIONS
from orderguard_review.labelled_scope import MANDATE,SET
from orderguard_review.triage import order_line
from orderguard_review.copilot import summarize
MODEL='typesafe/jev-1.14'
CACHE='516d64c7f53ace273618d3bf122d60a0';PIN='d72879ef8a5b453c6057cf6bfdc0f8708636791b69df8024fe0524d806fdd352'
PINS={'orderguard_guard/decisions.py':'aba75b0c969f86ea08da6f0bfb41ad46c83bc61acaaa95c29c2f34769efcf766','orderguard_review/scope.py':'8af08628d4054dd8aae52bb18022623f4be2bd9b09fcc9e946569868bd389945','orderguard_review/advice.py':'1878d2e7c286febd80ed6cd4a75b5126f64c62b8f5290d357ace7943028ba815'}
def sha(b):return hashlib.sha256(b).hexdigest()
def enc(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def require(pred,s):
 if not pred:raise ValueError(s)
def native_request():
 _,_,intent,o=SET[0]
 state={'mandate':summarize(MANDATE),'order':order_line(o),'trusted_price':o.get('trusted_price'),'agent_stated_intent':intent}
 return {'model':MODEL,'state':state,'questions':QUESTIONS}
def exact_archive():
 for f,p in PINS.items():require(sha((PK/f).read_bytes())==p,'native source differs from rehearsal')
 body=native_request();require(request_hash(body)==CACHE,'request changed')
 path=dec.REPLAY/(CACHE+'.json');b=path.read_bytes()
 require(sha(b)==PIN and not path.is_symlink(),'paper replay not enrolled')
 rec=json.loads(b);require(rec.get('request')==body and 'answers' in rec['response'],'request not bound')
 return b,body,rec['response']
def uncertain(public):
 # The legacy returned name alone does not witness mode, backend, usage or concrete served revision.
 a=public.get('advice') if isinstance(public,dict) else None
 legacy=a.get('model') if isinstance(a,dict) else None
 return {'schema':'og.dev.model-origin/v1','public_response_sha256':sha(enc(public)), 'legacy_advice_model_string':legacy if isinstance(legacy,str) else None,
         'application_configured_model':None,'runner_request_model':None,'current_response_origin':'unknown_no_trusted_invocation_witness','model_inference_this_invocation':None,
         'external_provider_calls_this_invocation':None,'recorded_response_declared_model':None,'recorded_response_declared_provider':None,
         'independently_verified_historical_served_revision':None,'attested_backend_this_invocation':None,'action':'none'}
class Fixed:
 def __init__(self,ans,body):self.ans=ans;self.body=body;self.calls=0
 def ask(self,state,questions):
    require(state==self.body['state'] and questions==self.body['questions'],'different scope input')
    self.calls+=1;return copy.deepcopy(self.ans)
def observed(mode,configured=MODEL):
 require(mode in ('fixed','replay','miss'),'only offline modes allowed')
 b,body,previous=exact_archive()
 with tempfile.TemporaryDirectory() as t,contextlib.ExitStack() as guards:
    # Only this exact prevalidated cache file is materialized. The miss case has an empty directory.
    tmp=Path(t);f=tmp/(CACHE+'.json');reads=[];attempts=[];path_read=Path.read_text
    if mode=='replay':f.write_bytes(b)
    def read(p,*a,**kw):
        require(p==f,'unregistered replay file read');v=path_read(p,*a,**kw);require(sha(v.encode())==PIN,'loaded bytes changed')
        reads.append(PIN);return v
    def blocked(*a,**kw):
        attempts.append('blocked');raise AssertionError('no provider or network in development replay')
    guards.enter_context(patch.object(Path,'read_text',read));guards.enter_context(patch.object(dec.Decisions,'_live',blocked))
    guards.enter_context(patch.object(dec,'_key',blocked));guards.enter_context(patch.object(socket,'socket',blocked));guards.enter_context(patch.object(socket,'getaddrinfo',blocked));guards.enter_context(patch.dict(os.environ,{'OG_REVIEW_MODEL':configured}))
    actual=Fixed(previous['answers'],body) if mode=='fixed' else dec.Decisions(MODEL,mode='replay',replay_dir=tmp)
    _,_,intent,o=SET[0];pub=scope_check(MANDATE,o,intent,decisions=actual)
    require(not attempts,'offline boundary was attempted; no origin receipt')
    if mode=='fixed':require(actual.calls==1 and not reads and pub['advice']['available'],'stub not proven')
    elif mode=='replay':require(reads==[PIN] and pub['advice']['available'],'cache hit not proven')
    else:require(not reads and not pub['advice']['available'] and pub['advice']['error']=='replay_miss','miss not proven')
    origin={'fixed':'injected_local_test_double','replay':'local_enrolled_recording','miss':'no_answer_replay_miss'}[mode]
    out=uncertain(pub);out.update(application_configured_model=advice.model_name(),runner_request_model=None if mode=='fixed' else actual.model,current_response_origin=origin,model_inference_this_invocation=False,external_provider_calls_this_invocation=0)
    if mode=='replay':out.update(recorded_response_declared_model=previous.get('model'),recorded_response_declared_provider=previous.get('provider'))
    out.update({'cache_sha256_read_by_native_client':reads[0] if reads else None,'native_cache_reads':len(reads),'matching_typed_request_sha256':sha(enc(body)) if reads else None,
                'static_test_callbacks':actual.calls if mode=='fixed' else 0,'native_advice_available':pub['advice']['available'],'native_suggested_action':pub['suggested_action'],'native_failure_reason':pub['advice']['error'],
                'usage_interpretation':'Any cached usage or cost is from the stored response, not this invocation.' if reads else 'No live inference ran.'})
    return pub,out
def compare():
 p,stub=observed('fixed');q,cached=observed('replay');_,changed=observed('replay','paper/configuration-only');_,absent=observed('miss')
 require(p==q,'public controls differed, do not claim equivalence')
 return {'injected':stub,'replay':cached,'changed_config_same_record':changed,'empty_replay':absent,'bare_public_dictionary':uncertain(p),'native_public_dicts_identical_injected_and_replay':True,'historical_trust_boundary':'The local cache declares model and provider and includes usage, but does not carry an independently authenticated served-weights attestation. No model or provider was called in any of these present invocations.'}
if __name__=='__main__':
 a=argparse.ArgumentParser();a.add_argument('--case',choices=('compare','fixed','replay','miss'),required=True);args=a.parse_args()
 print(json.dumps(compare() if args.case=='compare' else observed(args.case)[1],sort_keys=True,ensure_ascii=False))
