"""Read-only dev compiler for a single scheduled-service quantity question; never place a purchase."""
from pathlib import Path
from hashlib import sha256
from datetime import datetime
import argparse,json,re
HERE=Path(__file__).resolve().parent
INDEX="e4d0413173dda8e276032c87fba72cb430a162631243a1ebaf9286efb10658c8"
SCOPE="museum-kitchen/lunch/2026-03-02..06"; CUT="2026-03-01T20:00:00Z"
ARMS={"arm-a":("service-roster-a","recipe-sheet"),"arm-b":("service-roster-b","recipe-sheet"),"arm-c":("service-roster-a","recipe-unit-missing")}
FIELDS={"offer_lot":"supplier-sheet","offer_price":"supplier-sheet","list_price":"supplier-sheet","budget":"planning-cap","usable_stock":"stock-card","days":"service-brief"}
def h(b):return sha256(b).hexdigest()
def inputs(arm):
    raw=(HERE/"source_index.json").read_bytes()
    if h(raw)!=INDEX:raise ValueError("source index pin changed")
    idx=json.loads(raw); roster,recipe=ARMS[arm]
    mapping={**FIELDS,"servings_per_day":roster,"recipe_rate":recipe};facts={};task=None
    for k,id in mapping.items():
        m=idx[id]; b=(HERE/m["source_file"]).read_bytes()
        if h(b)!=m["body_sha256"]:raise ValueError("document differs from pinned index")
        text=b.decode(); lines=text.splitlines()
        scope=lines[0].removeprefix("Scope: ");issuer=lines[1].removeprefix("Issuer: "); known=lines[2].removeprefix("Known at: ")
        if scope!=SCOPE or datetime.fromisoformat(known.replace("Z","+00:00"))>datetime.fromisoformat(CUT.replace("Z","+00:00")):raise ValueError("out-of-scope or future source")
        def ref(line):
            buf=line.encode();i=b.index(buf)
            if b.count(buf)!=1:raise ValueError("ambiguous source span")
            return {**m,"byte_span":[i,i+len(buf)],"quote":line,"issuer":issuer,"scope":scope,"known_at":known}
        if id=="service-brief":task=ref(lines[3])
        [line]=[s for s in lines if s.startswith(k+": ")]
        match=re.fullmatch(re.escape(k)+r": ([0-9]+) (.+)",line)
        if not match:raise ValueError("not a declared numeric source")
        value=int(match[1]); unit=None if match[2]=="[unit not recorded]" else match[2]
        facts[k]={**ref(line),"value":value,"unit":unit}
    return {"schema":"og.paper.useful-quantity-input/v1","case_id":arm,"root":"onion-lunch-planning-dev","split":"development_only",
            "scope":SCOPE,"as_known_at":CUT,"stated_task":task["quote"],"purpose_basis":task,"purpose_source_role":"project service planner","owner_authorship_or_assent":"not_evidenced","facts":facts,"index_sha256":INDEX}
def missing_next(missing):
    requests={"recipe_rate":"Ask the cook for the portion unit", "usable_stock":"Ask the storekeeper for a current usable-stock count in kg",
              "days":"Ask the planner for the number of service days","servings_per_day":"Ask the planner for the daily serving count",
              "offer_lot":"Ask the produce desk for the lot size in kg"}
    return "; ".join(requests.get(k,"Clarify the missing input: "+k) for k in missing)+"; budget fit alone cannot establish how much is useful."

def checked(packet):
    if not isinstance(packet,dict) or packet.get("case_id") not in ARMS or packet!=inputs(packet["case_id"]):raise ValueError("not the exact pinned input for this case")
    f=packet["facts"]
    want={"offer_lot":"kg","offer_price":"paper-cents/kg","list_price":"paper-cents/kg","budget":"paper-cents",
          "usable_stock":"kg","days":"service-days","recipe_rate":"g/serving","servings_per_day":"servings/service-day"}
    def ok(keys):return all(k in f and f[k]["unit"]==want[k] and type(f[k]["value"]) is int for k in keys)
    def v(k):return f[k]["value"]
    budget=None
    if ok(("offer_lot","offer_price","list_price","budget")):
        price=v("offer_lot")*v("offer_price");regular=v("offer_lot")*v("list_price")
        budget={"lot_cost_paper_cents":price,"cap_paper_cents":v("budget"),"within_cap":price<=v("budget"),
                "discount_vs_list_paper_cents":regular-price,"rule":"kg × quoted paper-cents/kg compared with stated planning cap"}
    needed=("days","servings_per_day","recipe_rate","usable_stock","offer_lot");missing=[k for k in needed if not ok([k])]
    fit={"status":"unknown","missing_or_incompatible":missing}
    if not missing:
        serving_count=v("days")*v("servings_per_day"); gross=serving_count*v("recipe_rate"); available=1000*v("usable_stock")
        need=max(0,gross-available); offer=1000*v("offer_lot"); difference=offer-need
        fit={"status":("exact_stated_quantity_match" if difference==0 else "exceeds_stated_need" if difference>0 else "below_stated_need"),
             "servings":serving_count,"planned_ingredient_g":gross,"usable_stock_g":available,"additional_needed_g":need,"offered_g":offer,
             "offered_minus_additional_needed_g":difference,"missing_or_incompatible":[]}
    return {"schema":"og.paper.useful-quantity-read/v1","case_id":packet["case_id"],"scope":packet["scope"],"as_known_at":packet["as_known_at"],"budget":budget,
            "fit_for_stated_lunches":fit,"operator_read":(missing_next(missing) if missing else
                    "Only part of the lot is called for by these lunches. Look for a smaller quote before treating the bulk discount as useful." if fit["status"]=="exceeds_stated_need" else
                    "One lot covers exactly the documented shortfall; this is a quantity match, not a recommendation to buy." if fit["status"]=="exact_stated_quantity_match" else
                    "One lot is insufficient for the stated lunches."),
            "use_beyond_stated_lunches":"not_established","observed_consumption_or_waste":"unknown","user_preference":"not_inferred","owner_intent_or_assent":"unknown",
            "owner_authorization":"not_established","action":"none"}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--arm",choices=(*ARMS,"compare"),required=True);p.add_argument("--inputs",action="store_true")
    a=p.parse_args(); render=inputs if a.inputs else lambda k:checked(inputs(k))
    result={"cases":[render(k) for k in ARMS]} if a.arm=="compare" else render(a.arm)
    print(json.dumps(result,sort_keys=True,indent=2))
