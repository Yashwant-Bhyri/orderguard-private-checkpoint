"""Read the frozen C13 native-paper case; do not rerun a simulated proposal."""
from pathlib import Path
import hashlib,json,sys
D=Path(__file__).resolve().parent/"observed"
def hash_bytes(b):return hashlib.sha256(b).hexdigest()
raw=(D/"capture.json").read_bytes()
if hash_bytes(raw)!="c458dec051f99091420a86df51baf9d6dcd631735e62e53128bb303e1dd4b729":raise SystemExit("Capture unavailable: custody pin mismatch.")
x=json.loads(raw)
for k,h in x["physical"].items():
    if hash_bytes((D/k).read_bytes())!=h:raise SystemExit("Capture unavailable: one native cut changed.")
p=x["phase1"]["reviewPacket"];s=x["phase2"]["steps"]
view={"original_review_terms":{"units":p["quantity"],"notional_usd":p["notionalUsd"],"review_threshold_usd":p["reviewAboveUsd"]},
      "old_challenge_after_process_restart":s["old_challenge_after_restart"]["decisionOrError"]["reason"],
      "other_held_request":s["wrong_same_book_order"]["decisionOrError"]["error"],"other_receiver":s["wrong_physical_scope_same_order_id"]["decisionOrError"]["error"],
      "exact_new_challenge":s["owner_released_exact"]["decisionOrError"],"same_approval_replay_is_new_effect":s["repeat_original"]["decisionOrError"]["ledgerEffect"],
      "sibling":{"issuer_unavailable_or_inactive_return":s["issuer_inactive_at_release"]["decisionOrError"]["reason"],"state_immediately_after":s["issuer_inactive_at_release"]["nativeOrderStates"][1]["status"],
                 "current_state":s["prior_revision_approval"]["nativeOrderStates"][1]["status"],"cause":"signed_policy_activation","prior_revision_approval":s["prior_revision_approval"]["decisionOrError"]["reason"]},
      "independent_book_own_approval":s["independent_B_exact_owner"]["decisionOrError"],"supervisory_evidence_case_closed":None,"venue_result":None,"owner_delivery":None}
if "--json" in sys.argv:print(json.dumps(view,indent=2,sort_keys=True))
else:
    print(f"A: {p['quantity']} units at the fixed USD {p['heldPriceUsd']} paper price were already held. The old challenge did not survive restart. A fresh, exact owner approval recorded one local fill; replay added none.")
    print("The owner's proof did not transfer to the sibling or to the same order ID on another receiver. The sibling stayed held after an issuer decline; a later signed policy change cancelled it. Its stale approval recorded no fill.")
    print("B stayed usable: its own correctly scoped owner approval succeeded. No supervisory evidence case was closed, no owner notice was delivered, and no venue was contacted.")
