"""Exercise the real submit_order mapper and router, with a mock gate and an in-memory HTTP transport."""
import json
import socket
from types import SimpleNamespace

import httpx
from orderguard_guard.receiver_client import Receiver
from orderguard_mcp import core


def test_unknown_is_neither_unsubmitted_nor_filled_and_never_added_to_owner_orders(monkeypatch):
    attempted_io=[]
    def deny(*args,**kwargs):
        attempted_io.append(1)
        raise AssertionError("offline test attempted external IO")
    monkeypatch.setattr(socket.socket,"connect",deny); monkeypatch.setattr(socket,"getaddrinfo",deny)
    monkeypatch.setenv("ORDERGUARD_RECEIVER_URL","https://paper.invalid")
    gate={"decision":"allow","reasons":[],"mandate":"synthetic"}
    monkeypatch.setattr(core,"_order_check",lambda *a:(gate,gate,SimpleNamespace(source="test"),None))
    calls=[]
    def lost(req):
        calls.append(json.loads(req.content))
        raise httpx.ReadTimeout("internal connection detail")
    monkeypatch.setattr(core,"_receiver_factory",lambda url:Receiver(url,client=httpx.Client(transport=httpx.MockTransport(lost)),retries=3))
    before=list(core._S.orders)
    for key in ("original-0001","original-0001","replacement-0002"):
        r=core.submit_order("AAPL","buy",1,10.0,key)
        assert r["submitted"] is None and r["status"]=="unconfirmed" and r["next_step"]=="reconcile_original"
        assert r["reconcile_client_order_id"]=="original-0001" and r["requested_client_order_id"]==key
        assert "internal connection detail" not in json.dumps(r) and len(r["request_fingerprint"])==64
    assert [r["clientOrderId"] for r in calls]==["original-0001"] and before==core._S.orders and not attempted_io
