"""Local HTTPX transport callbacks; no sockets, no external effects."""
import dataclasses, hashlib, json, socket
from pathlib import Path
def offline(*_,**__): raise AssertionError('network forbidden')
socket.getaddrinfo=socket.socket.connect=socket.socket.connect_ex=offline
from adapter import Request,Candidate,sha
from orderguard_guard.receiver_client import Receiver,ReceiverError
from orderguard_guard.broker import ReceiverPaperBroker
import httpx
HERE=Path(__file__).resolve().parent
BASE=Request('t','A','https://receiver.fixture.invalid','m','r',1,'client-A','SYN','buy',2,10000)
def fixture(sequence,retries=0):
    queue=iter(sequence); sent=[]
    def respond(req):
        assert req.method=='POST' and str(req.url)==BASE.source+'/propose'
        sent.append(json.loads(req.content))
        code=next(queue)
        if code=='connect': raise httpx.ConnectError('synthetic',request=req)
        if code=='read': raise httpx.ReadTimeout('synthetic',request=req)
        if code=='503': return httpx.Response(503)
        if code=='invalid_json': return httpx.Response(200,content=b'not json')
        return httpx.Response(200,json={'filled':{'decision':'filled','orderId':'paper-A','ledgerEffect':True},
          'bad_state':{'decision':'invented'},'missing_order':{'decision':'filled','ledgerEffect':True}}[code])
    return Receiver(BASE.source,client=httpx.Client(transport=httpx.MockTransport(respond),trust_env=False),retries=retries,sleep=lambda _:None),sent
def native_error(stages,retries):
    r,sent=fixture(stages,retries)
    try: r.propose(BASE.symbol,BASE.side,BASE.quantity,BASE.price_cents/100,client_order_id=BASE.client_key)
    except ReceiverError as x:
        assert sent==[BASE.body()]*len(stages)
        return {'attempt_count':len(sent),'outcome_unknown':x.outcome_unknown,'transient':x.transient}
    finally: r.close()
    raise AssertionError('expected error')
def run():
    raw=(HERE/'expected.json').read_bytes()
    assert hashlib.sha256(raw).hexdigest()==(HERE/'EXPECTED.sha256').read_text().split()[0]
    gold=json.loads(raw); rows=[]
    alters={'zero_quantity':{'quantity':0},'blank_key':{'client_key':''},'altered_quantity':{'quantity':1},
            'other_book':{'book':'B'},'other_key':{'client_key':'client-B'},'other_reservation_generation':{'reservation_generation':2}}
    plans={'read_then_connect':['read','connect'],'read_then_filled':['read','filled']}
    for name,stim,want,n in gold['cases']:
        a=Candidate(BASE); stages=plans.get(stim,[stim]); history=[]
        req=dataclasses.replace(BASE,**alters.get(stim,{}))
        r,sent=fixture(stages,2 if stim=='native_retries_on' else 0)
        try:
            for _ in stages:
                obs=a.attempt(r,req); history.append(obs.status)
                assert obs.reservation_action=='retain' and obs.ledger_effect=='none' and 'nothing was placed' not in obs.message.lower()
        finally: r.close()
        assert obs.status==want and len(sent)==n and sent==[BASE.body()]*n, (name,history,sent)
        assert obs.submitted_identity==(BASE.identity() if n else None)
        rows.append({'case':name,'statuses':history,'sent':n,'outcome':dataclasses.asdict(obs)})
    malformed=native_error(['invalid_json'],0); opaque=native_error(['read','connect'],1)
    assert malformed['outcome_unknown'] is False and opaque['outcome_unknown'] is False
    r,sent=fixture(['read']); a=Candidate(BASE)
    try:
        legacy=ReceiverPaperBroker(r).submit({'symbol':'SYN','side':'buy','quantity':2,'limit_price':100.0},BASE.client_key)
    finally:r.close()
    observed=a.opaque_legacy_result(legacy)
    assert observed.status=='insufficient_evidence' and 'nothing was placed' in legacy.reason
    historical=json.loads((HERE.parent/'g1_assumptions'/'client-result.json').read_text())
    assert legacy.reason==historical['lost-response']['broker_text']
    return {'status':'detached_reference_only','case_count':len(rows),'expected_sha256':hashlib.sha256(raw).hexdigest(),
        'cases':rows,'contrary_controls':{'native_malformed_response':malformed,'native_implicit_retries_lost_then_connect':opaque,
        'actual_legacy_broker':{'type':type(legacy).__name__,'text_matches_retained_red':True,'reference_fallback':observed.status}}}
if __name__=='__main__':print(json.dumps(run(),sort_keys=True,indent=2))
