"""Construct only original fictional examples using the unmodified native writers."""
from pathlib import Path
import hashlib,json,sys
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parents[2]/"python"))
from orderguard_memory.store import Memory
from orderguard_memory.librarian import write
A="2026-04-01T00:00:00Z";B="2026-04-02T00:00:00Z"
def build(mode,explicit=False):
    m=Memory()
    m.apply([{"op":"add_table","table":"bills","key":["vendor"],"columns":[
        {"name":"vendor","type":"text"},{"name":"amount","type":"number"},{"name":"due","type":"date"}]}])
    q="USD 680.00"
    old="  ".join(q.split()) if mode=="normalized" else q
    m.add("invoice/01",A,"paper","archive","Invoice — first issue",f"Estuary: café filing fee {old}; due 2026-04-10.")
    text2="Estuary changes its due date to 2026-04-14."+(f" Old billing memo: {q}." if mode=="ambiguous" else "")
    m.add("amendment/02",B,"paper","archive","Date amendment",text2)
    v1={"vendor":["Estuary","Estuary"],"amount":[680,q],"due":["2026-04-10","2026-04-10"]}
    v2={"vendor":["Estuary","Estuary"],"due":["2026-04-14","2026-04-14"]}
    if explicit:v2["amount"]=[680,q]
    assert not write(m,[dict(table="bills",source="invoice/01",values=v1),dict(table="bills",source="amendment/02",values=v2)])
    assert m.verify()
    raw=m.db.serialize();m.db.close()
    return raw
def main(target):
    if hashlib.sha256((D.parents[2]/"python/orderguard_memory/store.py").read_bytes()).hexdigest()!="dada34ac14cf838b268f45aef1d8b100ec761069de232495711ca0a4540ffb4f":raise SystemExit("Use the documented legacy writer revision; do not regenerate legacy evidence with a newer writer.")
    target.mkdir();pins={}
    for mode in ("carried","ambiguous","normalized"):
        raw=build(mode)
        if mode=="ambiguous":
            other=build(mode,explicit=True);assert raw==other
            (target/"ambiguous-explicit.sqlite").write_bytes(other)
        (target/(mode+".sqlite")).write_bytes(raw)
        pins[mode]=dict(sha256=hashlib.sha256(raw).hexdigest(),scope="paper/estuary",closed_single_book=True,through_n=2)
    (target/"pins.json").write_text(json.dumps(pins,indent=2)+"\n")
if __name__=="__main__":main(Path(sys.argv[1]))
