"""Versioned decision-input and checked arithmetic receipts, read-only. Uses the already audited paper-order CLI."""
import argparse,copy,hashlib,json,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2]
LIFE=ROOT/"research/memory_architecture/w1_paper_order_lifecycle"
B_FILE=ROOT/"research/memory_architecture/w1_scoped_paper_ticket_review/observed.json"
B_PIN="6144930fb3c1f287adc3ab4921669df0b916724233075b728147195db69335d6"
UNIT="fixture_whole_order_units"
RULES={"sum_confirmed_executions/1":("execution_units","observed_execution_total"),
       "subtract_executions_from_accepted/1":(["accepted_units","observed_execution_total"],"arithmetic_unfilled"),
       "subtract_confirmed_cancellations/1":(["arithmetic_unfilled","cancelled_units"],"unclassified_remainder")}
def wire(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode()
def H(b):return hashlib.sha256(b).hexdigest()
def need(x,m):
    if not x:raise ValueError(m)
def stamp(obj):
    return {"id":"sha256:"+H(wire(obj)),**obj}
def quantity(v):return type(v) is int and 0<=v<=2**53-1
def paper(case):
    p=subprocess.run([sys.executable,"-B",str(LIFE/"inspect_order.py"),"--case",case,"--json"],capture_output=True,check=True,timeout=12)
    o=json.loads(p.stdout);need(o["schema"]=="og.paper-order-reconciliation/1" and not o["authorizes_trade"] and not o["applied_ledger_mutations"],"invalid upstream read")
    return o

def calc(rule,inputs):
    need(rule in RULES and inputs,"unknown rule/missing dependencies")
    types,out=RULES[rule];scope=inputs[0]["scope"];ids=[x["id"] for x in inputs]
    need(len(set(ids))==len(ids) and all(x["scope"]==scope and x["unit"]==UNIT and quantity(x["value"]) for x in inputs),"scope, units or quantity invalid")
    if rule=="sum_confirmed_executions/1":
        need(all(x["quantity_type"]==types for x in inputs) and len({x["logical_slot"] for x in inputs})==len(inputs),"fill-type mismatch / duplicate execution")
        value=sum(x["value"] for x in inputs)
    else:
        need([x["quantity_type"] for x in inputs]==types,"incorrect operand type/order");value=inputs[0]["value"]-inputs[1]["value"]
    need(quantity(value),"negative or unsupported result")
    return stamp(dict(kind="checked_computation",rule=rule,quantity_type=out,value=value,unit=UNIT,scope=scope,
         inputs=ids,input_types=[x["quantity_type"] for x in inputs],arithmetic="exact integers; no rounding",
         known_since_seq=max(x["known_since_seq"] for x in inputs),
         effective_input_ticks=sorted({v for x in inputs for v in x["effective_input_ticks"]}),
         evidence_domain="enrolled synthetic adapter facts only",economic_authority=False))

def read(case):
    review=paper(case);scope=review["scope"];head=review["as_known_through_seq"]
    nodes={};leaves={};roots={};visibility=[];raw=(LIFE/"fixture/tape/events.jsonl").read_bytes()
    need(H(raw)==review["tape_sha256"],"tape identity mismatch")
    def add(node):nodes[node["id"]]=node;return node
    for h in review["history"]:
        ev=h["source_evidence"];lo,hi=ev["bytes"];b=raw[lo:hi];r=json.loads(b);f=r["fact"];eid=f["effect_id"];kind=f["type"]
        need(H(b)==ev["sha256"] and r["binding"]==scope and r["known_seq"]==h["known_seq"]==ev["known_seq"]<=head,"unbound source")
        visibility.append([r["occurrence"],ev["sha256"]])
        if h["application"]=="REOBSERVATION_NO_EFFECT":continue
        need(h["application"]=="OBSERVED","cannot select conflicted effects")
        if kind not in ("accepted","fill","fill_corrected","cancel_confirmed"):continue
        t={"accepted":"accepted_units","fill":"execution_units","fill_corrected":"execution_units","cancel_confirmed":"cancelled_units"}[kind]
        prev=None
        if kind=="fill_corrected":
            target=f["revises"];need(target in roots,"correction missing named predecessor")
            slot=roots.pop(target);prev=leaves[slot]["id"];roots[eid]=slot
        elif kind=="fill":slot="exec/"+eid;roots[eid]=slot
        else:slot=kind
        if prev is None:need(slot not in leaves,"duplicate active slot")
        leaf=add(stamp(dict(kind="source_quantity",logical_slot=slot,quantity_type=t,unit=UNIT,value=f["units"],scope=scope,
             effective_input_ticks=[f["effective_tick"]],known_since_seq=r["known_seq"],source_register=r["source"],
             source_ref={"occurrence":r["occurrence"],"effect":eid,"bytes":[lo,hi],"sha256":ev["sha256"],"tape_sha256":review["tape_sha256"]},
             supersedes=prev,inputs=[],economic_authority=False)))
        need(quantity(leaf["value"]),"bad fixture quantity");leaves[slot]=leaf
    total=add(calc("sum_confirmed_executions/1",[v for k,v in sorted(leaves.items()) if k.startswith("exec/")]))
    outstanding=add(calc("subtract_executions_from_accepted/1",[leaves["accepted"],total]))
    residual=add(calc("subtract_confirmed_cancellations/1",[outstanding,leaves["cancel_confirmed"]]))
    v=review["current"];need([total["value"],outstanding["value"],residual["value"]]==[v["executed_units"],v["arithmetic_unfilled_units"],v["unclassified_units"]],"receipt/lifecycle disagreement")
    return {"cut":{"known_ingress_seq":head,"effective_clock":"fixture-adapter effective_tick, not venue UTC"},
            "scope":scope,"nodes":nodes,"active_slots":{k:v["id"] for k,v in leaves.items()},"ordered_offered_inputs":visibility,
            "total":total["id"],"outstanding":outstanding["id"],"residual":residual["id"],"cancelled":leaves["cancel_confirmed"]["id"]}

CONSUMERS=("execution-report","reservation-assessment")
def evaluate_review(s,name,invocations):
    def val(k):return s["nodes"][s[k]]["value"]
    invocations.append({"review":name,"known_cut":s["cut"]["known_ingress_seq"]})
    if name=="execution-report":
        return stamp({"review_id":name,"rule":"format-outstanding/v1","scope":s["scope"],"used":[s["total"],s["outstanding"]],
                      "output":f"{val('total')} execution units reported; {val('outstanding')} arithmetically unfilled.","economic_authority":False})
    need(name=="reservation-assessment","unknown review")
    residual=val("residual")
    return stamp({"review_id":name,"rule":"review-unclassified/v1","scope":s["scope"],"used":[s["residual"],s["cancelled"]],
                 "output":f"{val('cancelled')} specifically cancelled; {residual} unclassified. "+("Investigate the unmatched quantity." if residual else "No unmatched quantity in this fixture accounting.")+" No capacity release.","economic_authority":False})
def reaches(nodes,ids,target):
    # Verify all branches, not merely the first matching branch. Unknown is not "no impact".
    done={};active=set()
    def walk(i):
        need(i in nodes,"declared dependency not available")
        need(i not in active,"dependency cycle")
        if i in done:return done[i]
        active.add(i);children=[walk(j) for j in nodes[i]["inputs"]];active.remove(i)
        done[i]=(i==target or any(children));return done[i]
    return any([walk(i) for i in ids])
def unrelated():
    raw=B_FILE.read_bytes();need(H(raw)==B_PIN,"unrelated saved review changed")
    row=next(r for r in json.loads(raw) if r["requested_scope"]=="T/B" and r["alias"]=="O2" and r["when"]=="latest")
    # Preserve the exact exported UTF-8 object, not an equivalent reserialized version.
    text=raw.decode();marker=json.dumps(row,indent=2,ensure_ascii=False)
    # The source list is formatted with each object indented two more spaces.
    rendered=marker.replace("\n","\n  ").encode()
    need(raw.count(rendered)==1,"unrelated archived bytes not uniquely identifiable")
    return rendered
def run(missing=False):
    prior,now=read("cancel-confirmed"),read("corrected");need(prior["scope"]==now["scope"],"scope mismatch")
    changed=[k for k in prior["active_slots"] if prior["active_slots"][k]!=now["active_slots"].get(k)]
    need(len(changed)==1,"expected one corrected dependency");slot=changed[0];old=prior["active_slots"][slot];new=now["active_slots"][slot]
    need(now["nodes"][new]["supersedes"]==old,"unproved revision link")
    prior_calls=[];refresh_calls=[]
    prev_reviews={k:evaluate_review(prior,k,prior_calls) for k in CONSUMERS}
    if missing:
        # An actual old-result record without its dependency declaration. Do not leave
        # the intact receipt available to the impact router or operator in this control.
        saved=prev_reviews["execution-report"]
        prev_reviews["execution-report"]=stamp({k:v for k,v in saved.items() if k not in ("used","id")}|{"used":None,"declaration_status":"missing_in_archived_control"})
    registry={k:{"scope":prior["scope"],"declared_used":v["used"],"visible":[old]} for k,v in prev_reviews.items()}
    registry["source-delivery-log"]={"scope":prior["scope"],"declared_used":[],"visible":[old],"function":"persist offered source manifest, no numeric assertion"}
    registry["unattributed-handoff"]={"scope":prior["scope"],"declared_used":None,"visible":[old],"function":"no declaration of sources actually used"}
    b=unrelated();other_doc=json.loads(b)
    registry["separate-book-review"]={"scope":{"tenant":"T","book":"B","book_local_review":"O2"},"declared_used":[],"visible":[],"basis":"archived independent paper-ticket enrollment",
                                      "source_scope":other_doc["requested_scope"]}
    before_store={k:wire(v) for k,v in prev_reviews.items()};before_store["separate-book-review"]=b
    after_store=dict(before_store)
    dispositions={}
    for name,info in registry.items():
        if info["scope"]!=prior["scope"]:
            # A different book alone is not proof of independence; a cross-book import could exist.
            independent=(name=="separate-book-review" and info["declared_used"]==[] and info["visible"]==[]
                         and info["basis"]=="archived independent paper-ticket enrollment" and info["source_scope"]=="T/B"
                         and other_doc["alias"]=="O2" and other_doc["recommendation"]=="ASK_OPERATIONS")
            dispositions[name]="UNAFFECTED_ENROLLED_SEPARATE_REVIEW" if independent else "REVIEW_REQUIRED_UNKNOWN_RELIANCE"
        elif info["declared_used"] is None:
            dispositions[name]="REVIEW_REQUIRED_UNKNOWN_RELIANCE"
        else:
            try:hit=reaches(prior["nodes"],info["declared_used"],old)
            except ValueError:
                dispositions[name]="REVIEW_REQUIRED_UNKNOWN_RELIANCE";continue
            dispositions[name]=("SUPERSEDED_RECOMPUTED" if hit else "VISIBLE_NOT_USED_BY_DECLARED_OPERATION" if old in info["visible"] else "NO_DECLARED_DEPENDENCY")
    from collections import Counter
    # Publish replacement results only for reviews with verified dependency declarations.
    after={k:evaluate_review(now,k,refresh_calls) for k in CONSUMERS if dispositions[k]=="SUPERSEDED_RECOMPUTED"}
    for k in prev_reviews:
        if k in after:after_store[k]=wire(after[k])
        else:after_store.pop(k,None)  # stale/unknown output never reported current
    b_after=after_store["separate-book-review"]
    need(b_after==unrelated(),"frozen unrelated record no longer matches")
    off=(B_FILE.read_bytes()).index(b)
    registry["source-delivery-log"]["offered_manifest_sha256"]=H(wire(prior["ordered_offered_inputs"]))
    return {"schema":"og.decision-lineage/1","authority":"none; closed synthetic declaration/register, not venue or economic permission",
        "scope":prior["scope"],"previous":prior,"current":now,"changed":{"logical_slot":slot,"from":old,"to":new},
        "actual_consumer_invocations":{"prior_fixture_snapshot":prior_calls,"after_impact_selection":refresh_calls},
        "previous_review_receipts":prev_reviews,"updated_review_receipts":after,"review_registry":registry,"dispositions":dispositions,"counts":dict(Counter(dispositions.values())),
        "unrelated":{"scope":"T/B","source":"archived ticket /O2 latest; same stored bytes retained, not re-reviewed","result":other_doc,
                     "archive_sha256":B_PIN,"byte_span":[off,off+len(b)],"prior_sha256":H(before_store["separate-book-review"]),"now_sha256":H(b_after),"byte_identical":before_store["separate-book-review"]==b_after},
        "archived_offered_packet_sha256":H(wire(prior["ordered_offered_inputs"])),
        "visibility_note":"These ordered fixture inputs were offered to this read-only program; no model was invoked. Exposure is not evidence of opaque-model reliance.",
        "actions_reversed":0,"reservations_mutated":0,"orders_submitted":0}
def story(r):
    p,n=r["previous"],r["current"];m=lambda d,k:d["nodes"][d[k]]["value"]
    print(f"Report recall: accepted 40; reported execution {m(p,'total')} → {m(n,'total')}. Outstanding by subtraction: {m(p,'outstanding')} → {m(n,'outstanding')}.")
    c=r["changed"];a,bb=p["nodes"][c["from"]],n["nodes"][c["to"]];print(f"Source: {a['source_ref']['effect']} reported {a['value']} at knowledge {a['known_since_seq']}; {bb['source_ref']['effect']} corrected that same execution to {bb['value']} at knowledge {bb['known_since_seq']}.")
    print(f"The single confirmed cancellation still accounts for 1. Unclassified: {m(p,'residual')} → {m(n,'residual')}. This does not say two units are working or cancel/release anything.")
    for k,v in r["dispositions"].items():print(f"  {k}: {v}"+(" · "+r["updated_review_receipts"][k]["output"] if k in r["updated_review_receipts"] else ""))
    print("Old review retained. No action reversed; no model reliance inferred.")
if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("--missing-declaration",action="store_true");a.add_argument("--json",action="store_true");o=a.parse_args()
    try:
        r=run(o.missing_declaration);print(json.dumps(r,indent=2)) if o.json else story(r)
    except (ValueError,KeyError,OSError,subprocess.SubprocessError) as e:
        print(json.dumps({"status":"REVIEW_REQUIRED","reason":str(e),"economic_authority":False}));raise SystemExit(2)
