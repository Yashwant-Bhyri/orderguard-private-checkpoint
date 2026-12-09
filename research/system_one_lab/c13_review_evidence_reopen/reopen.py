"""Read the historical C13 reasons and an explicitly staged paper evidence update; never mutate either ledger."""
import argparse,copy,json,sys
from hashlib import sha256
from pathlib import Path
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]; C13=HERE.parent/"c13_review_reason_history"
SRC=C13/"observed.json"; QUEUE=ROOT/"research/memory_architecture/w1_scoped_review_refresh/queue.json"
W=HERE/"paper_withdrawal.json"; EMPTY=HERE/"no_delivery.json"; OLD=C13/"quantity_receipt.json"
PINS={SRC:"9b3fbdb9b14a1270c1b11f8b381a505db632aac2e078e1c188a42b68bcb006a8",QUEUE:"ae3fd89124d50dbc2524d82b3ddbbc65cd5292c8a85af2613a6c3d650cded5f5",
      W:"450777329e8c193280f4a7cd182100f614329d1687b8d5a0ebf12e78e2b024ed",EMPTY:"e50e3d066a7c30b82b044776b26c0f8ee8a80824afdd4b820ecdcae0c109bf8c",
      OLD:"147a89437b365768158481de2a80bf12d43138becff2b5aae845fd1de9a59531"}
def sha(b):return sha256(b).hexdigest()
def obj_hash(o):return sha(json.dumps(o,sort_keys=True,separators=(',',':')).encode())
def pinned(path):
    raw=path.read_bytes()
    if sha(raw)!=PINS[path]:raise ValueError("fixture changed: "+path.name)
    return json.loads(raw)
def admit(event,hist,reason,receipt):
    """Only for an externally pinned local event envelope; no authenticated production issuer implied."""
    if not isinstance(event,dict):return False
    requirements={"schema":"og.synthetic.review-evidence-withdrawal/v1","source":"paper-evidence-custodian","sequence":4,"effect":"withdraw_for_review",
                  "scope":hist["scope"],"reason_id":reason,"target_receipt_sha256":receipt,"target_witness_sha256":hist["intake_witness_sha256"]}
    return all(type(event.get(k)) is type(v) and event[k]==v for k,v in requirements.items())
def view(mode):
    if mode not in ("baseline","withdrawn","missing"): raise ValueError("bad fixture mode")
    hist=pinned(SRC); unrelated=pinned(QUEUE)["after"]["OGT-02"]
    q0=hist["review_questions"]["requested_quantity"]; a0=hist["review_questions"]["actor_authority"]
    if q0["state"]!="answered_in_this_review" or q0["receipt_sha256"]!=PINS[OLD] or a0["state"]!="open":raise ValueError("different C13 history")
    image={"quantity":dict(q0),"authority":dict(a0),"unrelated_ticket":copy.deepcopy(unrelated)}
    initial_hash=obj_hash(image["unrelated_ticket"]); ledger=list(hist["history"])
    evidence_status="supported_at_stage_3";event=None
    if mode=="withdrawn":
        event=pinned(W)
        if not admit(event,hist,"requested_quantity",q0["receipt_sha256"]):raise ValueError("withdrawal not matched")
        # Source may remain physically archived after the issuer withdraws it. Presence doesn't reinstate it.
        archive=pinned(OLD)
        if archive["witness_json_sha256"]!=event["target_witness_sha256"]:raise ValueError("prior evidence link changed")
        evidence_status="explicitly_withdrawn_for_this_review"
        image["quantity"]={"state":"reopened","active_finding":None,
                           "next_step":"Review desk: obtain a fresh scoped confirmation of the recorded quantity before reusing that answer."}
        ledger.append({"stage":4,"change":"reopened_only_requested_quantity","reason_id":"requested_quantity","source_sha256":PINS[W],"target_receipt_sha256":PINS[OLD]})
    if mode=="missing":
        delivery=pinned(EMPTY)
        if delivery!={"schema":"og.stage-intake/v1","stage":4,"receipt_refs":[],"events":[]}:raise ValueError("not a no-delivery input")
        # The historical readback remains; this branch cannot read current evidence outside its closed delivery.
        evidence_status="current_evidence_unavailable_not_withdrawn"
        image["quantity"]={"state":"historically_answered_current_support_unavailable","active_finding":None,
                           "next_step":"Review desk: retrieve the existing receipt, or ask the custodian for its status. Do not infer a withdrawal."}
        ledger.append({"stage":4,"change":"current_evidence_unavailable_no_withdrawal_seen","reason_id":"requested_quantity","intake_sha256":PINS[EMPTY]})
    if image["authority"]!=a0 or obj_hash(image["unrelated_ticket"])!=initial_hash:raise ValueError("unrelated state changed")
    return {"schema":"og.paper.c13-evidence-reopen/v1","mode":mode,"scope":hist["scope"],"knowledge_stage":3 if mode=="baseline" else 4,
            "historical_resolution":{"stage":3,"raw_source_sha256":PINS[SRC],"reason":q0},"reason_history":ledger,
            "active_quantity_question":image["quantity"],"quantity_evidence_status":evidence_status,
            "independent_authority_question":image["authority"],"authority_question_reassessed":False,
            "unrelated_case":{"id":"OGT-02","scope":unrelated["operative"]["scope"],"reassessed":False,
                "before_record_sha256":initial_hash,"after_record_sha256":obj_hash(image["unrelated_ticket"]),"as_of_its_own_cut":unrelated["last_supported_as_known"],
                "recommendation":unrelated["operative"]["recommendation"]},
            "native_held_state_as_last_observed":hist["native_order_state"],"new_native_state_read":False,
            "quantity_or_execution_changed":"not_inferred","cash_or_order_permission":"not_conferred","reservation_change":"not_performed_or_inferred","action":"none"}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--case",choices=("baseline","withdrawn","missing","contrast"),required=True);a=p.parse_args()
    print(json.dumps({"views":[view(x) for x in (("withdrawn","missing") if a.case=="contrast" else [a.case])]},indent=2,sort_keys=True))
