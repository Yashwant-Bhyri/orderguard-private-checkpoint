"""Inspect retained graph inventory, ranked candidates, or exact bounded local context; no side effects."""
import argparse,sys
from pathlib import Path
from graph import *
HERE=Path(__file__).resolve().parent
def loadgraph(path):
    need(path.is_file() and path.stat().st_size<=8*1024*1024,"only_bounded_local_graphs")
    return parse(path.read_bytes())
def finding(r,key):
    nodes=r["packet"].get("mandatory_nodes",[])
    return next((n.get("literal") for n in nodes if n["key"]==key),None)
def demo(d,budget,query):
    g=Graph(d)
    a0=g.compile("T/A","review-ticket",50,10,query,budget)
    a1=g.compile("T/A","review-ticket",50,20,query,budget)
    b=g.compile("T/B","review-ticket",50,20,query,budget)
    small=g.compile("T/A","review-ticket",50,20,query,512)
    need(all(r["packet"]["status"]=="CONTEXT_READY" for r in (a0,a1,b)),"budget too small for worked flow; inspect --layer packet instead")
    for name,r in [("A before its correction",a0),("A after its correction",a1),("B (separate action, same B cut throughout)",b)]:
        amount=next(n for n in r["packet"]["mandatory_nodes"] if n["key"]=="original-cents")["value"]
        f=finding(r,"span/desk-finding")
        print(f"{name}: ${amount/100:.2f} paper record; desk finding {f}. "+("Internal close recommendation can be drafted." if f=="MATCHED" else "Ask operations; keep the ticket open."))
    print(f"\nA's latest packet: {a1['mandatory_nodes']} mandatory nodes, {a1['packet_bytes']} UTF-8 bytes including any optional context. The packet is for review, not authority.")
    print("Highest-ranked candidates:",", ".join(x["key"] for x in a1["candidates"])+".")
    print("The user declaration, review obligation, scoped amount, exact finding and its provenance travel with the proposal even when not in that shortlist.")
    print("Tool/dashboard and cached-summary snippets, if included, are marked untrusted in their own section; they cannot replace an exact finding.")
    print(f"At 512 bytes: {small['packet']['status']} ({small['packet']['reason']}); no partial facts promoted. No notifications, tickets, orders or funds changed.")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--graph",type=Path,default=HERE/"retained.json");p.add_argument("--scope",default="T/A");p.add_argument("--action",default="review-ticket")
    p.add_argument("--valid",type=int,default=50);p.add_argument("--known",type=int,default=20);p.add_argument("--bytes",type=int,default=7500);p.add_argument("--top",type=int,default=4)
    p.add_argument("--query",default="dashboard desk match ticket review");p.add_argument("--layer",choices=["story","retained","candidates","packet","report"],default="story");a=p.parse_args()
    try:
        d=loadgraph(a.graph)
        if a.layer=="story":demo(d,a.bytes,a.query)
        elif a.layer=="retained":
            g=Graph(d)
            need(tok(a.scope),"invalid_scope")
            inv={"scope":a.scope,"view":"retained inventory, all revisions in scope; not as-of retrieval or prompt",
                 "sources":[{"id":s["id"],"sha256":s["sha256"],"role":s["role"],"source_bytes":len(s["body"].encode())} for s in d["sources"] if s["scope"]==a.scope],
                 "nodes":[{k:n[k] for k in ("id","kind","key","revision","deps","valid_from","valid_until","known_from","known_until")} for n in d["nodes"] if n["scope"]==a.scope]}
            print(wire(inv).decode())
        else:
            result=Graph(d).compile(a.scope,a.action,a.valid,a.known,a.query,a.bytes,a.top)
            value=result["candidates"] if a.layer=="candidates" else result["packet"] if a.layer=="packet" else result
            # Packet layer is *exactly* the canonical bytes counted/digested, no extra newline.
            sys.stdout.buffer.write(wire(value)+(b"" if a.layer=="packet" else b"\n"))
    except (ValueError,TypeError,KeyError,UnicodeError,OSError) as e:
        print(json.dumps({"status":"input_unavailable","execution_authority":False,"reason":str(e)}),file=sys.stderr);raise SystemExit(2)
