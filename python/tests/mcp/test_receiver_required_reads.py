"""Operator-required, single configured receiver reads over stock MCP and SDK; no real transport or order."""
import asyncio
import json

import httpx
import pytest
from mcp.shared.memory import create_connected_server_and_client_session

from orderguard_mcp import core
from orderguard_mcp.server import build_server

URL = "https://one-paper.example"
STALE = {"id": "never-expose-session-8", "ticker": "STALE_PRIVATE", "side": "buy", "qty": 891, "status": "held"}
ROW = {"orderId": "visible-probe-9", "symbol": "DEMO", "side": "buy", "quantity": 4, "status": "held"}
OK = {"orders": [ROW], "ledgerIntegrity": True}
TEXT = "Order visible-probe-9 is held for review."


def setup(monkeypatch, responder):
    monkeypatch.setenv("ORDERGUARD_ACCOUNT_READ_POLICY", "receiver_required")
    monkeypatch.setenv("ORDERGUARD_RECEIVER_URL", URL)
    core._S.orders.append(STALE.copy())
    # No order was made. This is separate local bookkeeping returned even during an outage.
    task = core.ledger_record("obligation", "Review the fictional service invoice.")
    assert task["ok"]
    gets = []
    def get(req):
        assert req.method == "GET" and str(req.url) == URL + "/snapshot"
        gets.append(req.method)
        if responder == "offline":
            raise httpx.ConnectError("synthetic drop", request=req)
        code, body, kind = responder
        return httpx.Response(code, json=body, headers={"content-type": kind}, request=req)
    transport = httpx.MockTransport(get)
    monkeypatch.setattr(core, "_snapshot_http_client", lambda **kw: httpx.Client(transport=transport, **kw))
    return gets, task["recorded"]["id"]


async def public_views(duty_id, *, final=False):
    async with create_connected_server_and_client_session(build_server()._mcp_server) as session:
        tools = {t.name: t for t in (await session.list_tools()).tools}
        assert set(tools["ledger_view"].inputSchema["properties"]) == {"item_id"}
        assert set(tools["check_owner_message"].inputSchema["properties"]) == {"text", "final"}
        def body(r):
            assert not r.isError and r.structuredContent == json.loads(r.content[0].text)
            return r.structuredContent
        aggregate = body(await session.call_tool("ledger_view", {}))
        report = body(await session.call_tool("check_owner_message", {"text":TEXT, "final":final}))
        single = body(await session.call_tool("ledger_view", {"item_id":duty_id}))
        return aggregate, report, single


def no_account(views, duty_id, reason):
    aggregate, report, single = views
    assert aggregate["ok"] and aggregate["open_orders"] is None
    assert aggregate["account_read"] == {"status":"unavailable", "reason":reason}
    assert "Current order records are unavailable" in aggregate["digest"]
    assert "orders are listed" not in aggregate["digest"]
    assert [d["id"] for d in aggregate["open"]] == [duty_id]
    assert single["ok"] and single["item"]["bookkeeping_status"]=="open" and "book_source" not in single
    assert report["ok"] is False and report["error"]["type"]=="receiver_book_unavailable"
    assert report["error"]["reason"]==reason and "order_state_checks" not in report
    assert "whole_report_support" not in report and "findings" not in report
    for response in views:
        assert "never-expose-session-8" not in json.dumps(response) and "STALE_PRIVATE" not in json.dumps(response)


@pytest.mark.parametrize("responder,expected", [
    ("offline", "receiver_read_failed"),
    ((409, OK, "application/json"), "receiver_refused_or_unavailable"),  # valid-looking body on a refusal
    ((307, OK, "application/json"), "receiver_refused_or_unavailable"),
    ((200, {"orders": [], "ledgerIntegrity": False}, "application/json"), "snapshot_representation_not_supported"),
    ((200, {"orders": []}, "application/json"), "snapshot_representation_not_supported"),
    ((200, dict(OK, currentAccountProjection="withheld"), "application/json"), "snapshot_representation_not_supported"),
    ((200, OK, "application/vnd.orderguard.paper-correction-review+json"), "snapshot_representation_not_supported"),
    ((200, dict(OK, orders=[dict(ROW, status="partial")]), "application/json"), "unsupported_order_representation"),
    ((200, dict(OK, orders=[ROW, ROW]), "application/json"), "unsupported_order_representation"),
    ((200, dict(OK, orders=[dict(ROW, correctedQuantity=3)]), "application/json"), "unsupported_order_representation"),
])
def test_required_unavailable_is_not_empty_and_local_duties_remain(monkeypatch, responder, expected):
    gets, did = setup(monkeypatch, responder)
    no_account(asyncio.run(public_views(did)), did, expected)
    assert gets == ["GET", "GET"]  # named duty lookup needs no receiver or order
    promise = core.check_owner_message("I will send the invoice report.", final=True)
    assert not promise["ok"] and len(core._load_ledger().items)==1


@pytest.mark.parametrize("policy,url,reason", [
    ("receiver_required", "", "receiver_url_missing_or_invalid"),
    ("receiver_required", "not an endpoint", "receiver_url_missing_or_invalid"),
    ("receiver_required", "https://user:secret@receiver.invalid", "receiver_url_missing_or_invalid"),
    ("typo", URL, "invalid_account_read_policy"),
    ("", URL, "invalid_account_read_policy"),
])
def test_bad_strict_configuration_does_not_select_legacy(monkeypatch, policy, url, reason):
    gets, did = setup(monkeypatch, (200, OK, "application/json"))
    monkeypatch.setenv("ORDERGUARD_ACCOUNT_READ_POLICY", policy)
    monkeypatch.setenv("ORDERGUARD_RECEIVER_URL", url)
    views = asyncio.run(public_views(did))
    no_account(views, did, reason)
    assert not gets and "secret@" not in json.dumps(views)


def test_healthy_same_configured_read_and_explicit_empty_are_available(monkeypatch):
    gets, did = setup(monkeypatch, (200, OK, "application/json"))
    aggregate, report, single = asyncio.run(public_views(did))
    assert aggregate["ok"] and aggregate["book_source"]=="receiver" and "account_read" not in aggregate
    assert [r["id"] for r in aggregate["open_orders"]]==[ROW["orderId"]]
    assert report["whole_report_support"]["status"]=="supported_in_scope" and report["whole_report_support"]["authorizes_send"] is False
    assert single["item"]["bookkeeping_status"]=="open" and gets==["GET", "GET"]
    assert STALE["id"] not in json.dumps([aggregate,report,single])
    monkeypatch.setattr(core,"_snapshot_http_client",lambda **kw:httpx.Client(transport=httpx.MockTransport(
        lambda req:httpx.Response(200,json={"orders":[],"ledgerIntegrity":True})),**kw))
    healthy_empty=core.ledger_view()
    assert healthy_empty["ok"] and healthy_empty["book_source"]=="receiver" and healthy_empty["open_orders"]==[]


@pytest.mark.parametrize("policy", [None, "legacy"])
def test_legacy_still_uses_its_existing_populated_session_fallback(monkeypatch,policy):
    _, did = setup(monkeypatch,"offline")
    if policy is None:
        monkeypatch.delenv("ORDERGUARD_ACCOUNT_READ_POLICY")
    else:
        monkeypatch.setenv("ORDERGUARD_ACCOUNT_READ_POLICY",policy)
    with httpx.Client(transport=httpx.MockTransport(lambda req: (_ for _ in ()).throw(httpx.ConnectError("drop", request=req)))) as http:
        receiver = core.Receiver(URL,client=http,retries=0)
        monkeypatch.setattr(core,"_receiver_factory",lambda _:receiver)
        aggregate, report, _ = asyncio.run(public_views(did))
    assert aggregate["book_source"] == "session (receiver unreachable)"
    assert [r["id"] for r in aggregate["open_orders"]] == [STALE["id"]]
    assert report["ok"] and report["whole_report_support"]["status"]=="not_fully_supported"
