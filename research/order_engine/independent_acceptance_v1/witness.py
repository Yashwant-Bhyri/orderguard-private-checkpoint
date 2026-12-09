"""Independent read-only capture of the frozen native identity anchor; no candidate imports."""
import hashlib
import json
import sqlite3
from pathlib import Path

FIXTURE = Path(__file__).resolve().parents[2] / "memory_architecture/w1_paper_order_lifecycle/fixture/held.sqlite"
EXPECTED = "6f8a7ecd2da55d44e108cd9a0a4724cb81f900f7f6bb098c51198b96fb078f34"

def snapshot():
    sha = hashlib.sha256(FIXTURE.read_bytes()).hexdigest()
    if sha != EXPECTED:
        raise ValueError("different native identity anchor; verify it separately")
    with sqlite3.connect(FIXTURE.as_uri()+"?mode=ro&immutable=1",uri=True) as db:
        db.row_factory = sqlite3.Row
        orders = [dict(r) for r in db.execute("select order_id,client_order_id,action_hash,quantity,status,fill_price,seq from orders order by seq")]
        events = [dict(r) for r in db.execute("select seq,type,order_id,payload from events order by seq")]
    if not (len(events)==len(orders)==1 and orders[0]["order_id"]==events[0]["order_id"]
            and orders[0]["quantity"]==40 and orders[0]["status"]==events[0]["type"]=="held"
            and orders[0]["fill_price"] is None and json.loads(events[0]["payload"])["quantity"]==40):
        raise ValueError("native anchor disagrees with predeclared paper case")
    return {"sha256":sha,"orders":orders,"events":events,"boundary":"native paper anchor only; no venue status"}

if __name__=="__main__":
    print(json.dumps(snapshot(),sort_keys=True,indent=2))
