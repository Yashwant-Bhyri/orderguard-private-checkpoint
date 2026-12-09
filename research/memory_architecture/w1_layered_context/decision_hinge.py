"""Read-only evidence triage for one enrolled fixture constraint. Ask for the fact, not a policy change."""
import argparse,json,sys
from pathlib import Path
from graph import parse,sha,need
HERE=Path(__file__).resolve().parent
PINS={"c259c72e1e6c01":"50f4ef92588210a977dd3265f7434dfbaeca16672a914723c017ce95d993d633",
      "96d9a16a997400":"05a1f4b92c1939254b321f48b9620781713f99331b2c41a0497d0537621c200c"}
def disclosed(case,mask):
    # This loader is the test intervention. Solver below receives NO masked clause/value/ID/digest or world-arm identity.
    pin=PINS[case];raw=(HERE/"packets"/(case+"."+pin+".json")).read_bytes();need(sha(raw)==pin,"unverified_packet")
    d=parse(raw);need(d["status"]=="CONTEXT_READY" and d["execution_authority"] is False,"unverified_context")
    table={n["key"]:n for n in d["mandatory_nodes"]};moves=[n for k,n in table.items() if k.startswith("settled-decrease-")]
    q={"book":"HAVEN","valid_at":d["valid_at"],"known_cut":d["known_cut"],"opening":table["opening-units"]["value"],"debited":[n["value"] for n in moves],
       "switch_units":table["requested-switch-units"]["value"],"operative_floor":None,"incoming_qualifying_units":None,
       "known_sources":{"opening":table["span/opening-units"]["source"][0],"settlements":[table["span/"+n["key"]]["source"][0] for n in moves]}}
    if mask not in ("owner","both"):
        q["operative_floor"]=table["minimum-units"]["value"];q["known_sources"]["owner_floor"]=table["span/minimum-units"]["source"][0]
    if mask not in ("issuer","both"):
        literal=table["span/access-terms"]["literal"]
        need(literal=="its prospectus commits only to twenty business days","unrecognized_term_do_not_infer_eligibility")
        q["incoming_qualifying_units"]=0;q["known_sources"]["issuer"]=table["span/access-terms"]["source"][0]
    return q
def solve(q):
    prev=q["opening"]-sum(q["debited"]);n=q["switch_units"];worst=prev-n;best=prev
    floor=q["operative_floor"];eligible=q["incoming_qualifying_units"]
    low=worst if eligible is None else worst+eligible;high=best if eligible is None else low
    o={"schema":"og.decision-hinge/1","limited_to":"three-business-day redeemable-unit floor, enrolled whole-principal-unit switch",
       "review_only":True,"execution_permission":False,"new_effect":False,"known_sources":q["known_sources"],"cut":{"valid":q["valid_at"],"known":q["known_cut"]},
       "book":q["book"],"pre_switch_units":prev,"outgoing_eligible_units":n,"post_switch_eligible_range":[low,high],"operative_floor":floor,
       "asks_for_policy_change":False,"next_evidence_request":None,"conditional_followup":None}
    if floor is None:
        o["status"]="ASK_FOR_GOVERNING_CLAUSE"
        o["next_evidence_request"]="Supply the owner-issued HAVEN clause actually in force at this review cutoff: what minimum had to remain redeemable within three business days? A desk characterization or proposed new limit is not that clause."
        o["thresholds"]={"floor_at_most_definitely_meets":low,"floor_above_definitely_breaches":high}
        if low==high:
            o["explanation"]=f"The switch leaves exactly {low} qualifying units. A floor of {low} or less passes this constraint; {low+1} or more fails it. Only the in-force minimum is missing."
        else:
            o["explanation"]=f"The switch leaves between {low} and {high} qualifying units. Ask for the in-force floor first: a minimum of {low} or less cannot be breached here; above {high} it cannot be met."
            o["conditional_followup"]=f"Only if the minimum is between {low+1} and {high} does the issuer's contractual three-day access matter."
    elif low>=floor or high<floor:
        meets=low>=floor;o["status"]="FLOOR_MET" if meets else "FLOOR_BREACHED";o["margin_range"]=[low-floor,high-floor]
        o["explanation"]=(f"Even the lower bound, {low}, meets the {floor}-unit floor." if meets else f"Even the upper bound, {high}, is below the {floor}-unit floor.")
        if eligible is None:o["explanation"]+=" The missing issuer term cannot change this floor-only result; don't request it for this question."
    else:
        needed=floor-worst;o["status"]="ASK_FOR_REDEMPTION_TERM"
        o["next_evidence_request"]="Supply the prospectus term in force for the incoming Tern lot: does it guarantee access within three business days? A target or estimate is not a contractual commitment."
        o["thresholds"]={"minimum_qualifying_incoming_units":needed,"lot_units":n}
        o["explanation"]=f"To meet the {floor}-unit floor, at least {needed} of the {n} incoming units must qualify. If terms apply to the whole lot, the single relevant fact is whether that lot qualifies."
    return o
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--case",choices=list(PINS),default=next(iter(PINS)))
    p.add_argument("--withhold",choices=["none","owner","issuer","both"],default="owner");p.add_argument("--json",action="store_true");a=p.parse_args()
    try:r=solve(disclosed(a.case,a.withhold))
    except (ValueError,KeyError,OSError) as e:print(json.dumps({"status":"EVIDENCE_GAP","reason":str(e),"execution_permission":False}),file=sys.stderr);raise SystemExit(2)
    if a.json:print(json.dumps(r,indent=2,sort_keys=True))
    else:print(r["explanation"]+("\nAsk: "+r["next_evidence_request"] if r["next_evidence_request"] else "")+("\n"+r["conditional_followup"] if r["conditional_followup"] else "")+"\nEvidence triage for the fixture only; no order, permission or policy change.")
