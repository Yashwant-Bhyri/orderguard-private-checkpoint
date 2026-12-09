"""Native Python client/wrapper, mocked HTTP transport only, network disabled."""
import dataclasses, json, socket, sys
from pathlib import Path
ROOT=Path(__file__).resolve().parents[4]
sys.path.insert(0,str(ROOT/'python'))
def no_network(*a,**k): raise RuntimeError("network disabled")
socket.socket.connect=no_network
socket.socket.connect_ex=no_network
socket.getaddrinfo=no_network
import httpx
from orderguard_guard.receiver_client import Receiver, ReceiverError
from orderguard_guard.broker import ReceiverPaperBroker, Reject
def wire(kind):
    attempts=[]
    def callback(req):
        attempts.append(json.loads(req.content)['clientOrderId'])
        if kind=='before-connect': raise httpx.ConnectError('synthetic not connected')
        if kind=='lost-response': raise httpx.ReadTimeout('synthetic lost response')
        raise AssertionError(kind)
    r=Receiver('https://example.invalid', retries=0, client=httpx.Client(transport=httpx.MockTransport(callback),trust_env=False))
    return r,attempts
def run():
    out={}
    order={'symbol':'SYN','side':'buy','quantity':1,'limit_price':100.0}
    for k,expected in [('before-connect',False),('lost-response',True)]:
        r,calls=wire(k)
        try:
            r.propose('SYN','buy',1,100.0,client_order_id='client-A')
        except ReceiverError as ex:
            assert ex.outcome_unknown==expected and ex.transient
            unknown=ex.outcome_unknown
        else: raise AssertionError(k)
        finally: r.close()
        r,bcalls=wire(k)
        try: b=ReceiverPaperBroker(r).submit(order,'client-A')
        finally: r.close()
        assert calls==bcalls==['client-A'] and isinstance(b,Reject) and b.transient
        structural={f.name:getattr(b,f.name) for f in dataclasses.fields(b) if f.name!='reason'}
        assert 'outcome_unknown' not in structural
        out[k]={'client_outcome_unknown':unknown,'broker_type':type(b).__name__,'broker_structured':structural,'broker_text':b.reason}
    assert out['before-connect']['broker_structured']==out['lost-response']['broker_structured']
    assert 'nothing was placed' in out['lost-response']['broker_text'] and 'may not have been applied' in out['lost-response']['broker_text']
    print(json.dumps(out,indent=2,sort_keys=True))
if __name__=='__main__': run()
