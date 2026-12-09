"""Narrow paper-order to checked-advisory bridge; output is the entire model-visible envelope."""
import argparse,copy,hashlib,importlib.util,json,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;R=HERE.parents[1];SH=HERE.parent/"shared_receipt_v1";sys.path.insert(0,str(SH))
import binding as bd
import demo as upstream
spec=importlib.util.spec_from_file_location("checked_advisory_presenter",R/"system_one_lab/lead/authority_math_adapter/checked_view.py")
present=importlib.util.module_from_spec(spec);spec.loader.exec_module(present)
ORDER=R/"order_engine/decision_lineage_v1/observed.json";PAPER=R/"memory_architecture/w1_paper_order_lifecycle/fixture/tape/events.jsonl"
ARTPIN="f9089abe4bd02a5c16519aec5feac4b066e5c808d142040edef726d39bd52a75"
SHAREDPIN="77665d2a5970e0437c36856103c475a845f5b949429840d903dcffb91810962a"
TAPEPIN="7a2d403ffc2e23090280cfbac8e6ac090e5eb297bd8e0ca7654d7e09e1d60658"
BASE={"subject":"paper-40 / classification of the corrected remainder","scope":"fictional DEMO / book A / sim-order/1","unit":"fixture whole order units",
      "source_kind":"registered paper order and execution observations, not a venue statement",
      "claim_limit":"Arithmetic unfilled, specifically cancelled, and unclassified are distinct. No claim about working or settled quantity; no trade or capacity-release authority."}
U=upstream.U
def read_file(p,pin):
    b=p.read_bytes();bd.need(hashlib.sha256(b).hexdigest()==pin,"unrecognized source artifact");return b
def gap():
    return {**BASE,"status":"unavailable","known_at":None,"effective_at":None,
            "values":{"arithmetic_unfilled_units":None,"explicitly_cancelled_units":None,"unclassified_units":None},"evidence_receipts":[]}
def fact(variant):
    x=json.loads(read_file(ORDER,ARTPIN))["current"];nodes=x["nodes"]
    pin=json.loads(read_file(SH/"observed.json",SHAREDPIN))["order"]["bound_receipt"]
    tape=read_file(PAPER,TAPEPIN);cut=x["cut"]["known_ingress_seq"];bd.need(cut==8 and len(nodes)<32,"unenrolled cut")
    if variant=="stale-operand":
        # Model receives no cache content; this changes only an in-memory read of one
        # accepted quantity, retaining its old ID exactly. Signed-off files are not changed.
        accepted=x["active_slots"]["accepted"];nodes[accepted]["value"]+=1
    if variant=="stale-underlying-fill":nodes[x["active_slots"]["exec/E2"]]["value"]+=1
    # The shared helper binds immediate operands. This small reader additionally verifies the used
    # synthetic leaves against their actual tape bytes and recomputes the observed fill aggregate.
    total=nodes[x["total"]];outstanding=nodes[x["outstanding"]];residual=nodes[x["residual"]];cancel=nodes[x["cancelled"]]
    for rid in [*total["inputs"],x["active_slots"]["accepted"],x["cancelled"]]:
        node=nodes[rid];bd.check_ref(rid,node);s=node["source_ref"];a,b=s["bytes"];raw=tape[a:b]
        bd.need(s["tape_sha256"]==TAPEPIN and hashlib.sha256(raw).hexdigest()==s["sha256"],"unbound source span")
        row=json.loads(raw);bd.need(row["binding"]==x["scope"]==node["scope"] and row["known_seq"]==node["known_since_seq"]<=cut
            and row["fact"]["units"]==node["value"] and row["fact"]["effect_id"]==s["effect"] and row["occurrence"]==s["occurrence"]
            and row["fact"]["effective_tick"] in node["effective_input_ticks"],"source meaning mismatch")
    bd.check_ref(x["total"],total)
    sum_verified=upstream.order.calc("sum_confirmed_executions/1",[nodes[r] for r in total["inputs"]]);bd.need(sum_verified==total,"fill aggregation mismatch")
    bound=bd.reopen(bd.enc(pin),{upstream.OC.rule:upstream.OC},nodes,expected_type="arithmetic_unfilled",expected_unit=U)
    bd.need(bound["upstream_receipt_id"]==outstanding["id"]==x["outstanding"] and bound["value"]==outstanding["value"],"wrong arithmetic source")
    bd.check_ref(x["residual"],residual)
    checked=upstream.order.calc("subtract_confirmed_cancellations/1",[outstanding,cancel]);bd.need(checked==residual,"wrong residual evidence")
    bd.need(residual["known_since_seq"]==cut and cancel["quantity_type"]=="cancelled_units" and cancel["scope"]==bound["scope"]==x["scope"],"scope/clock/quantity mismatch")
    return {**BASE,"status":"observed","known_at":{"clock":"synthetic adapter ingress sequence","through":cut},
            "effective_at":{"clock":"synthetic source effective ticks, not venue time","ticks":residual["effective_input_ticks"]},
            "values":{"arithmetic_unfilled_units":bound["value"],"explicitly_cancelled_units":cancel["value"],"unclassified_units":residual["value"]},
            "evidence_receipts":[rid.split(":",1)[1] for rid in (bound["id"],cancel["id"],residual["id"])]}
# Concrete admission pins are frozen in the trusted reader, not read from a model or caller.
PINS={"observed":"bec173bb5c04fdde63fb805066706e789ddd724a0e67d383b7490d6548ff7c76","unavailable":"2438b20232a69f2f5b5106618d17e6239e0cc830175c7092f3fe8d7eafcb809b"}
def visible(mode):
    try:f=fact(mode)
    except (KeyError,OSError,ValueError,IndexError,TypeError):f=gap()
    return present.combine(f,expected_fact_sha256=PINS[f["status"]],model=None)
if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("--case",choices=["corrected","stale-operand","stale-underlying-fill"],default="corrected");opts=a.parse_args()
    print(json.dumps(visible(opts.case),sort_keys=True,ensure_ascii=False,separators=(",",":")))
