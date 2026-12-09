"""Use the operator entry point and inspect native/effect evidence separately. This isn't independent review."""
import hashlib,json,sqlite3,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent; DB=HERE/"fixture/held.sqlite";TAPE=HERE/"fixture/tape/events.jsonl"
def H(x):return hashlib.sha256(x).hexdigest()
def capture(case):
    return json.loads(subprocess.check_output([sys.executable,"-B",str(HERE/"inspect_order.py"),"--case",case,"--json"]))
def main():
    before=H(DB.read_bytes());tape=TAPE.read_bytes()
    c=sqlite3.connect(DB.as_uri()+"?mode=ro&immutable=1",uri=True)
    try:
        db=c.execute("SELECT quantity,status,action_hash,order_id FROM orders WHERE client_order_id='paper-40'").fetchone()
        ev=c.execute("SELECT seq,hash FROM events").fetchall()
    finally:c.close()
    last=capture("conflict");assert db[:2]==(40,"held") and len(ev)==1
    assert last["scope"]["native_action_sha256"]==db[2] and last["scope"]["native_order_id"]==db[3]
    assert last["scope"]["native_creation_sha256"]==ev[0][1]
    exp=[
        ("unknown-ack",None,None,None),("accepted",None,None,None),("first-fill",20,None,20),
        ("partial",39,None,1),("replay",39,None,1),("cancel-requested",39,None,1),
        ("cancel-confirmed",39,1,0),("corrected",38,1,1),("conflict",None,1,None)]
    for i,(case,filled,cancel,residual) in enumerate(exp,1):
        r=capture(case);v=r["current"];assert (v["executed_units"],v["explicitly_cancelled_units"],v["unclassified_units"])==(filled,cancel,residual),case
        assert r["history"]==last["history"][:i] and len(r["history"])==i
        assert r["read_only_reconciliations"]==1 and not any(r[k] for k in ("new_submissions","new_cancellations","applied_ledger_mutations","authorizes_trade"))
        w=r["history"][-1]["source_evidence"];a,b=w["bytes"];assert H(tape[a:b])==w["sha256"]
        o=json.loads(tape[a:b]);assert o["known_seq"]==i and o["binding"]==r["scope"]
    assert H(DB.read_bytes())==before and not any(Path(str(DB)+suffix).exists() for suffix in ("-wal","-shm","-journal"))
    assert last["history"][1]["view"]["observed_execution_units"]==0 and last["history"][1]["view"]["arithmetic_unfilled_units"] is None
    assert last["history"][3]["view"]["known_working_units"] is None and last["current"]["last_consistent"]["executed_units"]==38
    print("9/9 operator cuts; exact event/identity/provenance; earlier views replay unchanged; zero new submissions, unchanged native snapshot.")
if __name__=="__main__":main()
