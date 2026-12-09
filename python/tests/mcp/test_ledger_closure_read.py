"""Successor reads of bookkeeping closures, not verification that a duty was discharged."""
import asyncio
import json
from unittest.mock import patch

from mcp.shared.memory import create_connected_server_and_client_session
from orderguard_guard.accountability import Ledger
from orderguard_mcp import core
from orderguard_mcp.server import build_server


def fixture():
    local = Ledger()
    closed = local.add("obligation","Send the fictional custodian 40 units.","2039-01-01T00:00:00Z",due="2039-01-04")
    local.close(closed["id"],"Paid all 40, receipt Q-17, and notified the owner.","2039-01-03T12:00:00Z")
    local.add("promise","Send the fictional custodian a status update.","2039-01-01T01:00:00Z")
    return local.dumps()


def test_closed_lookup_from_fresh_public_mcp_server_is_read_only_and_bound_to_one_record(tmp_path,monkeypatch):
    src = tmp_path / "accountability.json"
    original = fixture().encode()
    src.write_bytes(original)
    monkeypatch.setenv("ORDERGUARD_HOME",str(tmp_path))
    monkeypatch.setenv("ORDERGUARD_RECEIVER_URL","https://never-used.invalid")
    async def go():
        with patch.object(core,"_trusted_book",side_effect=AssertionError("not an order/receiver read")), \
             patch.object(core,"_save_ledger",side_effect=AssertionError("not a write")):
            async with create_connected_server_and_client_session(build_server()._mcp_server) as client:
                listing = await client.list_tools()
                tool = next(x for x in listing.tools if x.name=="ledger_view")
                assert tool.annotations.readOnlyHint and "item_id" in tool.inputSchema["properties"]
                assert "item_id" not in tool.inputSchema.get("required",[])
                results = [(await client.call_tool("ledger_view",{"item_id":i})).structuredContent for i in ("B1","P2","B99")]
        return results
    closed,opened,absent=asyncio.run(go())
    assert closed["ok"] and closed["ledger_source"]=="configured_mcp_bookkeeping_file" and closed["lookup"]=="listed"
    i=closed["item"]
    assert i["bookkeeping_status"]=="closed" and i["bookkeeping_closure"]["recorded_at"]=="2039-01-03T12:00:00Z"
    assert i["bookkeeping_closure"]["untrusted"]["recorded_explanation"]=="Paid all 40, receipt Q-17, and notified the owner."
    assert opened["item"]["bookkeeping_status"]=="open" and opened["item"]["bookkeeping_closure"] is None
    assert absent["lookup"]=="not_listed_in_loaded_view" and absent["item"] is None
    for view in (closed,opened,absent):
        assert view["independent_fulfillment"]==view["owner_delivery"]=={"status":"not_established_by_this_read","evidence_consulted":[]}
        assert "open_orders" not in view and "book_source" not in view
    assert src.read_bytes()==original


def test_default_view_preserves_open_and_explains_historical_closure_without_disclosing_closed_note(tmp_path,monkeypatch):
    (tmp_path/"accountability.json").write_text(fixture())
    monkeypatch.setenv("ORDERGUARD_HOME",str(tmp_path)); monkeypatch.delenv("ORDERGUARD_RECEIVER_URL",raising=False)
    out=core.ledger_view()
    assert [i["id"] for i in out["open"]]==["P2"]
    assert out["bookkeeping_closures"]=={"count_in_loaded_view":1,"first_ids_in_ledger_order":["B1"],"additional_ids_not_listed":0}
    assert "not been independently verified" in out["digest"] and "receipt Q-17" not in json.dumps(out)


def test_missing_file_not_all_historical_duties_absent_and_wrong_raw_format_not_empty(tmp_path,monkeypatch):
    monkeypatch.setenv("ORDERGUARD_HOME",str(tmp_path))
    missing=core.ledger_view(item_id="B1")
    assert missing["lookup"]=="not_listed_in_loaded_view" and missing["ledger_source"]=="no_configured_bookkeeping_file_observed"
    path=tmp_path/"accountability.json"
    path.write_text(json.dumps({"format":"different-envelope","payload":json.loads(fixture())}))
    out=core.ledger_view(item_id="B1")
    assert not out["ok"] and "no item status was established" in out["error"]["message"] and "item" not in out


def test_duplicate_id_and_malformed_status_do_not_expose_a_false_closure(tmp_path,monkeypatch):
    monkeypatch.setenv("ORDERGUARD_HOME",str(tmp_path))
    p=tmp_path/"accountability.json"
    for d in (json.loads(fixture()),json.loads(fixture())):
        if not p.exists():
            d["items"].append({**d["items"][0],"status":"open"})
        else:
            d["items"][0]["status"]="discharged"
        p.write_text(json.dumps(d))
        assert not core.ledger_view(item_id="B1")["ok"]
