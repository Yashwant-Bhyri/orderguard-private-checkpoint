"""A closed C07 planning example. No forecasts, investment recommendations, orders or financial effects."""
import argparse,importlib.util,json
from pathlib import Path
HERE=Path(__file__).resolve().parent
mod=importlib.util.spec_from_file_location("og_receipt_v1",HERE.parents[1]/"order_engine/decision_lineage_v1/lineage.py")
shared=importlib.util.module_from_spec(mod);mod.loader.exec_module(shared)
# Actual existing receipt identity, canonical serialization, integer checks and dependency walker.
H,wire,stamp,need,quantity,reaches=(getattr(shared,n) for n in ("H","wire","stamp","need","quantity","reaches"))
PIN="df22ef2580401b4ed1e404f81fe14c6e75a1eb1d77d60561371d66ef73fb4b31"
ENTITY="Lantern Works";MARCH=["2025-03-01","2025-04-01"];FY24=["2024-01-01","2025-01-01"]
OLD="2025-04-10";NEW="2025-04-23"
ORIGIN={"annual_filing":"fictional-revenue-register","monthly_filing":"fictional-revenue-register",
        "monthly_filing_correction":"fictional-revenue-register","planning_assumption":"fictional-planning-register","planning_threshold":"fictional-planning-register"}
def dollars(n):return f"${n//100:,}.{n%100:02}"
def leaves(cut):
    raw=(HERE/"sources.jsonl").read_bytes();need(H(raw)==PIN,"unrecognized source history")
    out={};offset=0
    for b in raw.splitlines(keepends=True):
        r=json.loads(b);a=offset;offset+=len(b)
        if r["known"]>cut:continue
        k=r["kind"];need(r["id"] not in out and ORIGIN.get(k)==r["source"] and r["entity"]==ENTITY,"unsupported origin or identity")
        measure={"monthly_filing":"recognized_month_revenue","monthly_filing_correction":"recognized_month_revenue","annual_filing":"recognized_fiscal_year_revenue",
                 "planning_assumption":"months_at_constant_March_pace","planning_threshold":"run_rate_review_threshold"}[k]
        ref={"row":r["id"],"source":r["source"],"source_file_sha256":PIN,"bytes":[a,offset],"row_sha256":H(b),"filed_or_recorded_at":r["known"],"quote":r["text"]}
        value=r.get("months") if k=="planning_assumption" else r["value_minor"]
        need(quantity(value) and r["scale"]==2 and r["currency"]=="USD","unsupported amount or currency")
        # The display verbiage is archived; this adapter enrolls the exact typed fictional bytes.
        if k=="planning_threshold":need(r.get("metric")=="annualized_run_rate","threshold metric is unknown")
        if k!="planning_assumption":need(dollars(value)[1:] in r["text"],"amount not reflected in quoted text")
        out[r["id"]]=stamp(dict(kind="source",quantity_type=measure,value=value,unit=("months_per_annualized_year" if k=="planning_assumption" else "currency_minor_units_per_annualized_year" if k=="planning_threshold" else "currency_minor_units"),
               reference_metric=r.get("metric"),
               scope={"entity":r["entity"],"currency":r["currency"],"minor_unit_exponent":r["scale"]},period=r.get("period",r.get("base_period")),
               inputs=[],effective_period_basis="half-open calendar interval; planning assumptions anchored to source month",
               known_since=r["known"],replaces=r.get("replaces"),source_ref=ref,financial_authority=False))
    return out
def operative(m):
    base=m["March-file"];rev=[v for v in m.values() if v["replaces"] is not None]
    if not rev:return base
    need(len(rev)==1,"manual reconciliation of competing/multistep revisions")
    c=rev[0];need(c["replaces"]==base["source_ref"]["row"] and c["source_ref"]["source"]==base["source_ref"]["source"] and
            c["scope"]==base["scope"] and c["period"]==base["period"] and c["quantity_type"]==base["quantity_type"] and c["known_since"]>base["known_since"],
            "incomparable or unresolved revision")
    return c
def annualize(month,assumption):
    need(month["quantity_type"]=="recognized_month_revenue" and month["unit"]=="currency_minor_units" and quantity(month["value"]),"expected typed recognized monthly revenue")
    need(assumption["quantity_type"]=="months_at_constant_March_pace" and assumption["unit"]=="months_per_annualized_year" and type(assumption["value"]) is int and assumption["value"]==12,"constant-pace assumption unavailable")
    need(month["scope"]==assumption["scope"] and month["period"]==assumption["period"]==MARCH,"entity/currency/period mismatch")
    n=month["value"]*assumption["value"];need(quantity(n),"unsupported amount range")
    return stamp(dict(kind="checked_computation",rule="annualized-month-pace/1",quantity_type="annualized_run_rate",value=n,unit="currency_minor_units_per_annualized_year",
            scope=month["scope"],base_period=month["period"],recognized_fiscal_period=None,constant_pace_assumption=assumption["id"],
            known_since=max(month["known_since"],assumption["known_since"]),inputs=[month["id"],assumption["id"]],input_types=[month["quantity_type"],assumption["quantity_type"]],
            operation="exact_integer_multiply",rounding="none",financial_authority=False))
def planning(metric,threshold,calls,cut):
    need(metric["quantity_type"]=="annualized_run_rate" and threshold["quantity_type"]=="run_rate_review_threshold" and
         metric["unit"]==threshold["unit"]=="currency_minor_units_per_annualized_year" and threshold["reference_metric"]=="annualized_run_rate" and metric["scope"]==threshold["scope"] and metric["base_period"]==threshold["period"],"threshold differs in entity, metric, currency or fiscal basis")
    calls.append({"consumer":"planning-threshold","cut":cut})
    return stamp(dict(kind="plan_receipt",rule="flag-if-March-annualized-pace-at-least-threshold/1",scope=metric["scope"],base_period=metric["base_period"],
            inputs=[metric["id"],threshold["id"]],comparison=">=",result="FLAG_FOR_PLANNING_REVIEW" if metric["value"]>=threshold["value"] else "BELOW_REVIEW_MARKER",
            known_since=max(metric["known_since"],threshold["known_since"]),financial_authority=False))
def build(cut):
    m=leaves(cut);a=operative(m);rate=annualize(a,m["pace-assumption"])
    nodes={v["id"]:v for v in m.values()};nodes[rate["id"]]=rate
    fy=m["FY24-file"];need(fy["quantity_type"]=="recognized_fiscal_year_revenue" and fy["period"]==FY24,"separate filed result unsupported")
    return {"as_known":cut,"active_march":a,"rate":rate,"threshold":m["threshold"],"fy24":fy,"nodes":nodes}
def run():
    old,new=build(OLD),build(NEW);monthly=old["active_march"]["id"];calls=[];prior=planning(old["rate"],old["threshold"],calls,OLD)
    # Scope overlap and numeric equality do NOT establish impact. Walk the actual evaluated old input graph.
    registered={"planning-threshold":prior["inputs"],"filed-FY2024-report":[old["fy24"]["id"]],"FY2025-recognized-total":None}
    dispositions={};after=None;fy_before=wire(old["fy24"]);archived=fy_before
    for name,inputs in registered.items():
        if inputs is None:dispositions[name]="UNKNOWN_NO_FY2025_FILING_IN_ENROLLED_RECORDS";continue
        if reaches(old["nodes"],inputs,monthly):
            need(name=="planning-threshold","no enrolled recomputation for impacted report");after=planning(new["rate"],new["threshold"],calls,NEW);dispositions[name]="RECOMPUTED"
        else:dispositions[name]="RETAINED_NO_MARCH_DEPENDENCY"
    need(archived==wire(new["fy24"]),"independent filing changed; cannot reuse archived bytes")
    return {"schema":"og.nonorder-plan/1","policy":"monthly revenue is an observation; annualized pace is a scenario, not filed annual revenue or forecast",
            "previous":old,"current":new,"previous_plan":prior,"updated_plan":after,"registered_input_refs":registered,"impact":dispositions,
            "consumer_calls":calls,"fy24_retained_receipt_sha256":H(archived),"fy24_equals_old_pace_numerically":old["fy24"]["value"]==old["rate"]["value"],
            "current_FY2025_recognized_revenue":None,"financial_effects":[],"scope_assurance":"public, synthetic closed source register; no real-world issuer verification"}
def main():
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("--json",action="store_true");p=a.parse_args()
    try:r=run()
    except (ValueError,KeyError,OSError) as err:print(json.dumps({"status":"REVIEW_REQUIRED","reason":str(err),"financial_effects":[]}));return 2
    if p.json:print(json.dumps(r,indent=2));return 0
    b,n=r["previous"],r["current"]
    print(f"Lantern Works | March 2025 recognized revenue was corrected from {dollars(b['active_march']['value'])} to {dollars(n['active_march']['value'])}.")
    print(f"If each of 12 months repeats March, annualized revenue pace falls from {dollars(b['rate']['value'])} to {dollars(n['rate']['value'])}. The {dollars(n['threshold']['value'])} planning review marker no longer triggers.")
    print(f"The independently filed FY2024 revenue stays {dollars(n['fy24']['value'])}; matching the old run rate numerically gave it no dependency on March. FY2025 actual revenue is unknown.")
    print("One planning review recomputed. No spending authorized or action taken.")
    return 0
if __name__=="__main__":raise SystemExit(main())
