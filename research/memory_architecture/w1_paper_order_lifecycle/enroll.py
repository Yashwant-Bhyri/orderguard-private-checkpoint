"""Rebuild the labeled stream from explicit authored fictional events; never executes or dispatches anything."""
from pathlib import Path
import hashlib,json,sqlite3
HERE=Path(__file__).resolve().parent
def wire(x):return json.dumps(x,sort_keys=True,separators=(",",":"),ensure_ascii=True).encode()
def h(x):return hashlib.sha256(x).hexdigest()
REQ={"v":"og-paper-shadow/1","tenant":"DEMO","book":"A","mandate_id":"demo-lifecycle-A","client_order_id":"paper-40","action":{"symbol":"SYN","side":"buy","quantity":40,"limit_price":10}}
DBPIN="6f8a7ecd2da55d44e108cd9a0a4724cb81f900f7f6bb098c51198b96fb078f34"
def binding(row,event):
    return {"tenant":"DEMO","book":"A","mandate_id":"demo-lifecycle-A","client_order_id":"paper-40","native_order_id":row[0],
            "native_action_sha256":row[1],"native_creation_sha256":event,"fixture_receiver":"execution-sim/R1","fixture_order_incarnation":"sim-order/1"}
def build():
    db=HERE/"fixture/held.sqlite";assert h(db.read_bytes())==DBPIN
    c=sqlite3.connect(db.as_uri()+'?mode=ro&immutable=1',uri=True)
    try:bind=binding(c.execute("SELECT order_id,action_hash FROM orders WHERE client_order_id='paper-40'").fetchone(),c.execute("SELECT hash FROM events WHERE seq=1").fetchone()[0])
    finally:c.close()
    rows=[]
    def event(kind,source,effect,valid,**fields):
        rows.append(dict(v="og-paper-lifecycle/1",known_seq=len(rows)+1,occurrence=f"obs-{len(rows)+1:02}",binding=bind,source=source,
                         fact=dict(type=kind,effect_id=effect,effective_tick=valid,**fields)))
    event("unknown_ack","transport","attempt-A",10)
    event("accepted","order_register","ACK1",11,units=40)
    event("fill","execution_register","E1",12,units=20)
    event("fill","execution_register","E2",13,units=19)
    event("fill","execution_register","E1",12,units=20)
    event("cancel_requested","transport","CR1",14)
    event("cancel_confirmed","order_register","CX1",15,units=1)
    event("fill_corrected","execution_register","FIX-E2",13,revises="E2",units=18)
    event("fill","execution_register","E1",12,units=21)
    return rows
if __name__=="__main__":
    import sys
    out=Path(sys.argv[1]);out.mkdir(exist_ok=False)
    (out/"events.jsonl").write_bytes(b"".join(wire(row)+b"\n" for row in build()))
    (out/"scope.json").write_bytes(wire({**{k:REQ[k] for k in ["tenant","book","mandate_id"]},"v":"og-shadow-read-scope/1","snapshot_sha256":DBPIN})+b"\n")
