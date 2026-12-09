"""Reader-only process checks over EXISTING synthetic native fixture snapshots; no creation of orders."""
import hashlib,json,shutil,sqlite3,subprocess,tempfile
from pathlib import Path
HERE=Path(__file__).resolve().parent
ROOT=HERE.parents[2];EXISTING=HERE.parent/"w1_g1_vertical_slice/artifacts-run2"
BASE={"v":"og-paper-shadow/1","tenant":"T","book":"A","mandate_id":"g1a-synthetic-A","client_order_id":"O1",
      "action":{"symbol":"SYN","quantity":6,"side":"buy","limit_price":100}}
def digest(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def direct(p):
    db=sqlite3.connect(p.as_uri()+"?mode=ro&immutable=1",uri=True)
    try:
        return {"events":db.execute("SELECT seq,type,order_id,hash FROM events ORDER BY seq").fetchall(),
                "orders":db.execute("SELECT client_order_id,status,notional_cents FROM orders ORDER BY seq").fetchall(),
                "held_cents":db.execute("SELECT coalesce(sum(notional_cents),0) FROM orders WHERE status='held'").fetchone()[0]}
    finally:db.close()
def go(p,scope,row,h=None,code=0,raw=None):
    cmd=["node",str(ROOT/"receiver/bridge/paper-v2-shadow.mjs"),"--snapshot",str(p),"--sha256",h if h is not None else digest(p)]
    if scope:cmd+=["--read-scope",str(scope)]
    s=subprocess.run(cmd,input=(raw or json.dumps(row))+"\n",capture_output=True,text=True,timeout=10)
    assert s.returncode==code,(s.returncode,s.stderr,s.stdout)
    if code!=0:
        assert not s.stdout;return json.loads(s.stderr.strip())
    z=json.loads(s.stdout);assert z["admission"]=="HOLD" and not z["new_effect"] and not z["grants_authority"]
    assert z["original_delivery"] is None and z["original_decision_response"] is None
    return z
def scope(p,room,r):
    f=room/("map-"+r["book"]+".json")
    f.write_text(json.dumps({**{k:r[k] for k in ("tenant","book","mandate_id")},"v":"og-shadow-read-scope/1","snapshot_sha256":digest(p)}))
    return f
cases=[]
def check(label,a,b):
    assert a==b,(label,a,b);cases.append(label)
with tempfile.TemporaryDirectory() as d:
    tmp=Path(d);a=tmp/"paper.sqlite";b=tmp/"paper-b.sqlite"
    shutil.copyfile(EXISTING/"paper.sqlite",a);shutil.copyfile(EXISTING/"paper-b.sqlite",b)
    beforeA, beforeB=direct(a),direct(b);ha,hb=digest(a),digest(b)
    ar=BASE; br={**BASE,"book":"B","mandate_id":"g1a-synthetic-B","action":{**BASE["action"],"quantity":4}}
    am=scope(a,tmp,ar);bm=scope(b,tmp,br)
    observed=go(a,am,ar);filled=go(b,bm,br);saved=json.loads((EXISTING/"result.json").read_text())
    x=observed["original_economic_event"];y=observed["current_disposition"]
    check("original created HELD event by actual native identity", [x["type"],x["notional_cents"],x["originally_reserved_cents"]],["held",60000,60000])
    check("now locally CANCELLED; not rewritten as original denial",[y["native_status"],y["order_residual_reserved_cents"]],["cancelled",0])
    check("legacy producer transcript comparison (not evidence of original delivery)",[saved["observations"]["native_seed"]["decisions"]["held"]["decision"],
          saved["observations"]["native_seed"]["decisions"]["held"]["ledgerEffect"],saved["observations"]["native_reopen"]["orders"][0]["status"]],["held",False,y["native_status"]])
    check("disjoint existing locally filled evidence",[filled["original_economic_event"]["type"],filled["current_disposition"]["native_status"]],["filled","filled"])
    for label,rr,mm in [("missing read association",ar,None),("wrong scope map",ar,bm),("untrusted tenant claim",{**ar,"tenant":"other"},am),("action conflict",{**ar,"action":{**ar["action"],"quantity":7}},am)]:
        o=go(a,mm,rr);check(label,[o["status"],o["original_economic_event"],o["current_disposition"]],["withheld",None,None])
    absent=go(a,am,{**ar,"client_order_id":"O2"})
    check("O2 had a legacy refusal in producer transcript, not recoverable from ledger absence",
          [saved["observations"]["native_seed"]["decisions"]["too_much"]["decision"],absent["reason"],absent["original_decision_response"],absent["current_disposition"]],
          ["denied","no_attributable_order_evidence",None,None])
    check("historical source cut + external acknowledged frontier not invented",
          [observed["historical_memory"]["commit_cut"],observed["acknowledged_frontier"],observed["original_delivery"]],["unavailable",None,None])
    check("mark freshness stays unavailable",observed["admission_dependencies"]["dynamic_quote_freshness"],"unsupported_numeric_mark")
    check("bad digest fails before any publish",go(a,am,ar,"0"*64,2)["reason"],"snapshot_sha256_mismatch")
    check("duplicate JSON keys refused, not silently last-wins",go(a,am,ar,code=2,raw=json.dumps(ar)[:-1]+',"book":"A"}')["reason"],"duplicate_json_key")
    check("action carrying extra caller authority refused",go(a,am,{**ar,"approved":True},code=2)["reason"],"invalid_envelope")
    wal=Path(str(a)+"-wal");wal.write_bytes(b"fixture-sidecar-only")
    check("even sidecar with matching main db digest refuses",go(a,am,ar,code=2)["reason"],"snapshot_has_sidecar_not_closed");wal.unlink()
    # Alter a clean disposable *copy*, NOT an order command; this is integrity-check sensitivity only.
    corrupt=tmp/"corrupt.sqlite";shutil.copyfile(b,corrupt)
    c=sqlite3.connect(str(corrupt));c.execute("PRAGMA journal_mode=DELETE");c.execute("UPDATE events SET payload='{}' WHERE seq=1");c.commit();c.close()
    closed=tmp/"corrupt-closed.sqlite";shutil.copyfile(corrupt,closed)
    check("even a repinned edited copy fails real native ledger replay",go(closed,None,br,code=2)["reason"],"native_ledger_integrity_failed")
    check("original A/B file bytes and raw consulted rows fully unchanged",[ha,hb,beforeA,beforeB],[digest(a),digest(b),direct(a),direct(b)])
    check("reader left zero journal/WAL/SHM files",any(Path(str(p)+s).exists() for p in (a,b) for s in ("-wal","-shm","-journal")),False)
report={"scope":"offline standalone read-only native module; not production /propose or /approve",
        "verified_cases":len(cases),"pass":True,"cases":cases,"legacy_fixtures_sha256":[ha,hb],
        "module_sha256":{s:digest(ROOT/s) for s in ("receiver/core/paper-v2-shadow.ts","receiver/bridge/paper-v2-shadow.mjs","receiver/core/ledger-verify.ts","receiver/core/valuation.ts")}}
print(json.dumps(report,indent=2))
