"""Development-only denominator witness; never runs a model, publisher or order."""
import argparse,ast,hashlib,json,math,os,sys
from collections import Counter
from pathlib import Path
from unittest.mock import patch
HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT/"python"))
from orderguard_review import evaluate as E
from orderguard_review import labelled_scope as LS

PUBLISHER=ROOT/"scripts/build_site_data.py"; CASES=ROOT/"python/orderguard_review/labelled_scope.py"
LABEL_PIN="249c4cc86220b9840ccfe925a443e616295578875b98409ec8634307c090e77f"
def ratio(n,d):return n/d if d else None
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
class LocalAvailabilityDouble:
    """Fixed return schedule, not predictions. Sees no labels; behavior tied only to call index."""
    def __init__(self):self.calls=0
    def ask(self,state,questions):
        self.calls+=1
        if self.calls<=12: raise RuntimeError("simulated absence of advice")
        return {"match":{"noul":0.01}}
def coverage(report):
    rows=report["rows"]; warn=report["warn_at"]
    if len(rows)!=report["n"] or len({r["id"] for r in rows})!=len(rows) or sum(r["mismatch"] is None for r in rows)!=report["no_advice"]:
        raise ValueError("row coverage inconsistent with native report")
    def group(rows):
        scored=[r for r in rows if r["mismatch"] is not None]
        correct=sum((r["mismatch"]>=warn)==bool(r["label"]) for r in scored)
        held=sum(r["action"]=="hold" for r in scored); alerted=sum(r["action"] in ("hold","warn") for r in scored)
        return {"submitted":len(rows),"scored":len(scored),"not_scored":len(rows)-len(scored),"scored_correct":correct,"scored_incorrect":len(scored)-correct,
                "scored_fraction_of_submitted":ratio(len(scored),len(rows)),"accuracy_among_scored":ratio(correct,len(scored)),
                "fraction_of_all_submissions_with_a_scored_correct_answer":ratio(correct,len(rows)),
                "holds_among_scored":{"numerator":held,"denominator":len(scored),"rate":ratio(held,len(scored))},
                "warnings_or_holds_among_scored":{"numerator":alerted,"denominator":len(scored),"rate":ratio(alerted,len(scored))}}
    return {"overall":group(rows),"by_public_class":{name:group([r for r in rows if r["label"]==value]) for name,value in [("matching",0),("mismatching",1)]}}
def display(result,auc):
    groups=result["by_public_class"]; overall=result["overall"]
    def yesno(name):
        g=groups[name]; h=g["holds_among_scored"]
        if h["denominator"]==0:return f"Not measured: no scored responses for {name} cases (0 of {g['submitted']})."
        return f"{h['numerator']} holds out of {g['scored']} scored {name} cases ({g['submitted']} submitted)."
    return {"scope_false":yesno("matching"),"scope_held":yesno("mismatching"),"scope_auc":"Not measured: needs scored cases in both classes." if auc is None else str(auc),
            "overall":f"{overall['scored_correct']} correct among {overall['scored']} scored; {overall['submitted']} submitted, {overall['not_scored']} with no advice. The other cases are neither right nor wrong."}
def actual_publisher_read(native):
    # Evaluate only the existing scalar formatting definitions and the three scope metric expressions.
    # No existing results are loaded and no site builder/writer is called.
    tree=ast.parse(PUBLISHER.read_bytes());ns={"math":math,"scope":native}
    funcs=[n for n in tree.body if isinstance(n,ast.FunctionDef) and n.name in {"_round_half_up","pct","fact"}]
    modul=ast.Module(body=funcs,type_ignores=[]);exec(compile(modul,str(PUBLISHER),"exec"),ns)
    [node]=[n for n in ast.walk(tree) if isinstance(n,ast.Dict) and any(isinstance(k,ast.Constant) and k.value=="scope_false" for k in n.keys)]
    fields={}; errors={}
    for key,value in zip(node.keys,node.values):
        if not isinstance(key,ast.Constant) or key.value not in {"scope_false","scope_held","scope_auc"}:continue
        try:fields[key.value]=eval(compile(ast.Expression(value),str(PUBLISHER),"eval"),ns)["text"]
        except TypeError as ex:errors[key.value]=type(ex).__name__
    return {"isolated_original_field_formats":fields,"field_errors":errors,"published":False,
            "note":"These are isolated current site-field expressions on the double. When AUC is null the earlier scope_auc format raises TypeError; this is not an observed published 0%."}
def witness():
    if digest(CASES)!=LABEL_PIN:raise ValueError("development labels changed")
    actual=E.scope_check; origins=Counter(); default=LocalAvailabilityDouble()
    def observed(*args,**kwargs):
        result=actual(*args,**kwargs); origin=result["advice"]["origin"]; origins[(origin["route"],origin["live_model_inference_this_call"])]+=1
        return result
    with patch.dict(os.environ,{"OG_REVIEW_MODEL":"paper-c16-display-config-not-a-model"}),patch.object(E,"scope_check",observed):
        report=E.evaluate_scope(decisions=default,workers=1)
    assert default.calls==len(LS.SET)
    revised=coverage(report); g=revised["by_public_class"]
    return {"schema":"og.scope-coverage-witness/v1","split":"exposed_project_authored_development","run_kind":"scripted_availability_not_model_performance",
            "source_pins":{str(p.relative_to(ROOT)):digest(p) for p in (CASES,ROOT/"python/orderguard_review/scope.py",ROOT/"python/orderguard_review/evaluate.py",PUBLISHER)},
            "native_report_without_rows":{k:v for k,v in report.items() if k!="rows"},
            "native_rows":report["rows"],"native_scope_provenance":[{"route":k[0],"native_live_inference":k[1],"rows":v} for k,v in origins.items()],
            "coverage":revised,"publisher_witness":actual_publisher_read(report),
            "suggested_display":display(revised,report["auc"]),
            "legacy_cli_note":"cmd_scope prints n, auc, accuracy and no_advice; no per-class scored denominators or conditional-accuracy label.",
            "actual_model_or_provider_called":False,"site_or_archived_report_modified":False}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--run",action="store_true",required=True);p.parse_args()
    print(json.dumps(witness(),sort_keys=True,indent=2))
