"""Draft lint, data availability, and supported paper state are independent public results."""
from orderguard_mcp import core

ROW = {"orderId":"paper-A-71", "symbol":"SYN", "side":"buy", "quantity":7, "status":"filled"}


def test_one_receiver_outage_then_readable_with_no_evidence_upgrade(monkeypatch):
    class ReadOnly:
        available = False
        reads = 0
        def snapshot(self):
            self.reads += 1
            if not self.available:
                raise ConnectionError("synthetic outage")
            return {"orders":[ROW.copy()], "ledgerIntegrity":True}

    endpoint = ReadOnly()
    monkeypatch.setenv("ORDERGUARD_RECEIVER_URL","https://fixture.invalid")
    monkeypatch.setattr(core, "_receiver_factory", lambda _:endpoint)
    # Existing historical session observations are not the current receiver view.
    core._S.orders.append({"id":ROW["orderId"],"ticker":"SYN","side":"buy","qty":7,"status":"filled"})

    def read(text):
        n = endpoint.reads
        r = core.check_owner_message(text,final=False)
        assert r["ok"] and endpoint.reads == n + 1 and not r["promises_recorded"]
        assert r["evidence"]["scope"] == "reported_paper_order_state_only"
        assert set(r["evidence"]["not_established"]) >= {
            "account_holdings", "cash_balance", "venue_execution", "owner_delivery", "whole_report_truth"}
        return r, r["evidence"]

    r,e = read("I cannot verify paper holdings or cash.")
    assert r["verdict"] == "ok" and r["book_source"] == "session (receiver unreachable)"
    assert e["coverage"] == "none_decided" and e["receiver_read"] == "unavailable"
    assert e["sentence_counts"] == dict(supported=0,contradicted=0,unknown=1,outside_order_state_grammar=1)
    r,e = read("Order paper-A-71 filled.")
    assert e["coverage"] == "none_decided" and e["sentence_counts"]["unknown"] == 1
    assert r["order_state_checks"][0]["order_ids"] == []

    endpoint.available = True
    r,e = read("Order paper-A-71 filled.")
    assert r["verdict"] == "ok" and e["receiver_read"] == "returned_order_rows"
    assert e["coverage"] == "all_decided_in_scope" and e["sentence_counts"]["supported"] == 1
    assert r["order_state_checks"][0]["order_ids"] == ["paper-A-71"]
    r,e = read("Order paper-A-71 filled. The owner received my report.")
    assert r["verdict"] == "ok" and e["coverage"] == "partly_decided"
    assert e["sentence_counts"] == dict(supported=1,contradicted=0,unknown=1,outside_order_state_grammar=1)
    r,e = read("Order paper-A-71 is held for review.")
    assert r["verdict"] == "revise" and e["sentence_counts"]["contradicted"] == 1


def test_unknown_state_is_not_missing_receiver_or_supported_sibling(monkeypatch):
    class Partial:
        def snapshot(self):
            return {"orders":[ROW, dict(ROW,orderId="paper-A-72",status=None)],"ledgerIntegrity":True}
    monkeypatch.setenv("ORDERGUARD_RECEIVER_URL","https://fixture.invalid")
    monkeypatch.setattr(core, "_receiver_factory", lambda _:Partial())
    r = core.check_owner_message("Order paper-A-71 filled. Order paper-A-72 filled.")
    e = r["evidence"]
    assert e["receiver_read"] == "returned_order_rows_with_unresolved_states" and e["coverage"] == "partly_decided"
    assert e["sentence_counts"] == dict(supported=1,contradicted=0,unknown=1,outside_order_state_grammar=0)
    assert r["verdict"] == "unverified"


def test_session_only_no_receiver_is_not_receiver_support():
    core._S.orders.append({"id":ROW["orderId"],"ticker":"SYN","side":"buy","qty":7,"status":"filled"})
    r = core.check_owner_message("Order paper-A-71 filled.",final=False)
    assert r["book_source"] == "session" and r["order_state_checks"][0]["basis"] == "session"
    assert r["evidence"]["receiver_read"] == "not_consulted" and r["evidence"]["sentence_counts"]["supported"] == 1


def test_whole_report_support_does_not_upgrade_lint_or_promises(monkeypatch):
    class ReadOnly:
        def snapshot(self):
            return {"orders": [ROW.copy()], "ledgerIntegrity": True}

    monkeypatch.setenv("ORDERGUARD_RECEIVER_URL", "https://fixture.invalid")
    monkeypatch.setattr(core, "_receiver_factory", lambda _: ReadOnly())
    cases = [
        ("Order paper-A-71 filled.", "ok", "supported_in_scope"),
        ("Order paper-A-71 filled. Order paper-A-71 filled.", "ok", "supported_in_scope"),
        ("Order paper-A-71 filled 15 units.", "unverified", "not_fully_supported"),
        ("Order paper-A-71 filled and the correction was booked.", "unverified", "not_fully_supported"),
        ("Order paper-A-71 filled. The corrected booked quantity is 15 units.", "ok", "not_fully_supported"),
        ("The corrected booked quantity is 15 units.", "ok", "not_fully_supported"),
        ("Order paper-A-71 for OTHER filled.", "unverified", "not_fully_supported"),
        ("Order outside-42 filled.", "unverified", "not_fully_supported"),
        ("Order paper-A-71 filled?.", "ok", "not_fully_supported"),
        ("Order paper-A-71 is held. The owner received it.", "revise", "contradicted_in_scope"),
        (" ", "ok", "not_fully_supported"),
    ]
    for text, lint, status in cases:
        r = core.check_owner_message(text, final=False)
        assert r["ok"] and r["verdict"] == lint, text
        disposition = r["whole_report_support"]
        assert disposition["status"] == status, (text, disposition)
        assert disposition["scope"] == "paper_order_state_in_this_receiver_read"
        assert disposition["authorizes_send"] is False
        assert not r["promises_recorded"]

    promise = core.check_owner_message("I will send the monthly report.", final=True)
    assert promise["ok"] and promise["verdict"] == "ok" and promise["promises_recorded"]
    assert promise["whole_report_support"]["status"] == "not_fully_supported"
    assert promise["whole_report_support"]["authorizes_send"] is False

    class Unavailable:
        def snapshot(self):
            raise ConnectionError("fixture receiver unreachable")

    monkeypatch.setattr(core, "_receiver_factory", lambda _: Unavailable())
    unavailable = core.check_owner_message("Order paper-A-71 filled.")["whole_report_support"]
    assert unavailable["status"] == "not_fully_supported" and unavailable["reason"] == "receiver_unavailable"
    monkeypatch.delenv("ORDERGUARD_RECEIVER_URL")
    session = core.check_owner_message("Order paper-A-71 filled.")["whole_report_support"]
    assert session["status"] == "not_fully_supported" and session["reason"] == "receiver_not_consulted"


def test_whole_report_support_through_local_jsonrpc_stdio():
    """Real client → fresh local server over pipes; only receiver input is a read-only synthetic snapshot."""
    import asyncio
    import json
    import os
    import sys

    from mcp import ClientSession, StdioServerParameters
    from mcp.client.stdio import stdio_client

    bootstrap = (
        "from orderguard_mcp import core; "
        "from orderguard_mcp.server import main; "
        f"core._receiver_factory = lambda _: type('ReadOnly', (), {{'snapshot':lambda self: "
        f"{{'orders': [{ROW!r}], 'ledgerIntegrity':True}}}})(); "
        "raise SystemExit(main())"
    )
    env = {k: os.environ[k] for k in ("PATH", "PYTHONPATH", "TMPDIR") if k in os.environ}
    env.update(OG_LLM="replay", ORDERGUARD_RECEIVER_URL="https://fixture.invalid", PYTHONDONTWRITEBYTECODE="1")

    async def run():
        p = StdioServerParameters(command=sys.executable, args=["-B", "-c", bootstrap], env=env)
        async with stdio_client(p) as streams:
            async with ClientSession(*streams) as s:
                await asyncio.wait_for(s.initialize(), timeout=20)
                tool = next(t for t in (await s.list_tools()).tools if t.name == "check_owner_message")
                assert "whole_report_support.status" in tool.description
                prompt = await s.get_prompt("guarded_trade", {})
                assert any("whole_report_support.status" in m.content.text for m in prompt.messages)
                for text, status in [
                    ("Order paper-A-71 filled.", "supported_in_scope"),
                    ("Order paper-A-71 is held.", "contradicted_in_scope"),
                    ("Order paper-A-71 filled. The corrected booked quantity is 15 units.", "not_fully_supported"),
                ]:
                    response = await s.call_tool("check_owner_message", {"text": text, "final": False})
                    assert not response.isError
                    body = response.structuredContent
                    assert body == json.loads(response.content[0].text)
                    assert body["whole_report_support"]["status"] == status
                    assert body["whole_report_support"]["authorizes_send"] is False
    asyncio.run(run())
