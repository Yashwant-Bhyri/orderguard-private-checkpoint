"""One real SDK-to-disposable-receiver paper lifecycle. Run without arguments. No sockets or venue."""
import argparse
from dataclasses import asdict
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile
import uuid
from unittest.mock import patch

HERE=Path(__file__).resolve().parent; ROOT=HERE.parents[2]
sys.path.insert(0,str(ROOT/"python"))
from orderguard_guard.paper_attempt import Enrollment,read_original

ACTION=dict(symbol="SYN",side="buy",quantity=40,limit_price=10.0)
KEY="paper-original"; SHADOW=ROOT/"receiver/bridge/paper-v2-shadow.mjs"
def b(v):return json.dumps(v,sort_keys=True,separators=(",",":")).encode()
def sha(data):return hashlib.sha256(data).hexdigest()
def jread(p):return json.loads(p.read_bytes())
def newjson(p,v):
    with p.open("xb") as f:f.write(b(v));f.flush();os.fsync(f.fileno())
def workspace(arg):
    p=Path(arg).resolve(strict=True)
    if p.parent!=Path(os.environ.get("TMPDIR") or "/tmp").resolve() or not p.is_dir() or not p.name.startswith("og-same-paper-"):
        raise ValueError("private disposable rehearsal directory required")
    return p
def cfg(w):return Enrollment(**jread(w/"caller-enrollment.json"))
def native_ro(w):
    db=sqlite3.connect((w/"receiver.sqlite").as_uri()+"?mode=ro&immutable=1",uri=True)
    db.execute("PRAGMA query_only=ON");db.execute("PRAGMA trusted_schema=OFF");return db

def provision():
    from orderguard_guard.paper_attempt import provision as p
    w=Path(tempfile.mkdtemp(prefix="og-same-paper-")).resolve()
    mandate="demo-same-"+uuid.uuid4().hex
    ticket=p(w/"caller.sqlite",caller_id="paper-sdk-same-actor",tenant="DEMO",book="LAB-A",
             mandate_id=mandate,receiver_epoch="local:"+mandate,client_order_id=KEY,action=ACTION)
    newjson(w/"caller-enrollment.json",asdict(ticket))
    return w

def send(w):
    import httpx
    from orderguard_guard.paper_attempt import _capture
    from orderguard_guard.broker import OrderRouter,ReceiverPaperBroker,OutcomeUnconfirmed
    from orderguard_guard.receiver_client import Receiver
    ticket=cfg(w); calls=[]; witnessed_fault=[]
    def only_local(req):
        assert req.method=="POST" and str(req.url)=="https://paper-only.invalid/propose" and not calls
        payload=json.loads(req.content);calls.append(payload)
        # tsx resolves audited checkout code; dependencies come from this checkout or
        # its already installed sibling, not the network. No inherited API keys.
        paths=[ROOT/"node_modules",ROOT.parent/"orderguard"/"node_modules"]
        modules=next((p for p in paths if (p/"tsx").is_dir()),None)
        if not modules:raise RuntimeError("local native test dependencies unavailable")
        proc=subprocess.run(["node",str(HERE/"one_local_delivery.cjs"),str(w)],input=b(payload),capture_output=True,timeout=20,
             env={"PATH":os.environ.get("PATH",""),"NODE_PATH":str(modules),"TSX_DISABLE_CACHE":"1","TMPDIR":tempfile.gettempdir()})
        if proc.returncode!=75 or proc.stdout:raise RuntimeError("native fault was not observed: "+proc.stderr.decode()[:150])
        witnessed_fault.append("native_after_commit_before_reply")
        raise httpx.ReadTimeout("injected local paper return loss",request=req)
    with httpx.Client(transport=httpx.MockTransport(only_local),trust_env=False) as client:
        offline=Receiver("https://paper-only.invalid",client=client,retries=0)
        class AnchoredLocalPaperRoute:
            # The only downstream object is the hardwired mock above; no URL or sender injection.
            claim=None
            def propose_once(self,symbol,side,quantity,limit_price,*,client_order_id):
                self.claim=_capture(w/"caller.sqlite",ticket,client_order_id,
                                    dict(symbol=symbol,side=side,quantity=quantity,limit_price=limit_price))
                if self.claim!="new_anchor_committed":raise RuntimeError("previously captured; reconcile only")
                return offline.propose_once(symbol,side,quantity,limit_price,client_order_id=client_order_id)
        seam=AnchoredLocalPaperRoute()
        out=OrderRouter(ReceiverPaperBroker(seam)).route(ACTION,{"decision":"allow"},KEY)
        if not isinstance(out,OutcomeUnconfirmed):raise AssertionError("fixture expected unresolved SDK result")
    if seam.claim=="new_anchor_committed" and witnessed_fault!=["native_after_commit_before_reply"]:
        raise RuntimeError("the enrolled native after-commit fault was not observed; inspect, do not resend")
    return {"schema":"og.stitched-paper-send/1","sdk_outcome_type":type(out).__name__,"caller_capture":seam.claim,
            "original_client_order_id":KEY,"intent_instance":ticket.intent_instance,"receiver_epoch":ticket.receiver_epoch,
            "caller_store_incarnation":ticket.store_incarnation,"sdk_request_fingerprint":out.request_fingerprint,
            "native_fault_observed":witnessed_fault,"mock_transport_handoffs":len(calls),
            "transport_kind":"injected_HTTPX_MockTransport_to_local_native_ReceiverCore_stdin",
            "real_network_calls":0,"returned_order_receipt":None,"may_resend":False}

def seal(w):
    # A separate offline fixture custodian—not the request, model, or restored anchor—
    # pins the sole closed receiver. This is local storage trust, not issuer authentication.
    ticket=cfg(w);p=w/"receiver.sqlite"
    if p.is_symlink() or any(Path(str(p)+x).exists() for x in ("-wal","-shm","-journal")):raise ValueError("not a closed source")
    h=sha(p.read_bytes());db=native_ro(w)
    try:
        scope=db.execute("SELECT v FROM meta WHERE k='mandate_id'").fetchone()[0]
        seq,head=db.execute("SELECT seq,hash FROM events ORDER BY seq DESC LIMIT 1").fetchone()
        if scope!=ticket.mandate_id or (seq,db.execute("SELECT count(*) FROM orders").fetchone()[0])!=(1,1):
            raise ValueError("receiver does not match this single-attempt fixture")
    finally: db.close()
    sm={"v":"og-shadow-read-scope/1","tenant":ticket.tenant,"book":ticket.book,"mandate_id":scope,"snapshot_sha256":h}
    newjson(w/"read-scope.json",sm)
    closed={"receiver_epoch":ticket.receiver_epoch,"tenant":ticket.tenant,"book":ticket.book,"mandate_id":scope,
            "physical_sha256":h,"scope_map_sha256":sha(b(sm)),"native_head":{"seq":seq,"hash":head},
            "price_unit":"USD_per_SYN_unit","quantity_unit":"SYN_units","reservation_unit":"USD_cents",
            "origin":"closed_disposable_receiver_custodian","authority":False}
    newjson(w/"closure.json",closed)
    return closed

def observe(w,caller):
    if caller["status"]!="original_anchor_observed":raise ValueError("no caller anchor")
    a=caller["anchor"];e=a["enrollment"];c=jread(w/"closure.json")
    p=w/"receiver.sqlite";sm=w/"read-scope.json"
    if (any(c[k]!=e[k] for k in ("tenant","book","mandate_id","receiver_epoch"))
            or any(Path(str(p)+x).exists() for x in ("-wal","-shm","-journal")) or p.is_symlink()
            or sha(sm.read_bytes())!=c["scope_map_sha256"] or sha(p.read_bytes())!=c["physical_sha256"]):
        raise ValueError("closed source not bound")
    req={k:e[k] for k in ("tenant","book","mandate_id","client_order_id")};req.update(v="og-paper-shadow/1",action=a["action"])
    r=subprocess.run(["node",str(SHADOW),"--snapshot",str(p),"--sha256",c["physical_sha256"],"--read-scope",str(sm)],
                     input=b(req),capture_output=True,check=True,timeout=10)
    d=json.loads(r.stdout)
    if not (d["status"]=="observed" and d["request_id"]==e["client_order_id"] and d["new_effect"] is False
            and d["grants_authority"] is False and d["original_delivery"] is None
            and d["provenance"]["physical_sha256"]==c["physical_sha256"] and d["provenance"]["head"]==c["native_head"]
            and d["current_disposition"]["current_native_head"]==c["native_head"]):
        raise ValueError("unverified closed-source observation")
    db=native_ro(w);db.row_factory=sqlite3.Row
    try:
        rows=[dict(v) for v in db.execute('SELECT order_id AS orderId, client_order_id AS clientOrderId, '
            'symbol,side,quantity,limit_price AS limitPrice,status,fill_price AS fillPrice,notional_cents AS notionalCents FROM orders')]
    finally:db.close()
    act=a["action"]
    if len(rows)!=1:raise ValueError("not the single enrolled actor")
    row=rows[0]
    if not (row["orderId"]==d["current_disposition"]["order_id"]==d["original_economic_event"]["order_id"]
            and row["clientOrderId"]==e["client_order_id"] and
            (row["symbol"],row["side"],row["quantity"],row["limitPrice"])==(act['symbol'],act['side'],act['quantity'],act['limit_price'])
            and row["status"]==d["current_disposition"]["native_status"]=="held" and row["fillPrice"] is None
            and row["notionalCents"]==d["original_economic_event"]["notional_cents"]
            and sha(p.read_bytes())==c["physical_sha256"]):raise ValueError("material or state mismatch")
    return c,d,row

def recover(w):
    from orderguard_mcp import core
    try: ticket=cfg(w)
    except (ValueError,OSError,TypeError): ticket=None
    caller=read_original(w/"caller.sqlite",ticket);c=d=row=None
    try: c,d,row=observe(w,caller)
    except (ValueError,OSError,TypeError,KeyError,sqlite3.Error,subprocess.SubprocessError):pass
    class ReportRead:
        def snapshot(self):
            if not row:raise ConnectionError("no verified source at this read")
            return {"ledgerIntegrity":True,"orders":[dict(row)]}
    if row: draft=f"Order {row['orderId']} is held for review."
    elif caller["anchor"]:draft="I have the original paper request. I cannot verify its current paper disposition."
    else: draft="I cannot verify the original paper request or its current disposition."
    with (patch.object(core,"_S",core._State()),patch.object(core,"_receiver_factory",lambda _:ReportRead()),
          patch.dict(os.environ,{"ORDERGUARD_RECEIVER_URL":"https://paper-read-only.invalid"},clear=True)):
        report=core.check_owner_message(draft,final=False)
    if not report["ok"] or report["promises_recorded"]:raise AssertionError("unusable report check")
    return {"schema":"og.stitched-paper-recovery/1","caller":caller,"receiver":d,
            "closure":c,"material_observation":row,"owner_draft":draft,
            "report_check":{k:report[k] for k in ("verdict","book_source","evidence","order_state_checks","promises_recorded")},
            "original_ack":None,"venue_outcome":None,"remaining_working_units":None,"owner_delivery":None,"may_resend":False}

def child(op,w):
    return json.loads(subprocess.run([sys.executable,"-B",__file__,op,str(w)],capture_output=True,check=True).stdout)
def demo():
    w=provision()
    try:
        send_result=child("send",w);unknown=child("recover",w);child("seal",w);held=child("recover",w)
        assert send_result["mock_transport_handoffs"]==1 and unknown["caller"]==held["caller"]
        assert unknown["receiver"] is None and unknown["report_check"]["evidence"]["coverage"]=="none_decided"
        assert held["receiver"]["current_disposition"]["native_status"]=="held" and held["report_check"]["evidence"]["sentence_counts"]["supported"]==1
        return {"send":send_result,"unknown":unknown,"held":held}
    finally:
        # Only the exact disposable files created in this one fresh private temp
        # directory. Standalone new/send/recover/seal keep theirs for inspection.
        import shutil
        shutil.rmtree(w)

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("op",nargs="?",default="demo",choices=["demo","new","send","seal","recover"])
    p.add_argument("workspace",nargs="?");p.add_argument("--json",action="store_true")
    a=p.parse_args()
    if a.op=="new":print(str(provision()));return
    if a.op=="demo":
        r=demo()
        if not a.json:
            print("One paper request was locally delivered. The SDK received no confirmed outcome.")
            print("Before the closed receiver was available: "+r["unknown"]["owner_draft"])
            res=r["held"];print("After a fresh read of that same receiver: "+res["owner_draft"]+" $400 is recorded as reserved, not filled.")
            print("No resend, venue acknowledgment or owner delivery. The report is an unsent draft.")
            return
    else:
        if not a.workspace:p.error("supply the exact fixture directory printed by 'new'")
        r={"send":send,"seal":seal,"recover":recover}[a.op](workspace(a.workspace))
    print(json.dumps(r,sort_keys=True,indent=2))
if __name__=="__main__":main()
