"""Paper-only public MCP admission and agenda for a civil date. No receiver, delivery, or live storage."""
import asyncio
import datetime as dt
import json

import pytest
from mcp.shared.memory import create_connected_server_and_client_session

from orderguard_guard.accountability import Ledger
from orderguard_mcp import core
from orderguard_mcp.server import build_server


@pytest.fixture
def desk(tmp_path,monkeypatch):
    monkeypatch.setenv("ORDERGUARD_HOME",str(tmp_path))
    monkeypatch.setenv("ORDERGUARD_RECEIVER_URL","")
    monkeypatch.setenv("ORDERGUARD_OFFLINE","1")
    monkeypatch.setattr(core,"_now",lambda: dt.datetime(2028,2,28,12,tzinfo=dt.timezone.utc))
    monkeypatch.setattr(core,"_receiver_factory",lambda *_: pytest.fail("an external receiver was consulted"))
    return tmp_path/"accountability.json"


def test_public_intake_rejects_impossible_calendar_without_saving(desk):
    async def call():
        async with create_connected_server_and_client_session(build_server()._mcp_server) as c:
            async def record(day):
                return (await c.call_tool("ledger_record", {"kind":"obligation","text":"Review the paper index.","due":day})).structuredContent
            bad = await record("2027-02-29")
            assert not bad["ok"] and bad["error"]["type"]=="invalid_input" and not desk.exists()
            good = await record("2028-02-29")
            assert good["ok"] and good["recorded"]["id"]=="B1"
            before = desk.read_bytes()
            assert not (await record("2028-04-31"))["ok"]
            assert desk.read_bytes()==before
    asyncio.run(call())
    lg=Ledger()
    with pytest.raises(ValueError,match="real calendar date"):
        lg.add("request","Paper clock","stamp",due="2027-02-29")
    assert lg.seq==0 and lg.items==[]


def test_public_agenda_retains_both_open_duties_and_unknown_legacy_deadline(desk):
    # The intentionally damaged local fixture stands in for a historical raw MCP ledger. No actual ledger is accessed.
    lg=Ledger()
    lg.add("obligation","Read the paper index.","2028-02-01",due="2028-02-29")
    lg.add("obligation","Check the archive card.","2028-02-02")
    lg.add("request","Read the undated note.","2028-02-03")
    raw=json.loads(lg.dumps());raw["items"][1]["due"]="2027-02-29"
    bytes_before=(json.dumps(raw)+"\n").encode()
    desk.write_bytes(bytes_before)
    async def call():
        async with create_connected_server_and_client_session(build_server()._mcp_server) as c:
            view=(await c.call_tool("ledger_view",{})).structuredContent
            single=(await c.call_tool("ledger_view",{"item_id":"B2"})).structuredContent
            return view,single
    view,single=asyncio.run(call())
    assert view["ok"] and view["bookkeeping_closures"]["count_in_loaded_view"]==0
    by={r["id"]:r for r in view["open"]}
    assert (by["B1"]["due"],by["B1"]["due_status"])==("2028-02-29","recorded_date")
    assert by["R3"]["due_status"]=="not_recorded" and by["R3"]["due"] is None
    assert by["B2"]["due"] is None and by["B2"]["due_status"]=="invalid_recorded_date"
    assert by["B2"]["untrusted"]["recorded_due"]=="2027-02-29"
    rows=view["digest"].splitlines()
    assert "due in 1 day(s)" in next(r for r in rows if r.startswith("B1 "))
    old=next(r for r in rows if r.startswith("B2 "))
    assert "deadline unknown" in old and "OVERDUE" not in old
    i=single["item"]
    assert i["bookkeeping_status"]=="open" and i["due"] is None and i["due_status"]=="invalid_recorded_date"
    assert i["untrusted"]["recorded_due"]=="2027-02-29" and i["bookkeeping_closure"] is None
    assert single["independent_fulfillment"]["status"]=="not_established_by_this_read"
    assert desk.read_bytes()==bytes_before
