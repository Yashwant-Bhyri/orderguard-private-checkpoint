"""Normalize independent observed stage findings; never run a broker, nor adjudicate economic truth.

Input is a pinned, redacted report from a single independent observer. The evidence pointers address
the observer's own structured observations. No recursion into other receipts or source file paths.
"""
from __future__ import annotations

import argparse
import hashlib
import json
from pathlib import Path
import re

CONTRACT_PIN = "25c438a802d581aaae5ab918ea58d5b639b98d6d73268d1a70c3e1f0658e9aaa"
STAGES = ("before_handoff", "handoff_count", "reply_loss_and_exit", "fresh_exact_lookup",
          "disposition", "no_resend", "no_owner_delivery")
STATES = {"pass", "fail", "not_measured"}
PIN = re.compile(r"[0-9a-f]{64}\Z")
SCOPE = "single_closed_paper_run"
sha = lambda raw: hashlib.sha256(raw).hexdigest()


def no_repeat(pairs):
    out = {}
    for k,v in pairs:
        if k in out:
            raise ValueError("ambiguous duplicate JSON field")
        out[k] = v
    return out


def pointed(obj, pointer):
    # Only paths under the authorized typed, redacted observation block. Never read files or print
    # unfiltered records to stdout. A valid observed zero is not missing coverage.
    if not isinstance(pointer,str) or not re.fullmatch(r"/observations(?:/[A-Za-z][A-Za-z_0-9]*)+", pointer):
        raise ValueError("unusable observation pointer")
    for part in pointer.split("/")[1:]:
        if not isinstance(obj,dict) or part not in obj:
            raise ValueError("observation does not exist")
        obj = obj[part]
    if obj is None or (isinstance(obj,(dict,list,str)) and not obj):
        raise ValueError("missing observation")
    return obj


def normalize(doc=None, source_pin=None):
    if doc is not None:
        if not isinstance(doc,dict) or doc.get("schema")!="og.stitched-observer-facts/v1" or doc.get("scope")!=SCOPE:
            raise ValueError("not the enrolled single-run observer schema")
        if doc.get("acceptance_contract_sha256")!=CONTRACT_PIN:
            raise ValueError("observer used a different contract")
        if not isinstance(doc.get("run_binding_sha256"),str) or not PIN.fullmatch(doc["run_binding_sha256"]):
            raise ValueError("missing one-run binding")
        if not isinstance(doc.get("stages"),dict) or set(doc["stages"])-set(STAGES):
            raise ValueError("unknown stage")
    out = {}
    for name in STAGES:
        member = doc["stages"].get(name) if doc is not None else None
        status = "not_measured"; reason="no_observer_result"; refs=[]
        if member is not None:
            if not isinstance(member,dict) or member.get("status") not in STATES:
                raise ValueError("invalid observer state")
            status=member["status"]; reason="observer_finding"
            refs = member.get("evidence",[])
            if not isinstance(refs,list) or not all(isinstance(p,str) for p in refs):
                raise ValueError("invalid observer evidence references")
            try:
                if not refs: raise ValueError("no evidence")
                for p in refs: pointed(doc,p)
            except ValueError:
                # An unsupported failure should also stay visible as reported but unmeasured.
                status="not_measured"; reason="no_linked_observation"; refs=[]
        out[name]={"status":status,"reason":reason,"evidence":refs}
    # Counters are optional and scope must be certified by the observer, not assumed from no log.
    counters={}
    for name in ("handoff_attempts","additional_attempts","owner_send_attempts","fresh_receiver_lookups"):
        c = doc.get('counts',{}).get(name) if doc else None
        if c is None:
            counters[name]=None; continue
        if not isinstance(c,dict) or c.get("bounded_by")!="complete_rehearsal":
            counters[name]=None; continue
        try: v = pointed(doc,c.get("evidence"))
        except ValueError: v=None
        counters[name]=v if type(v) is int and v>=0 else None
    disposition=None
    if doc and out['disposition']['status']=='pass':
        for ref in out['disposition']['evidence']:
            val=pointed(doc,ref)
            if type(val) is str and val in ("scoped_paper_record","unknown"):
                if disposition is not None and disposition!=val: raise ValueError("conflicting read results")
                disposition=val
    # An observer verdict is not substitute for a required counter/result. Check the display
    # cannot claim a passing stage whose measurement is absent or contradicts its definition.
    for stage, field, wanted in (("handoff_count","handoff_attempts",1), ("no_resend","additional_attempts",0),
                                  ("no_owner_delivery","owner_send_attempts",0)):
        if out[stage]["status"]=="pass":
            if counters[field] is None:
                out[stage].update(status="not_measured", reason="missing_bounded_count")
            elif counters[field]!=wanted:
                out[stage].update(status="fail", reason="count_conflicts_with_pass")
    if out["disposition"]["status"]=="pass" and disposition is None:
        out["disposition"].update(status="not_measured", reason="missing_typed_disposition")
    counts={s:sum(row['status']==s for row in out.values()) for s in sorted(STATES)}
    if counts['fail']: verdict="observed_failure"
    elif counts['not_measured']: verdict="incomplete_evidence"
    else: verdict="all_stages_reported_pass"
    return {"schema":"og.stitched-acceptance-receipt/v1","scope":SCOPE,
            "acceptance_contract_sha256":CONTRACT_PIN,"observer_capture_sha256":source_pin,
            "run_binding_sha256":doc["run_binding_sha256"] if doc else None,
            "stages":out,"counts":counters,"stages_total":len(STAGES),"stages_measured":counts["pass"]+counts["fail"],
            "by_status":counts,"overall":verdict,"disposition":disposition,
            "scope_limit":"Paper/observer result only. Unknown is not rejection or a positive recovery. No external delivery or settlement claim."}


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("observation",nargs="?",type=Path)
    p.add_argument("--sha256");a=p.parse_args()
    if sha(Path(__file__).with_name("CONTRACT.md").read_bytes())!=CONTRACT_PIN:p.error("contract bytes changed")
    if bool(a.observation)!=bool(a.sha256):p.error("supply observer capture and independently recorded capture digest together")
    try:
        if a.observation:
            raw=a.observation.read_bytes();pin=sha(raw)
            if a.sha256!=pin:raise ValueError("observer capture digest mismatch")
            receipt=normalize(json.loads(raw,object_pairs_hook=no_repeat),pin)
        else:receipt=normalize()
        print(json.dumps(receipt,indent=2,sort_keys=True))
    except (OSError,ValueError,TypeError) as e:p.error(str(e))
    return {"all_stages_reported_pass":0,"observed_failure":1,"incomplete_evidence":2}[receipt["overall"]]
if __name__=="__main__":raise SystemExit(main())
