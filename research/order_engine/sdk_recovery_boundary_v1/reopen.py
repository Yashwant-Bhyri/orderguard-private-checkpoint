"""Read a pre-existing synthetic native hold after fresh process start. Never create data or send a command."""
import hashlib
import json
import subprocess
from pathlib import Path

ROOT=Path(__file__).resolve().parents[3]
FIXTURE=ROOT/"research/memory_architecture/w1_paper_order_lifecycle/fixture"
DB=FIXTURE/"held.sqlite"; MAP=FIXTURE/"tape/scope.json"
PIN="6f8a7ecd2da55d44e108cd9a0a4724cb81f900f7f6bb098c51198b96fb078f34"
MAP_PIN="b19328a22bb166f57155ee89716a87c3a2462446016c134c56d0e777428729ba"
def sha(b):return hashlib.sha256(b).hexdigest()
def read(quantity):
    request={"v":"og-paper-shadow/1","tenant":"DEMO","book":"A","mandate_id":"demo-lifecycle-A","client_order_id":"paper-40",
             "action":{"symbol":"SYN","side":"buy","quantity":quantity,"limit_price":10}}
    p=subprocess.Popen(["/usr/bin/sandbox-exec","-p","(version 1)(allow default)(deny network*)(deny file-write*)",
                        "node",str(ROOT/"receiver/bridge/paper-v2-shadow.mjs"),"--snapshot",str(DB),"--sha256",PIN,"--read-scope",str(MAP)],
                       stdin=subprocess.PIPE,stdout=subprocess.PIPE,stderr=subprocess.PIPE)
    out,_=p.communicate(json.dumps(request).encode(),timeout=15)
    if p.returncode:raise ValueError("read-only native reader failed")
    d=json.loads(out)
    return p.pid,{k:d[k] for k in ("mode","status","reason","original_economic_event","current_disposition","original_decision_response",
                    "original_delivery","delivered_to_owner","acknowledged_frontier","grants_authority","new_effect")}
def main():
    if sha(DB.read_bytes())!=PIN or sha(MAP.read_bytes())!=MAP_PIN:raise ValueError("unrecognized physical snapshot or scope")
    pid1,first=read(40);pid2,again=read(40);pid3,counter=read(39)
    if not (len({pid1,pid2,pid3})==3 and first==again and first["status"]=="observed" and
            first["current_disposition"]["native_status"]==first["original_economic_event"]["type"]=="held"
            and first["new_effect"] is False and first["grants_authority"] is False
            and counter["status"]=="withheld" and counter["reason"]=="action_binding_mismatch"
            and not counter["original_economic_event"] and not counter["current_disposition"]
            and sha(DB.read_bytes())==PIN):
        raise ValueError("read or contrary control contradicted enrollment")
    print(json.dumps({"schema":"og.sdk-recovery-boundary-witness/1","source":"existing closed native fixture; not a restarted SDK caller",
          "scope":"DEMO/A/demo-lifecycle-A","client_order_id":"paper-40","material_request":{"symbol":"SYN","side":"buy","quantity":40,"limit_price":10},
          "snapshot_sha256":PIN,"two_distinct_process_reads_identical":True,"same_key_quantity_39":counter["reason"],
          "native_read":first,"sdk_durable_unknown_record":"NOT_ESTABLISHED","snapshot_unchanged":True},indent=2))
if __name__=="__main__":main()
