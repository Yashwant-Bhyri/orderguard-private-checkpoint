"""Unsent owner-facing report; reads only fixed native revocation outputs. No live gate, model or order action."""
import argparse,importlib.util,json
from pathlib import Path
D=Path(__file__).resolve().parent
spec=importlib.util.spec_from_file_location("og_revocation_owner_presentation",D/"presentation.py")
P=importlib.util.module_from_spec(spec);spec.loader.exec_module(P)
SRC=D.parents[2]/"order_engine/paper_revocation_race_v1"
FILE={"observed":("race/review.json","47f7b225f670565bd8e8447f69645c5888cece767139ad8f2b869ec62eae7d4d"),
      "ledger-only":("race/ledger-only.json","d2b16f5ebfdd08b337979dbbfaf49d4ee9c6898405cd50a5a6b5391b3103b947"),
      "other":("other/review.json","853d9709eb6a79865ad13604254df716ec669d8e0b43b26b6b69dc82928a0d3c")}
PIN="07c6378165367b6cd0afd1bf3b579c9dd04a234b42cb2b2703b469c06509bb11"
def load(branch):
    path,digest=FILE[branch]; manifest=(SRC/"pins.txt").read_bytes()
    P.require(P.sha(manifest)==PIN and any(digest in l and path in l for l in manifest.decode().splitlines()))
    return P.parse_registered((SRC/"cases"/path).read_bytes(),digest),digest
def verify_base(r):
    s=r["scope"];c=r["at_cut"]
    P.require(r["schema"]=="og.paper-revocation-cut/1" and r["may_resend"] is False and
              r["venue_ack"] is None and r["owner_delivery"] is None and r["recorded_per_order_denial_in_native_ledger"] is False and
              c["receiver_epoch"]==s["receiver_epoch"] and c["mandate_id"]==s["mandate_id"] and
              c["chain_verified"] is True and c["closed_source_only"] is True and c["reservation_unit"]=="USD_cents")
    return s,c
def read(branch,*,expected_book=None,expected_original=None,operator_control=False):
    try:
        P.require(branch in ("observed","ledger-only"));r,pin=load(branch);s,c=verify_base(r)
        if (expected_book is not None and expected_book!=s["book"]) or (expected_original is not None and expected_original!=s["client_order_id"]):
            return P.unknown("requested_scope_or_original_mismatch")
        # Mandate-wide event and current per-ID totals; this is not a per-order denial event.
        P.require(c["revoked"] is True and c["orders_for_original"]==[] and c["orders_total"]==0 and
                  type(c["held_reserved_cents_for_original"]) is int and c["held_reserved_cents_for_original"]==0 and
                  len(c["events"])==1 and c["events"][0]["type"]=="revoked" and c["events"][0]["order_id"] is None and
                  c["events"][0]["hash"]==c["cut"]["hash"] and c["events"][0]["seq"]==c["cut"]["seq"])
        p=r["precheck"];hh=r["handoff"];qty=decision=early=None
        if branch=="observed":
            cc=hh["native_call"]; action=cc["input"];reply=cc["call_return"];sdk=hh["sdk_result"]
            P.require(all(p[k]==s[k] for k in ("client_order_id","mandate_id","receiver_epoch")) and
                      p["sdk_request_fingerprint"]==s["sdk_material_sha256"] and p["signature_checked"] is True and
                      p["decision"]=="allow" and p["current_commit_grant"] is False and p["revoked_on_precheck_read"] is False and
                      hh["source"]=="observed_local_call_return" and hh["sdk_received_native_reply"] is True and hh["sdk_type"]=="Reject" and
                      hh["venue_ack"] is None and s["client_order_id"]==sdk["idempotency_key"]==action["clientOrderId"] and
                      cc["parent_id"]==s["mandate_id"] and s["receiver_epoch"]=="native-policy:"+cc["ledger_id"] and
                      action["quantity"]==40 and action["side"]=="buy" and action["symbol"]=="SYN" and
                      cc["revoked_at_return"] is True and any(o.get("action")=="revoke" and o.get("applied") is True for o in cc["observations"]) and
                      reply["decision"]=="denied" and reply["ledgerEffect"] is False and reply["reason"]==sdk["reason"]=="mandate_revoked")
            qty=action["quantity"];decision="denied_at_commit";early="allowed_at_earlier_check_only"
        else:P.require(hh is None and p is None)
        note=P.owner_copy(quantity=qty,earlier=early is not None,known_decision=decision,snapshot=True,request_reserve_zero=True)
        values={"earlier_check":early,"observed_return":decision,"matching_local_order_count":0,"request_reserved_usd_cents_at_cut":0,
                "mandate_revoked_at_cut":True,"per_order_denial_in_ledger":False}
        comparison=None
        if operator_control:
            # This independent synthetic generation is not a source for the owner's facts.
            other,op=load("other");ss,oc=verify_base(other)
            P.require(ss["book"]!=s["book"] and ss["mandate_id"]!=s["mandate_id"] and ss["receiver_epoch"]!=s["receiver_epoch"] and
                      ss["intent_instance"]!=s["intent_instance"] and ss["store_incarnation"]!=s["store_incarnation"] and
                      oc["revoked"] is False and len(oc["orders_for_original"])==1 and oc["orders_for_original"][0]["status"]=="filled")
            comparison={"operator_only":True,"source_sha256":op,"finding":"A different enrolled paper scope recorded its own simulated fill in a separate generation.",
                        "does_not_establish":"Parallel health of another live account, unrestricted concurrency, venue fill, or authority."}
        return {"schema":"og.operator.revocation-handback/1","status":"bounded_paper_read","draft":note,"draft_sent":False,
                "earlier_check":early,"receiver_final_status":decision,"decision_source":"retained local SDK/receiver reply" if decision else None,
                "mandate_revoked_at_cut":True,"matching_order_count":0,"reservation_from_request":{"value":0,"unit":"USD_cents","at_cut":c["cut"]},
                "disjoint_operator_control":comparison,"permission":False,"may_resend":False,"venue_outcome":None,"available_cash":None,
                "owner_delivery":None,"side_effects":[],"source_sha256":pin,"caller_anchor_sha256":r["caller_anchor_sha256"],
                "checked_vs_advisory":P.checked(s["tenant"]+"/"+s["book"]+"/"+s["receiver_epoch"],s["client_order_id"],c["cut"]["hash"],[pin,c["physical_sha256"]],values,
                      ) }
    except (OSError,ValueError,TypeError,KeyError,IndexError,AttributeError):return P.unknown("source_not_enrolled_or_not_verified")
if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("branch",choices=("observed","ledger-only"))
    a.add_argument("--operator-control",action="store_true");a.add_argument("--expected-book");a.add_argument("--expected-original")
    print(json.dumps(read(**vars(a.parse_args())),sort_keys=True,indent=2))
