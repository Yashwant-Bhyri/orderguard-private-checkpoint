"""Offline planning read: native field attestations → shared checked receipt → operator display."""
import argparse, hashlib,json,sqlite3,sys
from pathlib import Path
from contextlib import closing
D=Path(__file__).resolve().parent;ROOT=D.parents[2]
sys.path[:0]=[str(ROOT/"python"),str(ROOT/"research/decision_lineage/shared_receipt_v1")]
from orderguard_memory import Memory,explain_cell
import binding as b
SCOPE="fictional/print-lab/job-planning";PIN="8842a846ab9d1a54f226bf21ac01cd3bdb07dd51c77b18e10f22ca71f79022f0"
RULE="planned-print-cost/1";R="quoted_print_cost_for_planned_quantity";U="USD_cents"
FIELDS=(("copies","planned_copies","copies","planner"),("cents_per_copy","quoted_unit_price","USD_cents_per_copy","print-shop"))
def need(cond,why):
    if not cond:raise ValueError(why)
def stamp(d):return {"id":b.cid(d),**d}
def clock(day):
    need(type(day)is int and 1<=day<=8,"CUT_NOT_ENROLLED")
    return f"2027-03-{day:02d}T00:00:00Z"
def read(image,job,day):
    need(job in {"Alpha","Beta"} and image in {"tracked","legacy"},"NOT_ENROLLED")
    cut=clock(day);pinbytes=(D/"fixture/enrollment.json").read_bytes()
    need(hashlib.sha256(pinbytes).hexdigest()==PIN,"ENROLLMENT_CHANGED")
    pin=json.loads(pinbytes);need(pin["scope"]==SCOPE,"BOOK_NOT_ENROLLED")
    raw=(D/"fixture"/(image+".sqlite")).read_bytes();h=hashlib.sha256(raw).hexdigest()
    need(h==pin["images"][image],"SNAPSHOT_CHANGED")
    facts=[];visible=[]
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(raw);db.execute("PRAGMA query_only=ON");m=Memory(db=db);need(m.verify(),"NATIVE_SOURCE_CHAIN_INVALID")
        got=db.execute("SELECT row_id FROM runs WHERE job=? AND known_from<=? AND (known_until IS NULL OR known_until>?)",(job,cut,cut)).fetchall()
        need(len(got)==1,"NO_SINGLE_VISIBLE_JOB_ROW")
        for col,qty,unit,role in FIELDS:
            card=explain_cell(m,got[0][0],col,as_of=cut)
            need(card["status"]=="exact_source",f'{col}: {card["status"]}')
            original=card["supplier"]["source_id"]
            need(pin["roles"].get(original)==role and m.get(original)["origin"]==role,"SOURCE_ROLE_NOT_ENROLLED_FOR_FIELD")
            v=card["filed_value"];need(type(v) in (int,float) and 0<v<=2**53-1 and v==int(v),"POSITIVE_EXACT_INTEGER_REQUIRED")
            # Stable economic operand: the supplier and its literal occurrence, not an unrelated row amendment.
            f=stamp(dict(kind="pinned_filed_cell",quantity_type=qty,unit=unit,value=int(v),scope={"book":SCOPE,"job":job},
                       field=col,native=supplier(card),closed_image_sha256=h,role=role,temporal_meaning="native supplier seen time",))
            facts.append(f);visible.append(dict(column=col,value=int(v),row_id=got[0][0],row_source=card["row_version_source"],mode=card["mode"],
                                        original_source=original,attesting_row_id=card["supplier"]["attesting_row_id"]))
    return facts,visible

def supplier(card):return {"supplier":card["supplier"],"span":card["span"]}
def contract(day):
    cut=clock(day)
    def timing(xs):
        bound=max(x["native"]["supplier"]["source_seen_at"] for x in xs);need(bound<=cut,"FUTURE_OPERAND")
        return dict(clock="native_source_seen_at",known_bound=bound,requested_seen_at=cut,
                    effective_meaning="scenario estimate at the filed planning basis; not an actual payable or effective contract")
    def calc(xs):
        q,p=xs;need(all(x["kind"]=="pinned_filed_cell" and type(x["value"]) is int and x["value"]>0 for x in xs),"INVALID_PLANNING_OPERAND")
        return stamp(dict(kind="checked_computation",rule=RULE,scope=q["scope"],inputs=[x["id"] for x in xs],
                          input_types=[x["quantity_type"] for x in xs],value=q["value"]*p["value"],quantity_type=R,unit=U))
    return b.Contract(RULE,"multiply-positive-integer-quantity-by-quoted-unit-price/1",tuple((f[1],f[2]) for f in FIELDS),(R,U),(),timing,calc)
def make(image,job,day):
    xs,trace=read(image,job,day);nodes={x["id"]:x for x in xs};r,_=b.build(contract(day),[x["id"] for x in xs],nodes)
    return {"receipt":r,"nodes":nodes},trace
def show(packet,image,job,day):
    # Never take the current sources, metadata or economic type from cached presentation.
    r=b.reopen(b.enc(packet["receipt"]),{RULE:contract(day)},packet["nodes"],expected_type=R,expected_unit=U)
    fresh,trace=make(image,job,day)
    need(b.enc(fresh["receipt"])==b.enc(r),"DOES_NOT_MATCH_ENROLLED_NATIVE_FIELD_SUPPLIERS_AT_THIS_CUT")
    nodes=[fresh["nodes"][o["id"]] for o in r["operands"]]
    return dict(status="VERIFIED_FICTIONAL_PLANNING_CALCULATION",value_cents=r["value"],job=job,requested_seen_at=clock(day),
                unit=U,measure=R,receipt_id=r["id"],computed_node_id=r["upstream_receipt_id"],condition="all planned copies at cited price; excludes tax, fees and extras",
                operands=[dict(id=x["id"],field=x["field"],source=x["native"],read=t) for x,t in zip(nodes,trace)],
                payment_or_approval=False,independently_authenticated_source=False)
def main():
    p=argparse.ArgumentParser();p.add_argument("job",choices=["Alpha","Beta"]);p.add_argument("--day",type=int,required=True)
    p.add_argument("--image",default="tracked",choices=["tracked","legacy"]);p.add_argument("--cached",type=Path);a=p.parse_args()
    try:
        if a.cached:
            need(a.cached.stat().st_size<=48000,"CACHE_TOO_LARGE");packet=json.loads(a.cached.read_bytes(),object_pairs_hook=b.unique)
        else:packet,_=make(a.image,a.job,a.day)
        print(json.dumps(show(packet,a.image,a.job,a.day),indent=2));return 0
    except (ValueError,OSError,KeyError,TypeError) as e:
        print(json.dumps({"status":"WITHHELD","reason":str(e),"value_cents":None,"payment_or_approval":False}));return 2
if __name__=="__main__":raise SystemExit(main())
