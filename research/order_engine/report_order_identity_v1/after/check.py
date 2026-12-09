"""Fresh actual MCP checks on the frozen fictional rows. No writes, sends, or order methods.
Shape of public check: exact reference vs symbol-level existence, read from independent expected cases below.
"""
import copy
import hashlib
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[3]
sys.path.insert(0,str(ROOT/"python"))
from orderguard_mcp import core
FROZEN_SHA="b47f9aab4d69f699d92f280cf6205966cc35b339aaa53fa449cec61105fdb691"
frozen=(HERE.parent/"observed.json").read_bytes()
assert hashlib.sha256(frozen).hexdigest()==FROZEN_SHA
rows=json.loads(frozen)["input_rows"]
A,B=[r["orderId"] for r in rows]
assert rows[0]["status"]=="filled" and rows[1]["status"]=="held"

def check(rows,probes):
    reads=[]
    class Receiver:
        def snapshot(self):
            reads.append(1)
            return {"scope":"dev-paper-book-A","ledgerIntegrity":True,"orders":copy.deepcopy(rows)}
    def factory(url):
        assert url=="https://offline.invalid"
        return Receiver()
    seen={}
    with patch.dict(os.environ,{"ORDERGUARD_RECEIVER_URL":"https://offline.invalid","ORDERGUARD_OFFLINE":"1","OG_LLM":"replay"},clear=True),patch.object(core,"_receiver_factory",factory):
        for name,(sent,verdict,grade,expected_ids) in probes.items():
            got=core.check_owner_message(text=sent,final=False)
            assert got["ok"] and got["book_source"]=="receiver" and not got["promises_recorded"]
            detail=got.get("order_state_checks",[])
            matched=[c for c in detail if c.get("status")==grade and set(expected_ids)<=set(c.get("order_ids",[]))]
            ids={i for c in detail for i in c.get("order_ids",[])}
            errors=[]
            if got["verdict"]!=verdict:errors.append("actual public verdict differs")
            if not matched:errors.append("no claim check with expected status and witness IDs")
            if name.startswith("named") and (ids&{A,B})-set(expected_ids):errors.append("unrelated sibling cited")
            seen[name]={"draft":sent,"expected":{"verdict":verdict,"claim_status":grade,"evidence_ids":expected_ids},"actual":{k:got.get(k) for k in ("verdict","book_source","coverage_note","order_state_checks","findings")},"differences":errors}
    assert len(reads)==len(probes)
    return seen
probes={
    "named_filled":(f"Order {A} for SYN filled.","ok","supported",[A]),
    "named_held_claimed_filled":(f"Order {B} for SYN filled.","revise","contradicted",[B]),
    "named_held_omitted_ticker":(f"Order {B} filled.","revise","contradicted",[B]),
    "ambiguous":("The SYN order filled.","unverified","unverified",[]),
    "missing_named":("Order paper-A-73 for SYN filled.","unverified","unverified",[]),
    "aggregate_any":("At least one SYN order filled.","ok","supported",[A]),
    "aggregate_all":("All SYN orders filled.","revise","contradicted",[B]),
}
if __name__=="__main__":
    passes={label:check(row_set,probes) for label,row_set in (("forward",rows),("reverse",rows[::-1]))}
    errors={f"{direction}/{name}":r["differences"] for direction,group in passes.items() for name,r in group.items() if r["differences"]}
    print(json.dumps({"original_sha256":FROZEN_SHA,"scope":"fictional paper snapshot; actual check_owner_message(final=False); no send","passes":passes,"differences":errors},indent=2))
    raise SystemExit(int(bool(errors)))
