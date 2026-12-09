"""Read-only historical-development fixture, actual MCP owner review. No submit even in simulation."""
import hashlib
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch
ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"python"))
from orderguard_mcp import core
from orderguard_guard.receiver_client import LocalLedger, ReceiverError

PIN="54579c7f637101e22fcadda6dc40bd21024ae814afbf004f561bcf1183bf2045"
packet=(ROOT/"research/order_engine/paper_public_journey_v1/observed.json").read_bytes()
assert hashlib.sha256(packet).hexdigest()==PIN
prior=json.loads(packet)
restored=prior["same_receiver_after_visibility_returns"]
fill=restored["original_request"]["fill"]
record={"orderId":fill["orderId"],"clientOrderId":fill["original_client_order_id"],"symbol":fill["symbol"],"side":"buy","status":"filled","quantity":fill["units"],"limitPrice":fill["fill_price"],"fillPrice":fill["fill_price"],"reason":fill["execution_origin"]}
assert hashlib.sha256(json.dumps(record,sort_keys=True).encode()).hexdigest()==fill["snapshot_row_sha256"]
class ReadOnlyEndpoint:
    def __init__(self,ledger):
        self.ledger=ledger; self.visible=False; self.calls=0
    def snapshot(self):
        self.calls+=1
        if not self.visible: raise ReceiverError("archived synthetic outage")
        return self.ledger.snapshot()
def run():
    ledger=LocalLedger()
    ledger.orders.append(dict(record))  # hydrate isolated memory from pinned bytes; no proposal
    reader=ReadOnlyEndpoint(ledger)
    positive=f"Order {record['orderId']} for {record['symbol']} filled."
    probes=[("outage_draft",False,prior["read_outage"]["owner_draft"]),
         ("positive_while_unavailable",False,positive),
         ("recovered_exact",True,positive),
         ("recovered_original_draft",True,restored["owner_draft"]),
         ("recovered_mixed",True,positive+" The customer received the original acknowledgment.")]
    checks={}
    with patch.dict(os.environ,{"ORDERGUARD_RECEIVER_URL":"https://offline.invalid","ORDERGUARD_OFFLINE":"1","OG_LLM":"replay"},clear=True),patch.object(core,"_S",core._State()),patch.object(core,"_receiver_factory",lambda u:reader if u=="https://offline.invalid" else None):
        for key,vis,text in probes:
            reader.visible=vis
            out=core.check_owner_message(text=text,final=False)
            assert out["ok"] and not out["promises_recorded"]
            checks[key]={"draft":text,"result":{k:v for k,v in out.items() if k not in ("data_notice","layer")}}
    assert reader.calls==len(probes) and ledger.orders==[record]
    return {"archived_fixture_sha256":PIN,"matching_row_sha256":fill["snapshot_row_sha256"],
            "checker_sha256":hashlib.sha256((ROOT/"python/orderguard_mcp/core.py").read_bytes()).hexdigest(),
            "reads":reader.calls,"test_boundary":"same in-memory development simulator; preloaded pinned row; zero proposals/sends/network; no proof of ACK or venue","out":checks}
if __name__=="__main__": print(json.dumps(run(),indent=2))
