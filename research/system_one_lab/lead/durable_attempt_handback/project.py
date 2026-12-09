"""Display pinned native restart reads. No transport, database, observer, or provider imports."""
import argparse
import hashlib
import json
from pathlib import Path
import re
import sys

D = Path(__file__).resolve().parent
SRC = D.parents[2]/"order_engine/paper_caller_anchor_v1/readbacks"
sys.path.insert(0,str(D.parent/"authority_math_adapter"))
from checked_view import combine, receipt_digest

FILES = {
    "anchored": ("anchored.json","8f8da07bbeca57a167aac107c17df913ed0d178914bceeefde4663cb73e22d45"),
    "anchored-local-unavailable": ("anchored-native-unavailable.json","8919726180c28814b7ee88ac260ed4075d5cd3b016a147ffc9c58fce8757114d"),
    "unknown": ("unknown.json","f0b8f735ee4ea11b1d35a0b38651057f3c4baf6596787e747b3cf1477016c9e7"),
}
BASE = {"schema":"og.operator.durable-paper-intent/v1","original_ack":None,"venue_outcome":None,
        "remaining_working_units":None,"cash_available":None,"permission":False,"may_resend":False,
        "operator_reads_made_against_store_or_venue":0,"captures_or_submissions_made":0}
def sha(b):return hashlib.sha256(b).hexdigest()
def require(x):
    if not x: raise ValueError("unadmitted")
def no_view(code):
    return {**BASE,"status":"unavailable","reason":code,"caller_intent":None,"local_paper_record":None,
            "next":"No eligible original can be identified from this read. Do not retry or infer non-submission."}
def read(which, *, expected_book=None, expected_original=None):
    try:data=(SRC/FILES[which][0]).read_bytes()
    except (OSError,KeyError):return no_view("pinned_source_unavailable")
    return view(which,data,expected_book=expected_book,expected_original=expected_original)
def view(which, raw, *, expected_book=None, expected_original=None):
    try:
        require(type(raw) is bytes and len(raw)<16384 and sha(raw)==FILES[which][1]); digest=sha(raw)
        r=json.loads(raw); c=r["caller"]
        require(r["schema"]=="og.paper-caller-restart-read/1" and r["may_resend"] is False and
                c["retry_authorized"] is False and all(r[k] is None for k in ("original_ack","venue_outcome","remaining_working_units")) and
                c["original_delivery"] is None and c["venue_outcome"] is None)
        if which=="unknown":
            require(c["status"]=="unresolved" and c["anchor"] is None and c["anchor_sha256"] is None and
                    r["local_record"] is None and r["source_read"]=="not_attempted" and type(r["native_read_count"]) is int and r["native_read_count"]==0)
            if expected_book is not None or expected_original is not None:
                return no_view("requested_identity_not_proven_by_negative_receipt")
            values={"eligible_original_from_this_read":False,"reader_lookups_reported":0}
            fact={"subject":"pinned negative restart read","scope":"this captured read only; no caller identity in its body",
                  "known_at":"this enrolled recovery observation","effective_at":"no economic time asserted","unit":"local read",
                  "source_kind":r["schema"],"status":"observed","evidence_receipts":[digest],
                  "claim_limit":"This read found no enrolled original. It does not prove that no attempt or submission ever existed.",
                  "values":values}
            return {**BASE,"status":"no_eligible_original_from_this_read","caller_intent":None,"local_paper_record":None,
                    "source_receipt_sha256":digest,"reason":c["reason"],"reader_lookups_reported":0,
                    "next":"No eligible original was identified by this read. Recover the separately retained caller enrollment; do not retry or choose another key.",
                    "checked_vs_advisory":combine(fact,expected_fact_sha256=receipt_digest(fact))}
        anchor=c["anchor"]; e=anchor["enrollment"]; act=anchor["action"]; local=r["local_record"]
        require(which in ("anchored","anchored-local-unavailable") and c["status"]=="original_anchor_observed" and
                sha(json.dumps(anchor,ensure_ascii=True,sort_keys=True,separators=(",",":")).encode())==c["anchor_sha256"] and
                anchor["phase"]=="original_outcome_unconfirmed" and re.fullmatch("[a-f0-9]{64}",e["sdk_material_sha256"]))
        require(c["anchor_sha256"]=="4aaa848a4df1ef62e1c4b3fa022f44ead9a44cad17eafe699168128513c2fc23")
        if which=="anchored-local-unavailable":
            require(r["native_read_count"] is None and r["source_read"]=="native_evidence_unavailable" and local is None)
        else:
            require(type(r["native_read_count"]) is int and r["native_read_count"]==1 and
                    r["source_read"]=="matching_paper_record_at_pinned_cut" and local["caused_by_this_capture"]=="not_established" and local["native_status"]=="held")
        if ((expected_book is not None and expected_book!=e["book"]) or
                (expected_original is not None and expected_original!=e["client_order_id"])):
            return no_view("requested_identity_not_bound")
        fact={"subject":e["client_order_id"],"scope":"/".join([e["caller_id"],e["tenant"],e["book"],e["receiver_epoch"]]),
              "known_at":"this enrolled recovery observation","effective_at":"the recorded paper cut; no venue clock asserted",
              "unit":"durable caller intent / local paper observation","source_kind":r["schema"],"status":"observed",
              "evidence_receipts":[digest,c["anchor_sha256"]]+([local["physical_sha256"]] if local is not None else []),
              "claim_limit":"Caller intent and pinned paper snapshot are distinct evidence. The rehearsal had no transport. Neither proves an ACK, venue state or a causal link.",
              "values":{"eligible_original_from_this_read":True,"reader_lookups_reported":r["native_read_count"],"native_paper_status":local["native_status"] if local is not None else None}}
        if local is None:
            fact["effective_at"]="caller slot at recovery read; receiver cut not observed"
            fact["claim_limit"]="Only the durable caller intent was established. The separate native source read was unavailable and its number of attempts is not known."
        return {**BASE,"status":"bound_original_with_separate_paper_observation" if local is not None else "bound_original_receiver_evidence_unavailable","source_receipt_sha256":digest,
                "caller_intent":{"client_order_id":e["client_order_id"],"caller":e["caller_id"],"book":e["book"],"tenant":e["tenant"],
                                "receiver_epoch":e["receiver_epoch"],"intent_instance":e["intent_instance"],"store_incarnation":e["store_incarnation"],
                                "sdk_material_sha256":e["sdk_material_sha256"],"proposed":act,"capture_only":True},
                "local_paper_record":{"status_at_cut":local["native_status"],"source_sha256":local["physical_sha256"],
                                      "cut":local["current_native_head"],"caused_by_this_capture":"not_established"} if local is not None else None,
                "reader_lookups_reported":r["native_read_count"],"checked_vs_advisory":combine(fact,expected_fact_sha256=receipt_digest(fact)),
                "next":"The original intent survives. The separate receiver record is unavailable; its disposition is unknown. Require a separately verified read of that original, not a resend." if local is None else "The original is identified and the local paper snapshot has already been checked. If delivery evidence is needed, inspect only that original through a separately verified read-only path. Do not retry or report a venue outcome."}
    except (TypeError, ValueError, KeyError, AttributeError):return no_view("unadmitted_or_contradictory_read")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("which",choices=FILES)
    p.add_argument("--expected-book");p.add_argument("--expected-original")
    print(json.dumps(read(**vars(p.parse_args())),sort_keys=True,indent=2))
