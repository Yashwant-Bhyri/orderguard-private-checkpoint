"""Check typed paper observations only; this module cannot open a DB, send an order, or issue authority."""
from __future__ import annotations
import argparse
import hashlib
import json
import re
from pathlib import Path

CASES=("rollback","concurrent_duplicate","stale_epoch","separate_owner")
SPEC_SHA="2e8a8f6a0490c5b594b1d203b19777a26e10aba7f0def17e8f7bdded594e8cec"
HEX=re.compile(r"[0-9a-f]{64}\Z")
def pin(v):return isinstance(v,str) and HEX.fullmatch(v) is not None
def nonneg(v):return type(v) is int and v>=0
def result(s,r):return {"status":s,"reason":r}
def shape(scope):
    return (isinstance(scope,dict) and all(pin(scope.get(k)) for k in ("pool_binding","mandate_binding","owner_binding"))
            and all(nonneg(scope.get(k)) for k in ("orders","parent_cents","child_cents")))
def same(a,b):return all(a[k]==b[k] for k in ("pool_binding","mandate_binding","owner_binding"))
def delta(a,b):return tuple(b[k]-a[k] for k in ("orders","parent_cents","child_cents"))
def one(case, r):
    if not isinstance(r,dict) or not pin(r.get("source_capture_sha256")) or r.get("fresh_scoped_reads") is not True:
        return result("not_measured","no_scoped_native_observation")
    a=r.get("before");b=r.get("after")
    if not shape(a) or not shape(b) or not same(a,b):
        return result("not_measured","unbound_before_and_after")
    d=delta(a,b)
    if case=="rollback":
        if not (r.get("parent_gate_passed") is True and r.get("fault_boundary")=="after_order_insert_before_sqlite_commit"
                and r.get("observed_exception")=="injected_insertion_audit_failure"
                and r.get("parent_effect_inside_observed_transaction") is True):
            return result("not_measured","precommit_failure_or_parent_effect_not_witnessed")
        ok=d==(0,0,0)
    elif case=="concurrent_duplicate":
        c=r.get("native_connection_bindings")
        if not (isinstance(c,list) and len(c)==2 and all(pin(x) for x in c) and c[0]!=c[1]
                and r.get("both_ready_before_release") is True and r.get("same_original_and_material") is True
                and nonneg(r.get("demand_cents")) and r["demand_cents"]>0):
            return result("not_measured","cannot_distinguish_duplicate_race_from_serial_replay")
        replies=r.get("native_returns")
        if not isinstance(replies,list) or len(replies)!=2 or not all(isinstance(v,dict) and isinstance(v.get("kind"),str) for v in replies):
            return result("not_measured","unobserved_return")
        ok=(sorted(v["kind"] for v in replies)==["inserted","replay"] and pin(replies[0].get("order_binding"))
            and replies[0]["order_binding"]==replies[1].get("order_binding")
            and d==(1,r["demand_cents"],r["demand_cents"]))
    elif case=="stale_epoch":
        if not (pin(r.get("supplied_epoch_binding")) and pin(r.get("enrolled_epoch_binding"))
                and r["supplied_epoch_binding"]!=r["enrolled_epoch_binding"] and r.get("new_original") is True
                and isinstance(r.get("native_return"),str)):
            return result("not_measured","stale_authority_or_exact_original_not_witnessed")
        ok=(d==(0,0,0) and r["native_return"]=="stale_parent_epoch")
    else:
        p=r.get("other_before");q=r.get("other_after")
        if not (shape(p) and shape(q) and same(p,q) and p["owner_binding"]!=a["owner_binding"]
                and p["pool_binding"]!=a["pool_binding"] and r.get("new_original") is True and
                r.get("authority_current") is True and nonneg(r.get("demand_cents")) and r["demand_cents"]>0
                and isinstance(r.get("native_return"),str)):
            return result("not_measured","different_active_owner_or_cuts_not_bound")
        ok=(r["native_return"]=="inserted" and delta(p,q)==(0,0,0) and d==(1,r["demand_cents"],r["demand_cents"]))
    return result("pass" if ok else "fail","matches_scoped_expectation" if ok else "native_observation_conflicts")

def assess(doc):
    if doc is not None and (not isinstance(doc,dict) or doc.get("schema")!="og.paper-pool-failure-observations/1"
                             or doc.get("expectations_sha256")!=SPEC_SHA or not isinstance(doc.get("cases"),dict)
                             or set(doc["cases"])-set(CASES)):
        raise ValueError("unsupported or changed observation contract")
    cases={}
    for c in CASES:
        row=doc["cases"].get(c) if doc else None
        if row is not None:
            observations=doc.get("source_observations",{})
            event=observations.get(c) if isinstance(observations,dict) else None
            if not isinstance(row,dict) or not isinstance(event,dict) or row.get("source_capture_sha256")!=hashlib.sha256(
                    json.dumps(event,sort_keys=True,separators=(",",":")).encode()).hexdigest():
                cases[c]=result("not_measured","source_observation_absent_or_digest_mismatch");continue
        cases[c]=one(c,row)
    counts={s:sum(x['status']==s for x in cases.values()) for s in ('pass','fail','not_measured')}
    return {'schema':'og.paper-pool-failure-matrix/1','expectations_sha256':SPEC_SHA,'cases':cases,
            'by_status':counts,'measured_out_of_four':counts['pass']+counts['fail'],
            'source_limit':'evaluates submitted scoped observations; operator must independently enroll evidence; not a model or exchange result'}
def unique(pairs):
    obj={}
    for k,v in pairs:
        if k in obj:raise ValueError('duplicate JSON field')
        obj[k]=v
    return obj
def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('observation',nargs='?',type=Path);p.add_argument('--sha256');a=p.parse_args()
    if bool(a.observation)!=bool(a.sha256):p.error("supply independent capture digest with the file")
    if hashlib.sha256(Path(__file__).with_name("EXPECTATIONS.md").read_bytes()).hexdigest()!=SPEC_SHA:p.error("expectation bytes changed")
    try:
        if a.observation:
            raw=a.observation.read_bytes()
            if hashlib.sha256(raw).hexdigest()!=a.sha256:raise ValueError("capture digest mismatch")
            doc=json.loads(raw,object_pairs_hook=unique)
        else:doc=None
        out=assess(doc);out['observation_sha256']=a.sha256
        print(json.dumps(out,indent=2,sort_keys=True))
    except (ValueError,OSError,TypeError) as e:p.error(str(e))
    return 1 if out['by_status']['fail'] else 2 if out['by_status']['not_measured'] else 0
if __name__=='__main__':raise SystemExit(main())
