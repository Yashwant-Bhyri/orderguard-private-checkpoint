"""Single-attempt SDK propagation. No network: injected MockTransport and explicit socket/DNS guard."""
import concurrent.futures
import json
import socket
import threading

import httpx
import pytest
from orderguard_guard.broker import Fill, OrderRouter, OutcomeUnconfirmed, ReceiverPaperBroker, Reject
from orderguard_guard.receiver_client import Receiver, ReceiverError

ORDER = {"symbol": "SYN", "side": "buy", "quantity": 4, "limit_price": 10}
ALLOW = {"decision": "allow"}


@pytest.fixture(autouse=True)
def forbid_network(monkeypatch):
    attempted_io = []
    def deny(*args, **kwargs):
        attempted_io.append(1)
        raise AssertionError("offline test attempted external IO")
    monkeypatch.setattr(socket.socket, "connect", deny)
    monkeypatch.setattr(socket.socket, "connect_ex", deny)
    monkeypatch.setattr(socket, "getaddrinfo", deny)
    yield
    assert not attempted_io


def receiver(handler):
    client = httpx.Client(transport=httpx.MockTransport(handler), follow_redirects=True)
    return Receiver("https://paper.invalid", client=client, retries=4,
                    sleep=lambda *_: pytest.fail("SDK attempted backoff"))


def test_ambiguous_after_acceptance_across_broker_router_and_alias():
    requests, effects = [], []
    def handler(req):
        command = json.loads(req.content)
        requests.append((req.method, req.url.path, command))
        effects.append(command["clientOrderId"])  # model an applied effect before lost response
        raise httpx.ReadTimeout("PRIVATE transport internals")
    broker = ReceiverPaperBroker(receiver(handler))
    first = OrderRouter(broker).route(ORDER, ALLOW, "original")
    assert isinstance(first, OutcomeUnconfirmed) and not isinstance(first, (Reject, Fill))
    assert "PRIVATE" not in first.reason and "nothing was placed" not in first.reason
    assert first.idempotency_key == "original" and len(first.request_fingerprint) == 64
    assert broker.submit(ORDER, "original").replay
    alias = OrderRouter(broker).route({**ORDER, "limit_price": 10.0}, ALLOW, "replacement")
    assert isinstance(alias, OutcomeUnconfirmed) and alias.idempotency_key == "original"
    changed = broker.submit({**ORDER, "quantity": 5}, "original")
    assert isinstance(changed, Reject) and "original key is unresolved" in changed.reason
    assert len(requests) == 1 and requests[0][:2] == ("POST", "/propose") and effects == ["original"]


def test_concurrent_same_key_does_not_send_twice():
    entered, release, calls = threading.Event(), threading.Event(), []
    def handler(req):
        calls.append(req); entered.set()
        assert release.wait(3)
        raise httpx.ReadTimeout("lost")
    b = ReceiverPaperBroker(receiver(handler))
    with concurrent.futures.ThreadPoolExecutor(2) as pool:
        first = pool.submit(b.submit, ORDER, "same")
        assert entered.wait(3)
        second = pool.submit(b.submit, ORDER, "same")
        release.set()
        assert isinstance(first.result(3), OutcomeUnconfirmed)
        assert isinstance(second.result(3), OutcomeUnconfirmed) and second.result().replay
    assert len(calls)==1


@pytest.mark.parametrize("reply", [
    lambda r: httpx.Response(503), lambda r: httpx.Response(307,headers={"Location":"https://other.invalid"}),
    lambda r: httpx.Response(200,text="truncated"), lambda r: httpx.Response(400,json={"decision":"filled","orderId":"wrong"}),
    lambda r: httpx.Response(200,json={"decision":"filled"}), lambda r: httpx.Response(200,json={"decision":"unknown"})])
def test_ambiguous_or_malformed_response_never_auto_retried(reply):
    seen = []
    b = ReceiverPaperBroker(receiver(lambda r:(seen.append(r), reply(r))[1]))
    for _ in range(2): assert isinstance(b.submit(ORDER, "orig"), OutcomeUnconfirmed)
    assert len(seen)==1


def test_false_default_error_not_evidence_of_nonexecution():
    class Custom:
        def propose_once(self,*a,**k): raise ReceiverError("unclassified failure")
    assert isinstance(ReceiverPaperBroker(Custom()).submit(ORDER, "orig"), OutcomeUnconfirmed)


def test_definite_pre_dispatch_refusal_and_genuine_receiver_denial_are_distinct():
    seen = []
    b = ReceiverPaperBroker(receiver(lambda r: (seen.append(r), httpx.Response(200,json={"decision":"denied","reason":"outside_mandate"}))[1]))
    bad=b.submit({**ORDER,"quantity":0}, "x"); assert isinstance(bad, Reject) and "this attempt was not sent" in bad.reason
    assert not seen
    denied=b.submit(ORDER,"y"); assert isinstance(denied, Reject) and denied.reason=="outside_mandate" and not denied.transient
    assert len(seen)==1


def test_missing_single_attempt_interface_never_falls_back_to_legacy_retries():
    class Legacy:
        def propose(self,*a,**k): pytest.fail("unsafe fallback")
    r=ReceiverPaperBroker(Legacy()).submit(ORDER,"orig")
    assert isinstance(r,Reject) and "not sent" in r.reason
