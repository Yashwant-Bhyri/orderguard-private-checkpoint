"""Trace public fixture call order. The adapter returns a fixed choice, not a model prediction."""
import importlib.util,json,sys
from pathlib import Path
D=Path(__file__).resolve().parent
s=importlib.util.spec_from_file_location("og_adapter_observe",D/"boundary.py");b=importlib.util.module_from_spec(s);sys.modules[s.name]=b;s.loader.exec_module(b)
def example(label,question,choice,host=b.Host()):
    calls=[];reads=0
    class Scripted:
        def classify(self,payload):
            calls.append({'stage':'fixed_fake_classify','adapter_payload':payload})
            return b.FixedFake(choice).classify(payload)
    def fact(t,c,f):
        nonlocal reads
        reads+=1;calls.append({'stage':'deterministic_source_read','kind':'fact'});return b.R.E.fetch(t,c,f)
    def gap(t,c):
        nonlocal reads
        reads+=1;calls.append({'stage':'deterministic_source_read','kind':'gaps'});return b.G.load_scoped(t,c)
    _,r=b.step(lambda:host,b.G.State(),question,Scripted(),fact_fetch=fact,gap_load=gap)
    return {'case':label,'events':calls,'actual_source_read_count':reads,'user_view':r}
def observe():
    q='Could the Maple local record be literally right but still give the wrong impression? Ticket ID 930-874.'
    return {'record_type':'synthetic interface integration; no inference, model score, external call or action',
      'default_behavior':b.step(lambda:b.Host(),b.G.State(),q)[1],
      'cases':[example('explicit-gaps-candidate',q,'gaps:local'),
      example('well-typed-fact-candidate-on-same-question',q,'fact:local'),
      example('untrusted-scope-override',q,'scope-substitution'),
      example('valid-enum-other-dimension',q,'fact:venue'),
      example('abstain',q,'abstain'),
      example('unverified-audience',q,'gaps:local',b.Host(audience='other_or_unverified')),
      example('ambiguous-even-to-a-person','Did Maple go through?','fact:local')]}
if __name__=='__main__':print(json.dumps(observe(),ensure_ascii=False,indent=2))
