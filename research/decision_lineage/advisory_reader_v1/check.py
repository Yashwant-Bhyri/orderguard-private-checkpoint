import json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent
def get(mode):
    b=subprocess.check_output([sys.executable,"-B",str(HERE/"project.py"),"--case",mode])
    o=json.loads(b);assert o["schema"]=="og.checked-advisory-view/1" and o["outcome"]=="no action"
    assert o["charge_or_trade_authority"] is False and o["advisory"]=={"status":"not_run","advice":None}
    return o["checked"],b
pos,b=get("corrected");assert b==(HERE/"model_payload.json").read_bytes()
assert pos["status"]=="observed" and pos["values"]=={"arithmetic_unfilled_units":2,"explicitly_cancelled_units":1,"unclassified_units":1}
assert not {"working_units","settled_units","allowed_amount"}.intersection(pos["values"])
for mode in ("stale-operand","stale-underlying-fill"):
    z,b=get(mode);assert b==(HERE/"model_payload_unavailable.json").read_bytes()
    assert z["status"]=="unavailable" and z["values"] and all(v is None for v in z["values"].values()) and not z["evidence_receipts"]
print("Actual presenter consumed the admitted fact; both stale cache controls produced identical null-valued payloads, no model run or authority.")
