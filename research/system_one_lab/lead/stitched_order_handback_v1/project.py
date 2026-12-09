"""One optional downstream read of core's enrolled stitched paper SDK journey."""
import argparse
import importlib.util
import json
from pathlib import Path
_spec=importlib.util.spec_from_file_location("orderguard_stitched_handback_ingress",Path(__file__).with_name("ingress.py"))
_mod=importlib.util.module_from_spec(_spec);_spec.loader.exec_module(_mod)
SOURCE, admitted, bound_paper_hold, caller_intent, checked, gap, req, sha, unique=(
    getattr(_mod,k) for k in ("SOURCE","admitted","bound_paper_hold","caller_intent","checked","gap","req","sha","unique"))

SEND_SHA="301a89e8246c39746ef1393f12dbbb27af2c661ac48036e43589a56e9d49ea9e"
PINS={"held":"a462da54341672f11533d47673a872376a82f2de20bf18ea6d4c10d2de8ee19a",
      "unknown":"79a2287530b442a24001ec8dbaeb365bb30f5b7106cd121a265038a1625312d3"}


def read_case(branch, *, expected_book=None, expected_original=None):
    if branch not in PINS:return gap("unsupported_recovery_read")
    try:
        s=(SOURCE/"send.json").read_bytes(); r=(SOURCE/(branch+".json")).read_bytes()
    except OSError:return gap("enrolled_source_not_available")
    return project(branch,s,r,expected_book=expected_book,expected_original=expected_original)


def project(branch,sb,rb, *, expected_book=None, expected_original=None):
    try:
        r=admitted(rb,PINS[branch]); i=caller_intent(r)
        if ((expected_original is not None and expected_original!=i["client_order_id"]) or
            (expected_book is not None and expected_book!=i["book"])):
            return gap("original_or_scope_not_matched")
        req(type(sb) is bytes and len(sb)<=4096 and sha(sb)==SEND_SHA)
        s=json.loads(sb.decode("utf-8"),object_pairs_hook=unique)
        req(s["schema"]=="og.stitched-paper-send/1" and s["sdk_outcome_type"]=="OutcomeUnconfirmed" and
            s["caller_capture"]=="new_anchor_committed" and s["may_resend"] is False and s["returned_order_receipt"] is None and
            type(s["mock_transport_handoffs"]) is int and s["mock_transport_handoffs"]==1 and
            type(s["real_network_calls"]) is int and s["real_network_calls"]==0 and
            s["transport_kind"]=="injected_HTTPX_MockTransport_to_local_native_ReceiverCore_stdin" and
            s["native_fault_observed"]==["native_after_commit_before_reply"])
        # Match *this* send's identity and material. An identical order written in a
        # different test would have the same economic fingerprint but a different instance.
        req(all(s[x]==i[y] for x,y in [
            ("original_client_order_id","client_order_id"),("sdk_request_fingerprint","sdk_material_sha256"),
            ("intent_instance","intent_instance"),("caller_store_incarnation","store_incarnation"),("receiver_epoch","receiver_epoch")]))
        report=r["report_check"]; ev=report["evidence"]
        req(report["promises_recorded"]==[] and ev["scope"]=="reported_paper_order_state_only")
        if branch=="held":
            local=bound_paper_hold(r,i);status="same_paper_receiver_held"
            req(ev["coverage"]=="all_decided_in_scope" and ev["sentence_counts"]["supported"]==1 and
                len(report["order_state_checks"])==1)
            sent=report["order_state_checks"][0];req(sent["status"]=="supported" and sent["order_ids"]==[local["local_order_id"]] and
                sent["untrusted"]["sentence"]==r["owner_draft"] and sent["observed_states"]==["held"])
            note=("The same paper receiver showed this request HELD at its pinned cut. The caller received no order receipt. "
                  "The paper reserve is not a fill, released cash, or a venue outcome. Do not resend.")
        else:
            req(r["receiver"] is None and r["closure"] is None and r["material_observation"] is None and
                ev["coverage"]=="none_decided" and ev["sentence_counts"]["supported"]==0 and report["order_state_checks"]==[])
            local=None;status="original_known_paper_disposition_unavailable"
            note=("The caller recorded this original and made one local fixture handoff. At this read the paper receiver's disposition "
                  "was unavailable. Neither success nor rejection was established. If a disposition is needed, inspect only the same enrolled original; do not resend.")
        values={"original_enrolled":True,"local_transport_handoffs":1,"original_order_receipt_in_this_sdk_return":False,
                "local_status_at_cut":local["status_at_cut"] if local else None,"paper_reservation_cents":local["reservation_in_usd_cents"] if local else None,
                "supported_draft_sentences":ev["sentence_counts"]["supported"]}
        fact=checked(i["client_order_id"],"/".join([i["caller_id"],i["tenant"],i["book"],i["receiver_epoch"]]),
                     [PINS[branch],SEND_SHA],values,note,"this separately enrolled paper sender and recovery read")
        return {"schema":"og.operator.stitched-paper-read/v1","status":status,"operator_note":note,"caller_intent":i,
                "sdk_handback":{"result":s["sdk_outcome_type"],"recorded_before_local_handoff":True,"local_fixture_handoffs":1,
                                "real_network_calls":0,"original_order_receipt_in_this_return":False,"source_sha256":SEND_SHA},
                "local_receiver":local,"recovery_source_sha256":PINS[branch],
                "unsent_draft_check":{"draft":r["owner_draft"],"state_coverage":ev["coverage"],"draft_only":True,
                                      "supported_local_order_sentences":ev["sentence_counts"]["supported"]},
                "original_ack":None,"venue_outcome":None,"remaining_working_units":None,"owner_delivery":None,
                "permission":False,"may_resend":False,"performed_lookup":False,"checked_vs_advisory":fact}
    except (OSError,KeyError,IndexError,ValueError,TypeError,AttributeError):return gap("not_a_matched_enrolled_join")


def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("branch",choices=PINS);p.add_argument("--expected-book");p.add_argument("--expected-original")
    print(json.dumps(read_case(**vars(p.parse_args())),sort_keys=True,indent=2))
if __name__=="__main__": main()
