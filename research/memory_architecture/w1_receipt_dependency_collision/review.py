"""Read-only collision card. Local fixture attestation, not authority to pay or close an account."""
from pathlib import Path
from collections import defaultdict
from contextlib import closing
import argparse, hashlib,json,sqlite3,sys
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parents[2]/"python"))
from orderguard_memory.store import Memory
from orderguard_memory.locator import SourceSpan
from orderguard_guard.accountability import Ledger
F=D/"fixture"; ENROLL="cb010185c1a354aea0f1d68a2ed17f4ae1b125cdd71b0ba6b767c6cc9c56e031"
def sha(b):return hashlib.sha256(b).hexdigest()
def must(ok,error):
    if not ok:raise ValueError(error)
def load(cut):
    b=(F/"enrollment.json").read_bytes();must(sha(b)==ENROLL,"no enrolled fixture")
    p=json.loads(b);data={}
    for name in ("obligations.json","sources.sqlite"):
        data[name]=(F/name).read_bytes();must(sha(data[name])==p["pins"][name],"source pin mismatch")
    ledger=Ledger.loads(data["obligations.json"].decode()); archive=[]
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(data["sources.sqlite"]);db.execute("pragma query_only=on");m=Memory(db=db)
        must(m.verify(),"unverified log")
        coverage={i for (i,) in db.execute("select id from log")}
        must(coverage==set(p["allowed"]) and type(cut)==int and 3<=cut<=len(coverage),"unknown cut/coverage")
        for n,sid in db.execute("select n,id from log where n<=? order by n",(cut,)):
            doc=m.get(sid);raw=doc["body"]
            ptr=SourceSpan.pin(sid,"body",raw,0,len(raw.encode()))
            x=json.loads(ptr.resolve(sid,"body",raw))
            must(x["scope"]==p["scope"] and doc["origin"]==p["allowed"][sid],"wrong enrollment")
            archive.append((sid,p["allowed"][sid],x,{"native_n":n,"source_id":sid,"body_sha256":ptr.revision_sha256,
                            "utf8_bytes":[ptr.start_byte,ptr.end_byte]}))
    return ledger.open_items(),archive

def split_allocations(lines,dues,amount):
    """No reuse of a split-effect ID; all cents conserved. None means unresolved, not zero."""
    if not isinstance(lines,list) or not all(isinstance(l,dict) and set(l)=={"effect","duty","cents"}
           and isinstance(l["effect"],str) and l["effect"] and type(l["duty"]) is str and l["duty"] in dues
           and type(l["cents"]) is int and l["cents"]>0 for l in lines):return None
    if len({l["effect"] for l in lines})!=len(lines) or sum(l["cents"] for l in lines)!=amount:return None
    counts=defaultdict(int)
    for l in lines:counts[l["duty"]]+=l["cents"]
    return dict(counts) if all(v<=dues[k] for k,v in counts.items()) else None

def review(cut):
    bills,archive=load(cut);docs={s:(r,x) for s,r,x,_ in archive}
    groups=defaultdict(dict);evidence=defaultdict(list);refs={}
    for it in bills:
        must(it["kind"]=="obligation" and it["source"] in docs,"term missing")
        role,x=docs[it["source"]];must(role=="terms" and x["duty"]==it["id"] and type(x["due_cents"]) is int and x["due_cents"]>0,"bad term")
        groups[(x["scope"],x["currency"],x["payee"],x["candidate_payment"])][it["id"]]=x["due_cents"]
    for sid,role,x,ptr in archive:
        refs[sid]=ptr
        if role!="terms":
            key=(x["scope"],x["currency"],x["payee"],x["payment"])
            evidence[key].append((sid,role,x))
    cards=[];payments=[]
    for key,dues in groups.items():
        entries=evidence[key];bank=[(sid,x) for sid,r,x in entries if r=="bank"];alloc=[(sid,x) for sid,r,x in entries if r=="allocation"]
        attested={(b["amount_cents"], b["final"]) for _,b in bank if type(b["amount_cents"]) is int and b["amount_cents"]>0 and type(b["final"]) is bool}
        status="UNRESOLVED_BANK_EFFECT"; req="Reconcile the final bank effect and its amount."; by_duty={}; amount=None; final=False
        if len(attested)==1 and all(type(b["amount_cents"]) is int and type(b["final"]) is bool and b["amount_cents"]>0 for _,b in bank):
            amount,final=next(iter(attested))
            if final:
                status="UNRESOLVED_ALLOCATION";req="Obtain an issuer-linked remittance breakdown; no amount may be assigned from a citation alone."
                # One complete, unambiguous remittance instruction; duplicates of identical lines are harmless.
                shapes={json.dumps(x["lines"],sort_keys=True) for _,x in alloc}
                if len(shapes)==1:
                    counts=split_allocations(json.loads(next(iter(shapes))),dues,amount)
                    if counts is not None:status="BOUND_SPLIT";by_duty=counts;req="Review evidenced allocation against the original open item."
                    else: status="UNRESOLVED_ALLOCATION_CONFLICT"; req="Resolve invalid split identity, amount or duty before assigning any part."
        for duty,due in dues.items():
            assigned=by_duty.get(duty,0) if status=="BOUND_SPLIT" else None
            cards.append(dict(duty=duty,native_status="open",due_cents=due,assigned_cents=assigned,
                evidence_status=("EVIDENCED_FULL" if assigned==due else "EVIDENCED_PARTIAL_OR_ZERO") if assigned is not None else status,
                linked_payment=key[-1],next_read=req))
        payments.append(dict(scoped_effect=list(key),candidate_duties=list(dues),distinct_effects=1 if amount is not None and final else None,
                        final_face_cents=amount if amount is not None and final else None,
                        eligible_bank_sources=[s for s,_ in bank],eligible_allocation_sources=[s for s,_ in alloc],
                        ignored_desk_sources=[s for s,r,_ in entries if r=="desk_note"],status=status))
    return dict(known_through=cut,cards=cards,payment_groups=payments,visible_source_pointers=refs,may_close=False,may_pay=False)

if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("--cut",type=int,required=True)
    print(json.dumps(review(p.parse_args().cut),indent=2))
