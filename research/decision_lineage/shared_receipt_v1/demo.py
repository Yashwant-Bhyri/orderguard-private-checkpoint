"""Opt-in parity reader for TWO frozen domain rules. Both original artifacts and programs are untouched."""
import argparse,copy,importlib.util,json
from pathlib import Path
from binding import Contract,build,reopen,enc,check_ref,dim,need
HERE=Path(__file__).resolve().parent;R=HERE.parents[1]
def mod(p,n):
    s=importlib.util.spec_from_file_location(n,p);m=importlib.util.module_from_spec(s);s.loader.exec_module(m);return m
ORDER=R/"order_engine/decision_lineage_v1";PLAN=HERE.parent/"nonorder_plan_v1"
order=mod(ORDER/"lineage.py","original_order_calculations");plan=mod(PLAN/"review.py","original_plan_calculations")
def orders_time(xs):
    need(all(type(r["known_since_seq"]) is int and all(type(t) is int for t in r["effective_input_ticks"]) for r in xs),"unrecognized order clocks")
    return {"clock":"fictional_execution_register_ingress_seq","known_bound":max(x["known_since_seq"] for x in xs),
            "effective_meaning":"set of synthetic physical-effect ticks; not wall time","effective_coordinates":sorted({t for x in xs for t in x["effective_input_ticks"]})}
def plan_time(xs):
    need(xs[0]["period"]==xs[1]["period"]==plan.MARCH,"incommensurate fiscal periods")
    return {"clock":"fictional_filing_knowledge_date","known_bound":max(x["known_since"] for x in xs),"effective_meaning":"closed-open source month for annualization, not a recognized fiscal year",
            "effective_coordinates":xs[0]["period"]}
U="fixture_whole_order_units"
OC=Contract("subtract_executions_from_accepted/1","exact-integer-subtract/1",(("accepted_units",U),("observed_execution_total",U)),("arithmetic_unfilled",U),(),orders_time,
            lambda xs:order.calc("subtract_executions_from_accepted/1",xs))
PC=Contract("annualized-month-pace/1","exact-integer-multiply/1",(("recognized_month_revenue","currency_minor_units"),("months_at_constant_March_pace","months_per_annualized_year")),
            ("annualized_run_rate","currency_minor_units_per_annualized_year"),(1,),plan_time,lambda xs:plan.annualize(*xs))
CONTRACTS={c.rule:c for c in (OC,PC)}
CASES={"order":(ORDER/"observed.json","f9089abe4bd02a5c16519aec5feac4b066e5c808d142040edef726d39bd52a75",OC,"outstanding"),
       "plan":(PLAN/"observed.json","34247f11794b502772ab622298575c3d7469ae6815f56a87b60144e418465117",PC,"rate")}
def read(which):
    p,pin,c,k=CASES[which];b=p.read_bytes();need(order.H(b)==pin,"unrecognized upstream artifact");d=json.loads(b)["current"]
    n=d["nodes"];original=n[d[k]] if isinstance(d[k],str) else d[k];check_ref(original["id"],original)
    return c,original,n
def scenario(which):
    c,original,nodes=read(which);w,computed=build(c,original["inputs"],nodes);raw=enc(w)
    opened=reopen(raw,CONTRACTS,nodes,expected_type=c.result[0],expected_unit=c.result[1])
    need(enc(original)==enc(computed) and enc(opened)==raw,"round-trip mismatch")
    wrong="working_units" if which=="order" else "recognized_fiscal_year_revenue"
    try:reopen(raw,CONTRACTS,nodes,expected_type=wrong,expected_unit=c.result[1])
    except ValueError as e:refusal=str(e)
    else:raise AssertionError("wrong semantic display accepted")
    # Observable added guarantee: same key on stale/cached body. Direct mathematical
    # functions take typed values; a new consumer must not use a changed body under an old key.
    stale=copy.deepcopy(nodes);ref=original["inputs"][0];stale[ref]["value"]+=1
    try:reopen(raw,CONTRACTS,stale,expected_type=c.result[0],expected_unit=c.result[1])
    except ValueError as e:bad_ref=str(e)
    else:raise AssertionError("stale operand body accepted under old ID")
    return {"bound_receipt":w,"upstream_byte_parity":enc(original)==enc(computed),"roundtrip_equal":enc(opened)==raw,
            "wrong_requested_measure":wrong,"semantic_refusal":refusal,"stale_operand_refusal":bad_ref}
if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("--case",choices=["order","plan","both"],default="both");a.add_argument("--json",action="store_true");o=a.parse_args()
    try:result={k:scenario(k) for k in CASES if o.case in ("both",k)}
    except (ValueError,OSError,KeyError) as e:print(json.dumps({"status":"RECEIPT_UNVERIFIED","reason":str(e)}));raise SystemExit(2)
    if o.json:print(json.dumps(result,indent=2))
    else:
        for k,v in result.items():
            r=v["bound_receipt"];print(k+": "+(f"{r['value']} arithmetically unfilled units, NOT working units." if k=="order" else f"${r['value']//100:,} annualized pace, NOT recognized FY revenue.")+" Original calculation reproduced; reopening with stale operand bytes or the other meaning refused.")
