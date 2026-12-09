"""Generate a fictional caller handoff on stdout using the actual SDK with an inert double.
Never imported by the recovery entry point. This is not a durable store or a receiver send.
"""
import argparse
import json
import sys
from dataclasses import asdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
sys.path.insert(0, str(ROOT / "python"))
from orderguard_guard.broker import OrderRouter, OutcomeUnconfirmed, ReceiverPaperBroker


def capture(units):
    class LostLocalReply:
        attempts = 0

        def propose_once(self, symbol, side, quantity, limit_price, *, client_order_id):
            assert (symbol, side, quantity, limit_price, client_order_id) == ("SYN", "buy", units, 10, "paper-40")
            self.attempts += 1
            raise TimeoutError("inert fixture; no transport was used")

    original = {"tenant": "DEMO", "book": "A", "mandate_id": "demo-lifecycle-A",
                "receiver_epoch": "fixture/closed-paper-A/v1", "client_order_id": "paper-40",
                "action": {"symbol": "SYN", "side": "buy", "quantity": units, "limit_price": 10.0}}
    inert = LostLocalReply()
    result = OrderRouter(ReceiverPaperBroker(inert)).route(original["action"], {"decision": "allow"}, original["client_order_id"])
    assert type(result) is OutcomeUnconfirmed and inert.attempts == 1
    return {"schema": "og.fictional-caller-handoff/1", "origin": "authored-offline-example-not-a-live-attempt",
            "caller_clock": {"domain": "fixture/caller-process-events", "ordinal": 1},
            "original": original, "result": {"type": "OutcomeUnconfirmed", **asdict(result)}}


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("quantity", type=int, choices=(39, 40))
    print(json.dumps(capture(ap.parse_args().quantity), sort_keys=True, separators=(",", ":")))
