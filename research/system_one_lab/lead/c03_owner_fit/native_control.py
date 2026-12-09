"""Actual scope-check library function, neutral same-order offline double; no live Decisions client."""
from pathlib import Path
import hashlib,json,sys
D=Path(__file__).resolve().parent;ROOT=D.parents[3];NATIVE=ROOT/'python'
def canonical(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def pin(b):return hashlib.sha256(b).hexdigest()
def identity(x):return pin(canonical(x))
def require(c,s):
    if not c:raise ValueError(s)
PINS={'scope.py':'8af08628d4054dd8aae52bb18022623f4be2bd9b09fcc9e946569868bd389945','labelled_scope.py':'249c4cc86220b9840ccfe925a443e616295578875b98409ec8634307c090e77f','copilot.py':'e7ce1f60da8711fc68378f4d87a2009d2f5cdda798ec84ef1ba3f211670a3eed','triage.py':'2daf37a6548ba52fd5e030737787d2e1a7e28442e9e0531af79fc3084cf9de0a','advice.py':'1878d2e7c286febd80ed6cd4a75b5126f64c62b8f5290d357ace7943028ba815'}
class Stub:
    """Returns a chosen fixture answer; records the actual prepared model payload, makes zero calls."""
    def __init__(self,reply):self.reply=reply;self.state=None;self.question=None;self.calls=0
    def ask(self,state,questions):
        self.calls+=1;self.state=state;self.question=questions
        return {} if self.reply is None else {'match':{'type':'noul','noul':self.reply}}
def actual_fixture(*,metadata=None,reply=0.95):
    measured={k:pin((NATIVE/'orderguard_review'/k).read_bytes()) for k in PINS}
    after={**PINS,'scope.py':'d56fc84625ddd5eb5d6a973e0ff8c6cdce08636f70769ac3f27cab42881dca3d','advice.py':'53def74233ada3247ace5eba159d39a70d299bc9f38ef7450f1abf54835ac282'}
    require(measured in (PINS,after),'native source changed')
    sys.path.insert(0,str(NATIVE)) if str(NATIVE) not in sys.path else None
    from orderguard_review import scope_check
    from orderguard_review.labelled_scope import MANDATE,SET
    id,_,intent,order=SET[0];mandate=dict(MANDATE)
    if metadata is not None:mandate['owner_purpose_reference']=metadata
    stub=Stub(reply);result=scope_check(mandate,order,intent,decisions=stub)
    require(stub.calls==1,'expected one local injected callback')
    return {'schema':'og.dev.native-agent-intent-check/v1','case':id,'domain':'native-paper-order','proposal_fingerprint':identity(order),'library':'orderguard_review.scope_check','input_at_injected_callback':stub.state,'prepared_state_sha256':identity(stub.state),'question_contract_sha256':identity(stub.question),'native_scope_result':{'match_probability':result['match_probability'],'mismatch_probability':result['mismatch_probability'],'suggested_action':result['suggested_action'],'advice_available':result['advice']['available']},'execution':'fixed_offline_test_double_not_a_model','owner_purpose_assessment':'not_performed_by_native_function','provider_calls':0}
def contrast():
    # Different irrelevant canaries are not owner records. They test what information survives native summarization.
    a=actual_fixture(metadata='synthetic-marker-one');b=actual_fixture(metadata='synthetic-marker-two')
    c=actual_fixture(metadata='synthetic-marker-one',reply=None)
    return {'first':a,'same_proposal_second_prepared_state_sha256':b['prepared_state_sha256'],'owner_metadata_changes_native_state':a['prepared_state_sha256']!=b['prepared_state_sha256'],
            'unavailable_control':c['native_scope_result'],'conclusion':'The function compares an order against what the agent said. Both callers prepared identical input. No actual model answered, and no same-proposal authenticated owner purpose was supplied.'}
if __name__=='__main__':print(json.dumps(contrast(),sort_keys=True))
