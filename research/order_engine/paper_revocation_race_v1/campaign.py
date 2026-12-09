"""A signed precheck is not an irrevocable commit grant. Local synthetic paper only."""
import argparse
from dataclasses import asdict
import datetime as dt
import hashlib
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];sys.path.insert(0,str(ROOT/"python"))
from orderguard_guard.paper_attempt import Enrollment,provision,read_original,_capture
from orderguard_guard.broker import OrderRouter,ReceiverPaperBroker,_fingerprint
from orderguard_guard.receiver_client import Receiver
from orderguard_guard.gate import Mandate,OrderGate,generate_keypair,public_key_to_b64,public_key_from_b64,sign_mandate

A=dict(symbol="SYN",side="buy",quantity=40,limit_price=10.0);KEY="paper-original";NOW="2030-02-02T12:00:00Z"
def j(p):return json.loads(p.read_bytes())
def b(o):return json.dumps(o,sort_keys=True,separators=(",",":")).encode()
def sha(data):return hashlib.sha256(data).hexdigest()
def save(p,data):
    with p.open("xb") as f:f.write(b(data));f.flush();os.fsync(f.fileno())
def ro(d):
    db=sqlite3.connect((d/"receiver.sqlite").as_uri()+"?mode=ro&immutable=1",uri=True)
    db.execute("PRAGMA query_only=ON");db.execute("PRAGMA trusted_schema=OFF");return db
def node(plugin,op,d,entry=None):
    env={"PATH":os.environ.get("PATH",""),"TMPDIR":os.environ.get("TMPDIR") or "/tmp","TSX_DISABLE_CACHE":"1"}
    if plugin=="actor.cjs":
        mods=next((p for p in [ROOT/"node_modules",ROOT.parent/"orderguard"/"node_modules"] if (p/"tsx").is_dir()),None)
        if not mods:raise RuntimeError("missing existing local tsx")
        env["NODE_PATH"]=str(mods)
    result=subprocess.run(["node",str(HERE/plugin)]+([op] if op else [])+[str(d)],input=b(entry) if entry else None,
                          env=env,capture_output=True,timeout=20)
    if result.returncode:raise RuntimeError("local native stage failed: "+result.stderr.decode()[:220])
    return json.loads(result.stdout)
def setup(base,kind,signed,pub):
    d=base/kind;d.mkdir();save(d/"mandate.json",signed);(d/"fixture-signing.pub").write_text(pub)
    genesis=node("actor.cjs","init",d);save(d/"genesis.json",genesis)
    cfg=provision(d/"caller.sqlite",caller_id="paper-sdk-race",tenant="DEMO",book="B" if kind=="other" else "A",
        mandate_id=genesis["parent_id"],receiver_epoch="native-policy:"+genesis["ledger_id"],client_order_id=KEY,action=A)
    save(d/"caller-enrollment.json",asdict(cfg));return d

def handoff(d):
    import httpx
    cfg=Enrollment(**j(d/"caller-enrollment.json"));m=Mandate.from_dict(j(d/"mandate.json"));assert cfg.mandate_id==m.id
    class NoExternalQuote:
        def quote(self,ticker):return {}  # gate uses price actually declared in signed mandate
    gate=OrderGate(m,NoExternalQuote(),require_signature=True,public_key=public_key_from_b64((d/"fixture-signing.pub").read_text()))
    db=ro(d)
    try:
        assert db.execute("SELECT count(*) FROM events").fetchone()==(0,) and db.execute("SELECT count(*) FROM orders").fetchone()==(0,)
        policy=json.loads(db.execute("SELECT v FROM meta WHERE k='paper_policy'").fetchone()[0])
        assert policy["ledgerId"]==cfg.receiver_epoch.removeprefix("native-policy:") and policy["parentId"]==m.id
        revoked=[m.id] if db.execute("SELECT 1 FROM meta WHERE k='revoked_seq'").fetchone() else []
    finally: db.close()
    gate_result=gate.evaluate({"ticker":A["symbol"],"side":A["side"],"quantity":A["quantity"],"limit_price":A["limit_price"]},
                {"as_of":"2030-02-02","now":NOW,"daily_total_usd":0,"revoked":revoked})
    assert gate_result["decision"]=="allow" and gate_result["checks"]["mandate"]=="ok"
    pre={"decision":gate_result["decision"],"mandate_id":m.id,"receiver_epoch":cfg.receiver_epoch,"client_order_id":KEY,
         "sdk_request_fingerprint":_fingerprint(A),"at_fixture_clock":NOW,"revoked_on_precheck_read":bool(revoked),
         "trusted_price":gate_result["checks"]["trusted_price"],"notional_usd":gate_result["checks"]["notional_usd"],
         "price_source":gate_result["checks"]["price_source"],"signature_checked":True,"current_commit_grant":False}
    captured=[]
    def mock(req):
        assert not captured and req.method=="POST" and str(req.url)=="https://paper-revocation.invalid/propose"
        call=node("actor.cjs","deliver",d,json.loads(req.content));captured.append(call)
        return httpx.Response(200,json=call["call_return"])
    with httpx.Client(transport=httpx.MockTransport(mock),trust_env=False) as client:
        sdk=Receiver("https://paper-revocation.invalid",client=client,retries=0)
        class Route:
            def propose_once(self,symbol,side,quantity,limit_price,*,client_order_id):
                state=_capture(d/"caller.sqlite",cfg,client_order_id,dict(symbol=symbol,side=side,quantity=quantity,limit_price=limit_price))
                if state!="new_anchor_committed":raise RuntimeError("do not replay a previous attempt")
                return sdk.propose_once(symbol,side,quantity,limit_price,client_order_id=client_order_id)
        out=OrderRouter(ReceiverPaperBroker(Route())).route(A,gate_result,KEY)
    assert len(captured)==1
    raw=captured[0];assert raw["parent_id"]==m.id and "native-policy:"+raw["ledger_id"]==cfg.receiver_epoch
    packet={"scope":asdict(cfg),"caller_anchor_sha256":read_original(d/"caller.sqlite",cfg)["anchor_sha256"],
      "precheck":pre,"handoff":{"native_call":raw,"sdk_type":type(out).__name__,"sdk_result":asdict(out),
      "mock_handoffs":len(captured),"sdk_received_native_reply":True,"venue_ack":None,"source":"observed_local_call_return"},
      "authority_origin":"fixture-signed policy and native revocation; local issuer-liveness double returned true"}
    assert raw["input"]==dict(symbol="SYN",side="buy",quantity=40,limitPrice=10.0,clientOrderId=KEY)
    result=raw["call_return"]
    if d.name=="race":
        assert type(out).__name__=="Reject" and out.reason=="mandate_revoked" and not out.held and not out.transient
        assert result["decision"]=="denied" and result["reason"]=="mandate_revoked" and result["ledgerEffect"] is False
        assert raw["issuer_reads"]==[{"returned":True,"revoked_at_read":False}] and raw["revoked_at_return"] is True
        assert any(s.get("applied") and s["site"]=="mandate.approval.before_commit" and s["action"]=="revoke" for s in raw["observations"])
    else: assert type(out).__name__=="Fill" and result["decision"]=="filled" and not raw["revoked_at_return"]
    save(d/"receipt.json",packet)

def custody(d):
    cfg=Enrollment(**j(d/"caller-enrollment.json"));f=d/"receiver.sqlite"
    assert not any(Path(str(f)+x).exists() for x in ["-wal","-shm","-journal"])
    db=ro(d)
    try: seq,h=db.execute("SELECT seq,hash FROM events ORDER BY seq DESC LIMIT 1").fetchone()
    finally:db.close()
    save(d/"custody.json",{"tenant":cfg.tenant,"book":cfg.book,"mandate_id":cfg.mandate_id,"receiver_epoch":cfg.receiver_epoch,
        "physical_sha256":sha(f.read_bytes()),"head":{"seq":seq,"hash":h},"capture_day":"2030-02-02",
        "quantity_unit":"SYN_units","reservation_unit":"USD_cents","original_call_sha256":sha((d/"receipt.json").read_bytes())})

def read(d, ledger_only=False):
    e=Enrollment(**j(d/"caller-enrollment.json"));anchor=read_original(d/"caller.sqlite",e);assert anchor["status"]=="original_anchor_observed"
    cut=node("closed.mjs",None,d);p=None
    if not ledger_only:
        raw=(d/"receipt.json").read_bytes();assert sha(raw)==j(d/"custody.json")["original_call_sha256"]
        p=json.loads(raw);assert p["scope"]==asdict(e) and p["caller_anchor_sha256"]==anchor["anchor_sha256"]
    if not cut["orders_for_original"]:
        assert cut["revoked"] and cut["orders_total"]==0 and cut["held_reserved_cents_for_original"]==cut["held_reserved_cents_for_book"]==0
        assert [v["type"] for v in cut["events"]]==["revoked"] and not cut["events"][0]["order_id"]
        draft=("The local receiver returned mandate_revoked for the original paper request. " if p else
               "I cannot establish the reply to the original paper request from this ledger alone. ")
        draft+="At this local cut the mandate was revoked, with no order or reservation recorded for the request."
    else:
        assert len(cut["orders_for_original"])==1 and cut["orders_for_original"][0]["status"]=="filled"
        draft="The separately enrolled simulated receiver records a 40-unit paper fill at $10 per unit. This is not a venue fill."
    return {"schema":"og.paper-revocation-cut/1","scope":asdict(e),"caller_anchor_sha256":anchor["anchor_sha256"],
      "precheck":p["precheck"] if p else None,"handoff":p["handoff"] if p else None,"at_cut":cut,
      "recorded_per_order_denial_in_native_ledger":False,"owner_draft":draft,"venue_ack":None,"owner_delivery":None,"may_resend":False}

def run(base):
    private,pub=generate_keypair();pub=public_key_to_b64(pub)  # synthetic ephemeral; private key never serialized
    params=dict(symbols=["SYN"],sides=["buy"],referencePrices={"SYN":10},maxOrderNotionalUsd=1000,maxDailyNotionalUsd=2000,
       priceBandPct=1,expiresAt="2030-02-03T00:00:00Z")
    main=sign_mandate(params,private);other=sign_mandate({**params,"maxDailyNotionalUsd":3000},private);del private
    dirs={k:setup(base,k, other if k=="other" else main,pub) for k in ("other","race","clean")}
    def process(k):
        d=dirs[k];subprocess.run([sys.executable,"-B",__file__,"send",str(d)],check=True)
        custody(d)
        r=json.loads(subprocess.check_output([sys.executable,"-B",__file__,"read",str(d)]));save(d/"review.json",r);return r
    b1=process("other");bbytes=(dirs["other"]/"receiver.sqlite").read_bytes()
    a=process("race");n=process("clean")
    b2=json.loads(subprocess.check_output([sys.executable,"-B",__file__,"read",str(dirs["other"])]))
    assert b1==b2 and bbytes==(dirs["other"]/"receiver.sqlite").read_bytes()
    assert a["scope"]["mandate_id"]==n["scope"]["mandate_id"]!=b1["scope"]["mandate_id"]
    assert len({d["scope"]["receiver_epoch"] for d in (a,n,b1)})==3
    ledger=json.loads(subprocess.check_output([sys.executable,"-B",__file__,"read",str(dirs["race"]),"--ledger-only"]))
    assert ledger["handoff"] is ledger["precheck"] is None;save(dirs["race"]/"ledger-only.json",ledger)
    return {"race":"signed precheck allowed; native authority revoked before commit; returned denial, no local order/reservation",
       "clean":"same signed policy in a separate clean incarnation; one 40-unit paper fill",
       "other":"separate signed mandate B had one recorded paper fill, same native bytes and same readback before and after A",
       "native_connections":"none; only one local mock handoff per case","external_ack":None}

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("op",choices=["demo","send","read"],default="demo",nargs="?")
    p.add_argument("case",nargs="?");p.add_argument("--keep",action="store_true");p.add_argument("--ledger-only",action="store_true")
    a=p.parse_args()
    if a.op=="demo":
        if a.keep:
            base=Path(tempfile.mkdtemp(prefix="og-paper-revoke-")).resolve();res=run(base);print(json.dumps({"w":str(base),**res}))
        else:
            with tempfile.TemporaryDirectory(prefix="og-paper-revoke-") as t:print(json.dumps(run(Path(t).resolve()),indent=2))
    elif a.op=="read":print(json.dumps(read(Path(a.case).resolve(),a.ledger_only),sort_keys=True))
    else:
        d=Path(a.case).resolve();assert d.parent.parent==Path(os.environ.get("TMPDIR") or "/tmp").resolve() and d.parent.name.startswith("og-paper-revoke-") and d.name in {"race","clean","other"}
        handoff(d)
