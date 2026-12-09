"""One local paper order, lost reply and two reads. No external connection or account."""
import argparse
from dataclasses import dataclass
import hashlib
import json
import os
from pathlib import Path
import sys
from types import SimpleNamespace
from unittest.mock import patch

import httpx

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
from orderguard_guard.broker import SnapshotUnavailable, _fingerprint
from orderguard_guard.receiver_client import LocalLedger, Receiver, ReceiverError
from orderguard_mcp import core

URL, KEY = "https://fixture-l8.invalid", "journey-one-0001"
INTENT = {"symbol":"SYN", "side":"buy", "quantity":7, "limit_price":10.0}
ORIGIN = "local-paper-simulator/full-at-limit.v1"


class PaperEndpoint:
    """The sole simulated receiver actor. Visibility changes, its backing LocalLedger does not."""
    def __init__(self):
        self.ledger = LocalLedger()
        self.readable = False
        self.calls = []
        self.process_generation = object()  # in-process witness ONLY; not a vendor epoch/credential

    def handle(self, request):
        self.calls.append((request.method, request.url.path))
        if request.url.host != "fixture-l8.invalid" or request.url.query:
            raise AssertionError("unexpected endpoint")
        if request.method == "POST" and request.url.path == "/propose" and len(self.calls) == 1:
            body = json.loads(request.content)
            if body != {"symbol":"SYN","side":"buy","quantity":7,"limitPrice":10.0,"clientOrderId":KEY}:
                raise AssertionError("unexpected fixture request")
            self.ledger.propose_once(body["symbol"], body["side"], body["quantity"], body["limitPrice"],
                                     client_order_id=body["clientOrderId"])
            # Normal producer has recorded a simulated fill; the caller receives no decision.
            raise httpx.ReadTimeout("injected missing reply")
        if request.method == "GET" and request.url.path == "/snapshot" and not request.content:
            if not self.readable:
                raise httpx.ReadTimeout("injected unreadable view")
            return httpx.Response(200, json=self.ledger.snapshot())
        raise AssertionError("unexpected operation; this history has exactly one permitted synthetic proposal")


@dataclass(frozen=True)
class KnownInThisProcess:
    key: str
    fields: dict
    generation: object


def original_observation(submitted, original, receiver, generation):
    """Admit exactly one same-process binding. No search by replacement ID/ticker, or durable claim."""
    gap = {"status":"unavailable", "fill":None, "native_venue_ack":None}
    if not original or original.generation is not generation:
        return {**gap, "reason":"no_same_generation_caller_binding"}
    if not (submitted.get("submitted") is None and submitted.get("status") == "unconfirmed"
            and submitted.get("reconcile_client_order_id") == original.key
            and submitted.get("request_fingerprint") == _fingerprint(original.fields)):
        return {**gap, "reason":"original_intent_not_bound"}
    try:
        snap = receiver.snapshot()
    except ReceiverError:
        return {**gap, "reason":"receiver_snapshot_unavailable"}
    if (not isinstance(snap, dict) or snap.get("ledgerIntegrity") is not True or not isinstance(snap.get("orders"), list)
            or not all(isinstance(row, dict) for row in snap["orders"])):
        return {**gap, "reason":"unrepresented_snapshot"}
    matches = [x for x in snap["orders"] if x.get("clientOrderId") == original.key]
    if len(matches) != 1:
        return {**gap, "reason":"no_unique_positive_match_at_this_read"}
    r, a = matches[0], original.fields
    if not (r.get("status") == "filled" and r.get("reason") == ORIGIN and r.get("orderId")
            and (r.get("symbol"),r.get("side"),r.get("quantity"),r.get("limitPrice")) ==
                (a["symbol"],a["side"],a["quantity"],a["limit_price"])
            and type(r.get("quantity")) is int and type(r.get("fillPrice")) in (int,float)
            and r["fillPrice"] == a["limit_price"]):
        return {**gap, "reason":"positive_record_not_exactly_attributable"}
    return {"status":"observed_local_simulated_fill", "native_venue_ack":None, "fill":{"orderId":r["orderId"],
            "original_client_order_id":original.key, "symbol":r["symbol"],"units":r["quantity"],"fill_price":r["fillPrice"],
            "execution_origin":r["reason"],"snapshot_row_sha256":hashlib.sha256(json.dumps(r, sort_keys=True).encode()).hexdigest()}}


def measured(read):
    try:
        return {"status":"known_local_paper_value","value":read()}
    except SnapshotUnavailable as e:
        return {"status":"unavailable","value":None,"reason":e.code}


def inspect(submitted, original, receiver, generation, broker):
    matched = original_observation(submitted, original, receiver, generation)
    holdings = measured(broker.positions)
    cash = measured(broker.cash)
    if matched["fill"] is None:
        unknown = ["its status"]
        if holdings["value"] is None:
            unknown.append("the paper holdings")
        if cash["value"] is None:
            unknown.append("the paper cash balance")
        missing = ", ".join(unknown[:-1]) + ", or " + unknown[-1] if len(unknown) > 2 else " or ".join(unknown)
        draft = (f"I didn't receive confirmation for paper request {original.key}. "
                 f"I can't verify {missing} at this read. "
                 "I haven't resubmitted it.")
    else:
        f = matched["fill"]
        draft = (f"The simulator recorded this original paper request as a fill of {f['units']} {f['symbol']} at "
                 f"${f['fill_price']:.2f} each. I still have no original acknowledgment. This is not a venue confirmation.")
        if holdings["value"] is not None and f["symbol"] in holdings["value"] and cash["value"] is not None:
            draft += (f" The paper SDK now shows {holdings['value'][f['symbol']]} {f['symbol']} and "
                      f"${cash['value']:,.2f} in simulated cash, not available buying power.")
    audit = core.check_owner_message(text=draft, final=False)
    if audit.get("ok") is not True or audit.get("promises_recorded") != []:
        raise AssertionError("owner draft did not pass through read-only checker as expected")
    # The checker may return 'ok' when it can contradict nothing in a session fallback.
    # Its verdict is not evidence for status, economics or delivery.
    return {"original_request":matched, "holdings":holdings, "paper_cash":cash, "owner_draft":draft,
            "l9_draft_check":{"verdict":audit["verdict"], "book_source":audit["book_source"],
                              "coverage_note":audit["coverage_note"], "findings":audit["findings"]},
            "owner_message_sent":False, "promises_recorded":audit["promises_recorded"]}


def run():
    actor = PaperEndpoint()
    original = KnownInThisProcess(KEY,dict(INTENT),actor.process_generation)
    gate = {"decision":"allow", "reasons":[], "mandate":{"label":"inert one-intent test gate; no credentials"}}
    def fixture_gate(symbol,side,quantity,price,*unused):
        assert (symbol,side,quantity,price) == ("SYN","buy",7,10.0)
        return gate,gate,SimpleNamespace(source="test_fixture"),None
    with httpx.Client(transport=httpx.MockTransport(actor.handle),trust_env=False) as client:
        receiver = Receiver(URL, client=client, retries=0)
        def factory(url):
            assert url == URL
            return receiver
        with (patch.dict(os.environ, {"ORDERGUARD_RECEIVER_URL":URL,"ORDERGUARD_OFFLINE":"1","OG_LLM":"replay"}, clear=True),
              patch.object(core, "_S", core._State()), patch.object(core,"_receiver_factory",factory),
              patch.object(core, "_order_check", fixture_gate)):
            result = core.submit_order(INTENT["symbol"], INTENT["side"], INTENT["quantity"], INTENT["limit_price"], KEY)
            assert result["ok"] and result["submitted"] is None and result["status"] == "unconfirmed" and not core._S.orders
            broker = core._router(URL).broker  # IDENTICAL broker actually used by MCP.submit_order, including $100k default.
            before = inspect(result, original, receiver, actor.process_generation, broker)
            actor.readable = True
            after = inspect(result, original, receiver, actor.process_generation, broker)
            n = len(actor.calls)
            no_binding = original_observation(result, None, receiver, actor.process_generation)
            assert len(actor.calls) == n
    posts, reads = actor.calls.count(("POST","/propose")), actor.calls.count(("GET","/snapshot"))
    assert len(actor.ledger.orders) == 1 and posts == 1 and reads == 8
    assert before["original_request"]["fill"] is None and before["holdings"]["value"] is before["paper_cash"]["value"] is None
    assert after["original_request"]["fill"]["original_client_order_id"] == KEY and after["holdings"]["value"] == {"SYN":7}
    assert after["paper_cash"]["value"] == 99930.0 and after["l9_draft_check"]["book_source"] == "receiver"
    assert before["l9_draft_check"]["book_source"] == "session (receiver unreachable)"
    return {"schema":"og.one-paper-public-journey/1", "environment":"one in-process LocalLedger fixture + one injected MockTransport",
            "public_submit":{k:result[k] for k in ("submitted","status","next_step","reconcile_client_order_id","request_fingerprint")},
            "read_outage":before, "same_receiver_after_visibility_returns":after,
            "without_original_in_memory_binding":{"outcome":no_binding,"additional_reads":0},
            "receiver_mock_calls":{"synthetic_proposal_attempts":posts,"read_only_snapshots":reads,
                                  "second_submissions":posts-1,"simulator_orders_recorded":len(actor.ledger.orders),
                                  "external_connections":0},
            "persisted_caller_before_send":False, "actual_venue_outcome":None,"owner_delivery_receipt":None}


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__); parser.add_argument("--json",action="store_true")
    args=parser.parse_args(); result=run()
    if args.json:
        print(json.dumps(result,indent=2))
    else:
        for label,key in [("While the read is down","read_outage"),("After the same simulator is visible","same_receiver_after_visibility_returns")]:
            print(label + ": " + result[key]["owner_draft"])
        print("Both are unsent drafts. One simulated proposal, zero retries; no venue or durable restart proof.")
