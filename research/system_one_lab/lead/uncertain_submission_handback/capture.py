"""Exercise the fork's real mapper/router only with an in-memory httpx test transport and network disabled.
No MCP server, exchange credentials, HTTP sockets, real receiver, external system, reconciliation or retry.
"""
import hashlib,json,os,socket,tempfile
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch
from contextlib import ExitStack
D=Path(__file__).resolve().parent;ROOT=D.parents[3]
def h(b):return hashlib.sha256(b).hexdigest()
def canon(x):return json.dumps(x,ensure_ascii=False,sort_keys=True,separators=(',',':')).encode()
def capture_cases():
 with tempfile.TemporaryDirectory(prefix='og-native-offline-handback-') as t, ExitStack() as stack:
    # Set clean config before importing production modules; don't touch the owner's data or settings.
    stack.enter_context(patch.dict(os.environ,{'PATH':'/usr/bin:/bin','HOME':t,'ORDERGUARD_HOME':t+'/blank','OG_LLM':'replay','OG_SPEND_FILE':t+'/unused','ORDERGUARD_RECEIVER_URL':'https://paper.invalid'},clear=True))
    counters={'external':0}
    def refuse(*a,**kw):
        counters['external']+=1;raise AssertionError('external IO not allowed')
    for name in ('connect','connect_ex','sendto'):stack.enter_context(patch.object(socket.socket,name,refuse))
    for name in ('getaddrinfo','create_connection'):stack.enter_context(patch.object(socket,name,refuse))
    import httpx
    from orderguard_guard import broker
    from orderguard_guard.receiver_client import Receiver
    from orderguard_mcp import core
    if Path(core.__file__).resolve()!=ROOT/'python/orderguard_mcp/core.py' or Path(broker.__file__).resolve()!=ROOT/'python/orderguard_guard/broker.py':raise ValueError('wrong native source')
    sources={s:h(Path(f).read_bytes()) for s,f in [('mapper',core.__file__),('router',broker.__file__)]}
    result=[]
    for kind,choice in [('lost_reply','allow'),('gate_refused','refuse'),('awaiting_human','hold'),('paper_fill_receipt','allow')]:
        core.reset_state();mock_calls=[];gate={'decision':choice,'reasons':['synthetic test gate'],'mandate':'paper-test'}
        key='paper-dev-'+kind.replace('_','-')
        order={'symbol':'AAPL','side':'buy','quantity':1,'limit_price':10.0}
        binding={'case':'receipt-'+kind,'scope':'offline test/demonstration only','requested_client_order_id':key,'original_client_order_id':key,'request_fingerprint':broker._fingerprint(order)}
        def fake(req):
            if req.method!='POST' or req.url.host!='paper.invalid' or json.loads(req.content).get('clientOrderId')!=key:raise AssertionError('unexpected fixture invocation')
            mock_calls.append('one_original_mock_post')
            if kind=='lost_reply':raise httpx.ReadTimeout('synthetic timeout, not proof of non-placement')
            if kind!='paper_fill_receipt':raise AssertionError('gate unexpectedly called receiver seam')
            return httpx.Response(200,json={'decision':'filled','orderId':'R-PAPER-F17','trustedPrice':10.0,'ledgerEffect':True})
        before=list(core._S.orders)
        with patch.object(core,'_order_check',lambda *a:(gate,gate,SimpleNamespace(source='test'),None)),patch.object(core,'_receiver_factory',lambda url:Receiver(url,client=httpx.Client(transport=httpx.MockTransport(fake)),retries=3)):
            native=core.submit_order('AAPL','buy',1,10.0,key,as_of='2026-01-15')
        n=len(mock_calls)
        if counters['external'] or n!=(1 if kind in ('lost_reply','paper_fill_receipt') else 0):raise AssertionError('IO boundary changed')
        if kind=='lost_reply' and (native.get('status')!='unconfirmed' or native.get('submitted','MISSING') is not None or core._S.orders!=before):raise AssertionError('uncertainty lost at source')
        if native.get('status')!=dict(lost_reply='unconfirmed',gate_refused='refused',awaiting_human='held',paper_fill_receipt='filled')[kind]:raise AssertionError('wrong upstream category')
        result.append({'source':'orderguard_mcp.core.submit_order','mode':'offline_synthetic_mapper','source_code_digests':sources,'call_binding':binding,'native_result':native,'capture':{'fixture_original_posts':n,'external_socket_attempts':counters['external'],'readback_calls':0,'second_submit_calls':0,'owner_notifications':0,'receiver_is_in_memory':True}})
    core.reset_state()
    return result
if __name__=='__main__':
 x=capture_cases();print(json.dumps(x,ensure_ascii=False,sort_keys=True,indent=2))
