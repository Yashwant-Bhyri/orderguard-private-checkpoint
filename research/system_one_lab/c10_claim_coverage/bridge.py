"""Read a four-sentence staged draft against one locally witnessed held order. No MCP or I/O effects."""
import argparse
from dataclasses import asdict
from hashlib import sha256
import importlib.util
import json
from pathlib import Path
import sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
WIT=ROOT/"research/order_engine/independent_acceptance_v1"
TELL=HERE.parent/"c10_due_report"
NATIVE=ROOT/"python/orderguard_guard/accountability.py"
PINS={
    "accountability.py":"006ed869fd651f1580f28db7f006739e322a2dfa7beec6ac30ded43c75106b0b",
    "witness.py":"bc7b0c86e77bcb7f64459bde639ad80200c35f5fa55a180c8fd713ea0c9019a0",
    "NATIVE_WITNESS_AFTER.json":"3e24d729bcf4b1cb8bf4bd478588aff0b3decb291ad568e421aa3a9f12380b92",
    "paper_owner_receipt.json":"27328da455bd6f305177b4f66f786834b781735cd80b3d5b766920babce347d6",
    "report-v1.txt":"b9fc77d0270cf2c651b715fb9456ce1ff0515a5dbbeab0515626489f2fae2317",
    "mixed-draft.txt":"0cfaf10b67a5a442c86688d063ceab9736b2b4aa720dc28ae27fd11c932fc53b",
}
def read(path):
    raw=path.read_bytes()
    if sha256(raw).hexdigest()!=PINS[path.name]: raise ValueError(f"source pin differs: {path.name}")
    return raw

def verified_module(name,path):
    # Execute the same bytes just pinned, from a dedicated, import-cache-safe namespace.
    spec=importlib.util.spec_from_file_location(name,path)
    mod=importlib.util.module_from_spec(spec)
    sys.modules[name]=mod
    exec(compile(read(path),str(path),"exec"),mod.__dict__)
    return mod

def source_ref(path):
    return {"path":str(path.relative_to(ROOT)),"sha256":PINS[path.name]}

class OrderProjection:
    """Read-only-input protocol consumed by ACC.check_message; never invent cash, marks or balances."""
    def __init__(self,order):
        self.orders=(order,)
        self.positions={}       # no holdings evidence provided; NOT a claim of zero holdings
        self.instruments={}     # exact source ticker only; no invented aliases
        self.as_of=None         # witness is sequence-based, not timestamped
    @property
    def nav(self): return None
    def weight(self,t): return None

def exercise():
    ACC=verified_module("_og_c10_accountability",NATIVE)
    witness=verified_module("_og_c10_native_witness",WIT/"witness.py")
    snap=witness.snapshot()     # previously approved SELECT-only URI (mode=ro&immutable=1)
    if snap!=json.loads(read(WIT/"NATIVE_WITNESS_AFTER.json")): raise ValueError("source no longer reproduces witness")
    row, event=snap["orders"][0], snap["events"][0]
    payload=json.loads(event["payload"])
    if (row["client_order_id"]!=payload["clientOrderId"] or row["order_id"]!=event["order_id"] or
        row["quantity"]!=payload["quantity"] or row["status"]!=event["type"] or row["seq"]!=event["seq"]):
        raise ValueError("paper order-event binding failed")
    o=ACC.Order(row["order_id"],payload["symbol"],payload["side"],row["quantity"],row["status"],fill_price=row["fill_price"])
    book=OrderProjection(o)
    raw=read(HERE/"mixed-draft.txt")
    draft=raw.decode("utf8")
    lines=draft.splitlines()
    native=ACC.check_message(draft,book)
    if len(lines)!=4 or lines[0]!=f"The local paper record lists {row['client_order_id']} as {o.status} for review: {o.side} {o.qty} {o.ticker}.":
        raise ValueError("the exact supported sentence no longer renders from source")
    findings=[asdict(f) for f in native]
    def at(i,status,boundary):
        text=lines[i]
        b=text.encode("utf8")
        if raw.count(b)!=1: raise ValueError("draft span not unique")
        p=raw.index(b)
        return {"text":text,"span_utf8":[p,p+len(b)],"coverage":status,"boundary":boundary,
                "native_findings":[f["kind"] for f in findings if f["sentence"]==text]}
    channel=json.loads(read(TELL/"paper_owner_receipt.json"))
    original_body=read(TELL/"report-v1.txt")
    if channel["body_sha256"]!=sha256(original_body).hexdigest() or channel["body_sha256"]==PINS["mixed-draft.txt"]:
        raise ValueError("wrong draft/channel linkage")
    surviving="\n".join([lines[0],*lines[2:]])+"\n"
    return {"schema":"og.paper.pre-send-claim-coverage/v1","mode":"read_only_fixed_paper_example",
            "operator_decision":"revise" if any(f["severity"]=="material" for f in findings) else "manual_coverage_review",
            "draft":source_ref(HERE/"mixed-draft.txt"),"pure_checker":source_ref(NATIVE),"order_source":source_ref(WIT/"NATIVE_WITNESS_AFTER.json"),
            "native_sqlite_sha256":snap["sha256"],"order_identity":{"order_id":o.id,"client_order_id":row["client_order_id"],"native_seq":row["seq"],
               "symbol":o.ticker,"order_pointer":"/orders/0","event_pointer":"/events/0","binding":"unique held source row and same-ID native event"},
            "coverage":[at(0,"direct_local_observation","Exact line regenerated from the native row and joined event, not inferred from a pass."),
                        at(1,"contradicted_by_local_paper_state" if any(f["severity"]=="material" and f["kind"]=="pending_as_done" and f["sentence"]==lines[1] for f in findings) else "not_established",
                           "Native verifier matches ticker, not arbitrary order IDs. This scoped book has just one order for SYN. External venue state remains unknown."),
                        at(2,"outside_order_checker_not_established","No receipt for this draft or evidence of human reading. A separate paper receipt is for different bytes."),
                        at(3,"outside_order_checker_not_established","No verified completion time before deadline. No timestamp exists on the paper order witness.")],
            "native_findings":findings,"counter_read":{"change":"omit only the fill sentence","remaining_draft_sha256":sha256(surviving.encode()).hexdigest(),
               "native_findings":[asdict(f) for f in ACC.check_message(surviving,book)],"scope":"A clean native scan does not certify the two other claims."},
            "separate_channel_receipt":{"source":source_ref(TELL/"paper_owner_receipt.json"),"scope":channel["scope"],"paper_recipient":channel["destination"],
                 "for_body_sha256":channel["body_sha256"],"applies_to_this_draft":False,"proves_fill":False,"proves_human_read":False},
            "external_delivery":"not_attempted","order_or_ledger_writes":"none"}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--check-paper-draft",action="store_true",required=True)
    p.parse_args()
    print(json.dumps(exercise(),ensure_ascii=False,indent=2))
