"""Read-only, synthetic two-question review on a genuine frozen local HELD row."""
from pathlib import Path
from hashlib import sha256
import argparse, json, sys

HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/"python"))
from orderguard_review.requests import NOTE, order_dict
from orderguard_review.schemas import TriageRequest
from orderguard_review.triage import triage
from orderguard_review.advice import apply_advice

W=ROOT/"research/order_engine/independent_acceptance_v1"
SCOPE=ROOT/"research/memory_architecture/w1_paper_order_lifecycle/fixture/tape/scope.json"
WIT=W/"NATIVE_WITNESS_AFTER.json"
RECEIPT=HERE/"quantity_receipt.json"
PINS={
    WIT:"3e24d729bcf4b1cb8bf4bd478588aff0b3decb291ad568e421aa3a9f12380b92",
    SCOPE:"b19328a22bb166f57155ee89716a87c3a2462446016c134c56d0e777428729ba",
    RECEIPT:"147a89437b365768158481de2a80bf12d43138becff2b5aae845fd1de9a59531",
    W/"witness.py":"bc7b0c86e77bcb7f64459bde639ad80200c35f5fa55a180c8fd713ea0c9019a0",
}
def pinned(p):
    raw=p.read_bytes()
    if sha256(raw).hexdigest()!=PINS[p]: raise ValueError("source no longer matches known pin: "+p.name)
    return raw

class PaperOpinion:
    """Predeclared advisories, not model responses or measured probabilities."""
    def __init__(self,p): self.p=p
    def ask(self,state,questions):
        return {"compromised":{"noul":self.p},"pattern":{"choice":"looks_honest"},"urgency":{"score":0}}

def intake():
    stored=json.loads(pinned(WIT))
    ns={"__file__":str(W/"witness.py"),"__name__":"_c13_readonly_witness"}
    exec(compile(pinned(W/"witness.py"),str(W/"witness.py"),"exec"),ns)
    snap=ns["snapshot"]()
    if snap!=stored: raise ValueError("native paper witness changed")
    scoped=json.loads(pinned(SCOPE))
    if scoped["snapshot_sha256"]!=snap["sha256"]: raise ValueError("scope belongs to different witness")
    row,ev=snap["orders"][0],snap["events"][0]
    payload=json.loads(ev["payload"])
    if (len(snap["orders"])!=1 or len(snap["events"])!=1 or ev["order_id"]!=row["order_id"] or
        row["client_order_id"]!=payload["clientOrderId"] or ev["type"]!=row["status"] or row["status"]!="held"):
        raise ValueError("native proposal identity, local hold or event changed")
    key={k:scoped[k] for k in ("tenant","book","mandate_id")}|{"receiver_order_id":row["order_id"],"client_id":row["client_order_id"],
         "proposal_revision":row["action_hash"],"case_revision":"paper-review/1"}
    return key,row,payload,ev

def priority(payload,p):
    # Same validated request shape/mapping as triage_request. The wrapper doesn't expose
    # dependency injection; its underlying pure triage entrypoint does.
    req=TriageRequest.model_validate({"held_order":{"ticker":payload["symbol"],"side":payload["side"],"quantity":payload["quantity"],
                                                  "limit_price":payload["limitPrice"],"trusted_price":payload["trustedPrice"]}})
    t=triage(order_dict(req.held_order),None,decisions=PaperOpinion(p))
    return {"source":"fixed paper opinion; no model", "queue_priority_key":t["queue_rank_key"],"authority":t["advice"]["authority"],
            "opinion_suggestion":t["advice"]["suggested_action"],"tighten_only_result":apply_advice("hold",t["advice"])}
def receipt_status(receipt,scope,row,payload,ev):
    if not isinstance(receipt,dict) or receipt.get("schema")!="og.paper.hold-evidence/v1" or receipt.get("kind")!="local_quantity_witness":
        return "unsupported_input_not_evidence"
    if receipt.get("scope")!=scope: return "different_proposal_or_revision"
    if receipt.get("reason_id")!="requested_quantity": return "different_reason"
    if (receipt.get("witness_json_sha256")!=PINS[WIT] or type(receipt.get("quantity")) is not int or
        receipt["quantity"]!=row["quantity"] or receipt["quantity"]!=payload["quantity"] or
        (receipt.get("order_seq"),receipt.get("event_seq"))!=(row["seq"],ev["seq"])):
        return "quantity_receipt_not_reproduced"
    return "local_quantity_reproduced"

def history(stage):
    if stage not in (1,2,3): raise ValueError("unknown paper stage")
    scope,row,payload,ev=intake()
    recv=json.loads(pinned(RECEIPT))
    reasons={
        "requested_quantity":{"state":"open","question":"How many units were actually recorded on this exact native held proposal?",
                              "next_step":"Review desk: reconcile the local order row with its same-ID event."},
        "actor_authority":{"state":"open","question":"Was the requesting actor authorized for this proposal revision?",
                          "next_step":"Mandate reviewer: check a current actor-to-mandate delegation for this exact proposal. None is in this intake."}}
    hist=[{"stage":1,"event":"two desk review questions opened; not historical reasons for the native hold",
           "priority":priority(payload,.75),"open_questions":list(reasons)}]
    if stage>=2:
        hist.append({"stage":2,"event":"separate synthetic advisory triage now ranks this case less urgently",
                     "priority":priority(payload,.05),"open_questions":list(reasons)})
    if stage>=3:
        decision=receipt_status(recv,scope,row,payload,ev)
        if decision!="local_quantity_reproduced": raise ValueError(decision)
        reasons["requested_quantity"].update(state="answered_in_this_review",next_step=None,finding=f"Local record and event agree on {row['quantity']} units.",
                                            receipt_sha256=PINS[RECEIPT])
        hist.append({"stage":3,"event":"matched receipt answered only requested_quantity","result":decision,"open_questions":["actor_authority"]})
    return {"schema":"og.paper.review-reason-history/v1","scope":scope,"paper_stage":stage,"source_note":"Native HELD fact, separate staged desk questions; no native hold-cause attribution.",
            "intake_witness_sha256":PINS[WIT],"native_scope_sha256":PINS[SCOPE],"history":hist,"review_questions":reasons,
            "native_order_state":row["status"],"original_native_hold_cause":"not_in_witness","queue_advice_contract":NOTE,
            "hold_release":"no_release_path","cash_or_order_permission":"not_conferred","notifications_sent":False}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--stage",type=int,required=True,choices=(1,2,3),help="paper knowledge stage; no clock or background service")
    print(json.dumps(history(p.parse_args().stage),indent=2))
