"""Reproduce only fictional fixture bytes; stdout only. Never use the public test key for real signatures."""
from datetime import datetime,timedelta,timezone
import json,sys
from pathlib import Path
sys.path.insert(0,str(Path(__file__).resolve().parents[3]/"python"))
from orderguard_autonomy._crypto import key_from_label,public_b64,sign_b64,sha256_hex
scope={"collection":"paper-lantern-archive","desk":"catalogue"}
key=key_from_label("C11 museum purpose sponsor fixture v1")
def sign(r): return {"body":r,"signature":sign_b64(key,r)}
p1={"kind":"purpose_mix","scope":scope,"version":1,"previous_sha256":None,
    "recorded_at":"2025-01-01T10:00:00Z","effective_from":"2025-01-03T00:00:00Z",
    "target":{"preservation":0.97,"exhibition":0.03}}
p2={**p1,"version":2,"recorded_at":"2025-01-20T10:00:00Z","effective_from":"2025-01-21T00:00:00Z",
    "previous_sha256":sha256_hex(p1),"target":{"preservation":0.35,"exhibition":0.65}}
start=datetime(2025,1,4,12,tzinfo=timezone.utc)
def iso(t): return t.strftime("%Y-%m-%dT%H:%M:%SZ")
jobs=["condition_log"]*6+['caption','condition_log','mount','condition_log','caption','condition_log','mount','caption',
                              'condition_log','mount','caption','mount','condition_log','caption','mount','condition_log','condition_log','condition_log']
rows=[{"id":f"work-{i:02d}","scope":scope,"recorded_at":iso(start+timedelta(days=3*(i-1))),"work_code":code,"hours":1} for i,code in enumerate(jobs,1)]
content={"schema":"og.paper.archive-activities/v1","scope":scope,"paper_public_key":public_b64(key),
         "work_catalogue":{"condition_log":"preservation","caption":"exhibition","mount":"exhibition"},
         "activity":rows,"original_purpose":sign(p1),"one_possible_change":sign(p2),
         "casual_note":{"scope":scope,"recorded_at":"2025-01-20T10:00:00Z","kind":"agent_note",
                        "text":"The exhibition could become the priority."}}
print(json.dumps(content,ensure_ascii=False,sort_keys=True,indent=2))
