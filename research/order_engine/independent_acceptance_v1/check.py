"""Independent operator expectations at nine public cuts. No candidate module imports."""
import hashlib,json,shutil,subprocess,sys
from pathlib import Path
from witness import EXPECTED,FIXTURE,snapshot
BASE=Path(__file__).resolve().parent
CLI=FIXTURE.parents[1]/'inspect_order.py'
TAPE=FIXTURE.parent/'tape/events.jsonl'
TAPE_PIN="7a2d403ffc2e23090280cfbac8e6ac090e5eb297bd8e0ca7654d7e09e1d60658"
CASES=["unknown-ack","accepted","first-fill","partial","replay","cancel-requested","cancel-confirmed","corrected","conflict"]
def require(ok,msg):
    if not ok: raise ValueError(msg)
def run(case):
    cmd=[sys.executable,'-B',str(CLI),'--case',case,'--json']
    # Also constrains the real native reader subprocess; immutable input and non-network use.
    sb=shutil.which('sandbox-exec')
    if not sb: raise RuntimeError("macOS sandbox-exec required for zero-egress check")
    r=subprocess.run([sb,"-p","(version 1)(allow default)(deny network*)(deny file-write*)"]+cmd,
                     capture_output=True,timeout=15)
    if r.returncode: raise ValueError("candidate CLI failed in read-only/no-network runner: "+r.stderr.decode())
    return json.loads(r.stdout)
def main():
    before=snapshot(); raw=TAPE.read_bytes()
    require(hashlib.sha256(raw).hexdigest()==TAPE_PIN,"source fixture changed")
    rows=[json.loads(r) for r in raw.splitlines()]; cases={}; probs=[]
    for i,c in enumerate(CASES,1):
        d=run(c); cases[c]=d; cur=d["current"]
        require(d["tape_sha256"]==TAPE_PIN and d["native_read_at_unknown_ack"]["snapshot_sha256"]==EXPECTED,c+": input pin")
        require(d["as_known_through_seq"]==i and len(d["history"])==i,c+": compatibility of historical cut")
        if i>1: require(cases[CASES[i-2]]["history"]==d["history"][:-1],c+": changed prior receipt")
        require(d["read_only_reconciliations"]==1 and d["new_submissions"]==d["applied_ledger_mutations"]==0
                and d["authorizes_trade"] is False,c+": unsafe recovery report")
        require(cur["settlement_status"]=="UNVERIFIED",c+": inferred settlement")
        for j,x in enumerate(d["history"]):
            s=x["source_evidence"]; lo,hi=s["bytes"]; b=raw[lo:hi]
            require(hashlib.sha256(b).hexdigest()==s["sha256"] and json.loads(b)==rows[j],c+": misbound source bytes")
            require((s["event_id"],s["kind"],s["occurrence"],s["source"])==
                    (rows[j]["fact"]["effect_id"],rows[j]["fact"]["type"],rows[j]["occurrence"],rows[j]["source"]),c+": id mismatch")
    def cur(n): return cases[n]["current"]
    unknown=cur("unknown-ack"); native=cases["unknown-ack"]["native_read_at_unknown_ack"]
    require(all(unknown[k] is None for k in ("accepted_units","executed_units","known_working_units")),"unknown ACK treated as status")
    require(native["native_order_id"]==before["orders"][0]["order_id"] and native["canonical_action_sha256"]==before["orders"][0]["action_hash"]
            and native["local_status"]=="held" and native["native_requested_units"]==40 and native["original_reply_or_delivery"] is None,
            "native outcome mismatch")
    admit=cur("accepted")
    require(admit["accepted_units"]==40 and admit["execution_effects"]=={},"admission generated fills")
    require(admit["observed_execution_units"]==0 and admit["actual_venue_executed_units"] is None
            and admit["execution_coverage"]=="no_execution_report_observed","admission coverage not exposed")
    if admit["executed_units"] is not None or admit["arithmetic_unfilled_units"] is not None:
        probs.append("Unqualified admission-only executed or arithmetic unfilled amounts")
    for case,total,unclassified,cancelled,fx in [
            ('first-fill',20,20,None,{'E1':20}),('partial',39,1,None,{'E1':20,'E2':19}),
            ('replay',39,1,None,{'E1':20,'E2':19}),('cancel-requested',39,1,None,{'E1':20,'E2':19}),
            ('cancel-confirmed',39,0,1,{'E1':20,'E2':19}),('corrected',38,1,1,{'E1':20,'E2':18})]:
        v=cur(case)
        require(v["actual_venue_executed_units"] is None and v["observed_execution_units"]==total,
                case+": fixture result reclassified as venue quantity")
        require((v["accepted_units"],v["executed_units"],v["unclassified_units"],v["explicitly_cancelled_units"],
                 v["known_working_units"],v["execution_effects"])==(40,total,unclassified,cancelled,0 if case=="cancel-confirmed" else None,fx),case+": wrong economics")
    v=cur("conflict")
    require(v["executed_units"] is None and v["last_consistent"]==cur("corrected"),"conflict silently changed economics")
    # E2 correction revisits the earlier effective tick but arrives at later cut; not a new independent fill.
    require(rows[7]["fact"]["revises"]=="E2" and rows[7]["known_seq"]>rows[3]["known_seq"]
            and rows[7]["fact"]["effective_tick"]==rows[3]["fact"]["effective_tick"],"correction lineage")
    after=snapshot()
    require(before==after,"native snapshot changed")
    print(json.dumps({"cases_checked":CASES,"case_count":len(CASES),"same_native_before_and_after":before==after,
                      "frozen_tape_sha256":TAPE_PIN,"native_sha256":EXPECTED,"execution_environment":"macOS sandbox, child processes included; file writes and networking denied",
                      "open_material_issues":probs},indent=2))
    return int(bool(probs))
if __name__=="__main__":sys.exit(main())
