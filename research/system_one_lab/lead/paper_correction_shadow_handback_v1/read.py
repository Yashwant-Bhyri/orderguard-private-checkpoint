"""Render a scoped paper occurrence as it was known; no event, account or dispatch updates."""
from __future__ import annotations
import importlib.util
import argparse
import hashlib
import json
from pathlib import Path

D=Path(__file__).resolve().parent
OLD=D.parent/"paper_original_effect_handback_v1"
OLD_READ_PIN="e60fcfae9c0fca5afa530730852b53edf02ace91d941139ccc803e84e2f3a12c"
OLD_MANIFEST_PIN="28a6cc15c4c20af708d9f797957eb871aa92d14f01b9892de8ed87f444934dc3"
OLD_SCOPE="isolated-tenant/paper-book"
OLD_ORIGINAL="paper-sim-original"
OLD_HEAD="fd194eb76abf443ce154879cdc5f0e2d8c20df1cfb32f54431005187e33a7256"
SCHEMA="og.operator.paper-execution-shadow-history/1"

def require(v):
    if not v:raise ValueError("unadmitted")

def pin(path, expected, limit=128*1024):
    with path.open("rb") as f:b=f.read(limit+1)
    require(len(b)<=limit and hashlib.sha256(b).hexdigest()==expected)
    return b

def blank():
    return {"schema":SCHEMA,"status":"not_established","original_at_cut":None,"replacement_at_cut":None,
            "explanation":"The requested source does not establish an original and later replacement for this order.",
            "updated_order_total":None,"position":None,"buying_power":None,"reservation_change":None,
            "cash_change":None,"venue_state":None,"owner_delivery":None,"action":"none"}

def old_control():
    p=pin(OLD/"MANIFEST.sha256",OLD_MANIFEST_PIN).decode().splitlines()
    require(OLD_READ_PIN+"  direct-original.json" in p)
    doc=json.loads(pin(OLD/"direct-original.json",OLD_READ_PIN))
    orig=doc["paper_original"];src=doc["read_evidence"]
    require(doc["status"]=="verified_original_paper_occurrence" and doc["replacement"] is None and
            doc["corrected_or_cumulative_units"] is None and doc["action"]=="none" and
            src["original"]==OLD_ORIGINAL and src["scope"]==OLD_SCOPE and
            src["exact_journal_cut"]["hash"]==OLD_HEAD and orig["record_kind"]=="original" and
            orig["occurrence_revision"]==1)
    result=blank()
    result.update(status="historical_original_without_a_verified_later_replacement",
        original_at_cut={"source":"legacy isolated paper source; not joined to another campaign",
                         "scope":src["scope"],"source_generation":src["ledger_incarnation"],"cut":src["exact_journal_cut"],
                         "named_order":src["original"],"native_order_id":src["native_order_id"],
                         "publisher_sha256":orig["source_key_sha256"],"occurrence_id":orig["local_occurrence_id"],
                         "source_event_hash":orig["local_event_hash"],"source_event_seq":orig["local_event_seq"],
                         "original_units":orig["units_of_this_occurrence"],"symbol":orig["symbol"],"price_usd_per_unit":orig["price_usd_per_unit"]},
        explanation=f"At local journal cut {src['exact_journal_cut']['seq']}, the earlier paper source identified its original execution of {orig['units_of_this_occurrence']} {orig['symbol']} at ${orig['price_usd_per_unit']} per unit. This record establishes no subsequent replacement. A different paper run cannot change what this source showed.")
    return result

def read(selector,expected_scope=None,expected_original=None,expected_cut=None):
    if selector.startswith("shadow-"):
        try:
            spec=importlib.util.spec_from_file_location("og_shadow_handback_captured",D/"captured_shadow.py")
            c=importlib.util.module_from_spec(spec);spec.loader.exec_module(c)
            return c.project(selector[7:],expected_scope,expected_original,expected_cut,blank)
        except (OSError,ValueError,TypeError,KeyError,IndexError,ImportError):return blank()
    if selector!="prior-original-only":return blank()
    if ((expected_scope is not None and expected_scope!=OLD_SCOPE) or
        (expected_original is not None and expected_original!=OLD_ORIGINAL) or
        (expected_cut is not None and expected_cut!=OLD_HEAD)):
        return blank()
    try:return old_control()
    except (ValueError,KeyError,IndexError,OSError,TypeError):return blank()

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("selector");p.add_argument("--expected-scope");p.add_argument("--expected-original");p.add_argument("--expected-cut")
    print(json.dumps(read(**vars(p.parse_args())),indent=2,sort_keys=True))
