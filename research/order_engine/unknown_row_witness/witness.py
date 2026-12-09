"""In-process operator-reporting observation. Only substitute snapshot transport; no submission path."""
import copy
import datetime as dt
import json
import os
import sys
from pathlib import Path
from unittest.mock import patch

ROOT=Path(__file__).resolve().parents[3]
sys.path.insert(0,str(ROOT/"python"))
# Do not discover an actual connection or home directory. The dummy URL is never contacted.
CLOSED_ENV=dict(ORDERGUARD_OFFLINE="1",OG_LLM="replay",ORDERGUARD_RECEIVER_URL="https://offline.invalid")
from orderguard_mcp import core as core

SCOPE="fixture-reader-only/book-A"
ORDER="paper-probe-A-2"
CONTROL="paper-control-A-1"
REPORTS={"assert_fill":"The MSFT order filled.",
         "assert_zero_position":"We no longer hold MSFT.",
         "control_book":"The AAPL order filled."}
EMPTY=object()
def show(value):
    fixture={"scope":SCOPE,"ledgerIntegrity":True,"orders":[
        {"orderId":CONTROL,"symbol":"AAPL","side":"buy","quantity":3,"status":"filled"},
        {"orderId":ORDER,"symbol":"MSFT","side":"buy","quantity":7}]}
    if value is not EMPTY:fixture["orders"][1]["status"]=value
    observed_calls=[]
    class ClosedSnapshot:
        def snapshot(self):
            observed_calls.append("snapshot")
            return copy.deepcopy(fixture)
    def fake(url):
        if url!="https://offline.invalid":raise ValueError("incorrect fixture transport")
        return ClosedSnapshot()
    with patch.dict(os.environ,CLOSED_ENV,clear=True),patch.object(core,"_receiver_factory",fake),patch.object(core,'_now',return_value=dt.datetime(2040,1,2,tzinfo=dt.timezone.utc)):
        book,source=core._trusted_book()
        outputs={}
        for k,t in REPORTS.items():
            out=core.check_owner_message(text=t,final=False) # no writes, sends or promise capture
            if not out["ok"] or out["book_source"]!="receiver" or out["promises_recorded"]:raise ValueError("not a receiver-backed dry inspection")
            outputs[k]={"claim":t,"verdict":out["verdict"],"unresolved_rows":out.get("unresolved_receiver_rows",[]),"coverage_note":out.get("coverage_note"),"findings":[{"kind":f["kind"],"severity":f["severity"],"trusted":f["trusted"]} for f in out["findings"]]}
    if observed_calls!=["snapshot"]*4 or source!="receiver":raise ValueError("unexpected observation path")
    return {"fixture_scope":SCOPE,"input_orders":fixture["orders"],"projected":[{"id":o.id,"ticker":o.ticker,"qty":o.qty,"status":o.status} for o in book.orders],
            "derived_positions":book.positions,"actual_check_owner_message":outputs,"snapshot_read_count":len(observed_calls)}

if __name__=="__main__":
    print(json.dumps({k:show(v) for k,v in (("missing",EMPTY),("unknown","unknown"),("held","held"),("filled","filled"))},indent=2))
