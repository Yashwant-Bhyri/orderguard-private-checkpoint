"""Review a paper order without sending, retrying, cancelling or changing any order or reservation."""
import argparse,copy,json,sqlite3,subprocess
from enroll import HERE,DBPIN,REQ,h,wire,binding
ROOT=HERE.parents[2];DB=HERE/"fixture/held.sqlite";TAPE=HERE/"fixture/tape/events.jsonl";MAP=HERE/"fixture/tape/scope.json"
TAPEPIN="7a2d403ffc2e23090280cfbac8e6ac090e5eb297bd8e0ca7654d7e09e1d60658"
MAPPIN="b19328a22bb166f57155ee89716a87c3a2462446016c134c56d0e777428729ba"
VIEWS={"unknown-ack":1,"accepted":2,"first-fill":3,"partial":4,"replay":5,"cancel-requested":6,"cancel-confirmed":7,"corrected":8,"conflict":9}
ROLES={"unknown_ack":"transport","cancel_requested":"transport","accepted":"order_register","cancel_confirmed":"order_register",
       "fill":"execution_register","fill_corrected":"execution_register"}
def need(ok,reason):
    if not ok:raise ValueError(reason)
def native_lookup():
    need(h(DB.read_bytes())==DBPIN and h(MAP.read_bytes())==MAPPIN,"native enrollment changed")
    # Exact-key/intent lookup, no mutable native method. Checked once on the unknown ACK.
    p=subprocess.run(["node",str(ROOT/"receiver/bridge/paper-v2-shadow.mjs"),"--snapshot",str(DB),"--sha256",DBPIN,
                     "--read-scope",str(MAP)],input=wire(REQ)+b"\n",capture_output=True,timeout=15,check=True)
    rr=json.loads(p.stdout);need(rr["status"]=="observed" and rr["grants_authority"] is False and rr["new_effect"] is False,"native read unavailable")
    c=sqlite3.connect(DB.as_uri()+"?mode=ro&immutable=1",uri=True)
    try:row=c.execute("SELECT order_id,action_hash,quantity,status FROM orders WHERE client_order_id=?",(REQ["client_order_id"],)).fetchone()
    finally:c.close()
    ev=rr["original_economic_event"];now=rr["current_disposition"]
    need(row and row[0]==ev["order_id"]==now["order_id"] and row[2]==REQ["action"]["quantity"] and row[3]==now["native_status"]=="held","native order not anchored")
    return binding(row,ev["event_sha256"]),{"reader":"receiver/bridge/paper-v2-shadow.mjs (actual read-only invocation)","client_order_id":REQ["client_order_id"],
        "native_order_id":row[0],"canonical_action_sha256":row[1],"native_requested_units":row[2],"local_status":row[3],
        "local_reserved_cents":now["order_residual_reserved_cents"],"creation_event":ev,"local_verified_head":now["current_native_head"],
        "snapshot_sha256":rr["provenance"]["physical_sha256"],"original_reply_or_delivery":None}

def start():
    return dict(ack_unknown=False,accepted=None,fills={},cancel_requested=False,cancel=None,effects={},revision_heads={})
def apply(s,obs,bind,requested):
    fact=obs["fact"];kind=fact["type"];eid=fact["effect_id"]
    need(obs["binding"]==bind and obs["v"]=="og-paper-lifecycle/1","order incarnation/intent mismatch")
    need(kind in ROLES and ROLES[kind]==obs["source"],"wrong source for event type")
    need(isinstance(eid,str) and eid and type(fact["effective_tick"]) is int,"invalid effect identity or time")
    extra=({"units"} if kind in ("accepted","fill","cancel_confirmed","fill_corrected") else set())|({"revises"} if kind=="fill_corrected" else set())
    need(set(fact)=={"type","effect_id","effective_tick"}|extra,"unexpected event meaning")
    if "units" in extra:need(type(fact["units"]) is int and 0<fact["units"]<=requested,"invalid units")
    signature=h(wire([bind,obs["source"],fact]))
    if eid in s["effects"]:
        need(s["effects"][eid]==signature,"same effect ID carries different economic content")
        return "REOBSERVATION_NO_EFFECT"
    s["effects"][eid]=signature
    if kind=="unknown_ack":
        need(not s["ack_unknown"] and s["accepted"] is None,"unexpected uncertain attempt");s["ack_unknown"]=True
    elif kind=="accepted":
        need(s["accepted"] is None and fact["units"]==requested,"conflicting acceptance")
        s["accepted"]=requested
    else:
        need(s["accepted"] is not None,"no observed order acceptance")
        if kind=="fill":
            need(s["cancel"] is None,"new fill after cancellation requires source sequencing")
            s["fills"][eid]=fact["units"];s["revision_heads"][eid]=(eid,fact["effective_tick"])
        elif kind=="fill_corrected":
            target=fact["revises"];need(target in s["revision_heads"],"correction must name active execution revision")
            root,when=s["revision_heads"].pop(target);need(fact["effective_tick"]==when,"effective-time change not enrolled")
            s["fills"][root]=fact["units"];s["revision_heads"][eid]=(root,when)
        elif kind=="cancel_requested":
            need(not s["cancel_requested"] and s["cancel"] is None,"duplicate or late cancellation request");s["cancel_requested"]=True
        elif kind=="cancel_confirmed":
            left=s["accepted"]-sum(s["fills"].values())
            need(s["cancel"] is None and fact["units"]==left,"cancelled amount not bound to then-remaining quantity")
            s["cancel"]=fact["units"]
        need(sum(s["fills"].values())+(s["cancel"] or 0)<=s["accepted"],"effect totals exceed accepted size")
    return "OBSERVED"

def measure(s):
    n=s["accepted"];observed=sum(s["fills"].values());done=observed if s["fills"] else None
    # None means not attributed, not "zero cancelled" or "nothing working".
    cancel=s["cancel"];unfilled=None if n is None or done is None else n-done;residual=None if unfilled is None else unfilled-(cancel or 0)
    if n is None:state="ACK_UNRESOLVED_LOOKUP_ONLY"
    elif not s["fills"]:state="ACCEPTED_AWAITING_EXECUTION_EVIDENCE"
    elif residual==0:state="ACCOUNTED_BY_FILLS_AND_CANCELLATION" if cancel else "FILLS_ACCOUNT_FOR_ORDER"
    elif cancel is not None:state="CORRECTION_REOPENS_RESIDUAL_RECONCILIATION"
    elif s["cancel_requested"]:state="CANCELLATION_REQUESTED_NOT_CONFIRMED"
    else:state="UNCLASSIFIED_REMAINDER"
    return dict(state=state,accepted_units=n,executed_units=done,observed_execution_units=observed,actual_venue_executed_units=None,
                execution_coverage="pinned_fictional_execution_observations_only" if s["fills"] else "no_execution_report_observed",arithmetic_unfilled_units=unfilled,
                explicitly_cancelled_units=cancel,unclassified_units=residual,known_working_units=0 if residual==0 else None,
                execution_effects=dict(s["fills"]),settlement_status="UNVERIFIED")
def load():
    raw=TAPE.read_bytes();need(h(raw)==TAPEPIN,"execution register not enrolled")
    rows=[];offset=0
    for i,b in enumerate(raw.splitlines(keepends=True),1):
        o=json.loads(b);need(wire(o)+b"\n"==b and o["known_seq"]==i and o["occurrence"]==f"obs-{i:02}","noncanonical/rewound source tape")
        rows.append((o,{"occurrence":o["occurrence"],"known_seq":i,"source":o["source"],"effective_tick":o["fact"]["effective_tick"],
                      "event_id":o["fact"]["effect_id"],"kind":o["fact"]["type"],"bytes":[offset,offset+len(b)],"sha256":h(b)}))
        offset+=len(b)
    return rows
def run(stop):
    observations=load()[:stop];need(observations and observations[0][0]["fact"]["type"]=="unknown_ack","no original uncertainty")
    bind,native=native_lookup();s=start();history=[];conflict=None
    for o,proof in observations:
        candidate=copy.deepcopy(s)
        try:
            need(conflict is None,"unresolved conflict requires independent source resolution");how=apply(candidate,o,bind,native["native_requested_units"]);s=candidate
            view=measure(s)
        except ValueError as e:
            conflict=conflict or str(e);how="CONFLICT_QUARANTINED"
            view={"state":"RECONCILE_CONFLICT","accepted_units":s["accepted"],"executed_units":None,"observed_execution_units":None,
                  "actual_venue_executed_units":None,"execution_coverage":"conflicting_execution_contents","arithmetic_unfilled_units":None,"explicitly_cancelled_units":s["cancel"],
                  "unclassified_units":None,"known_working_units":None,"last_consistent":measure(s),"settlement_status":"UNVERIFIED","reason":conflict}
        history.append({"known_seq":o["known_seq"],"application":how,"source_evidence":proof,"view":view})
    return {"schema":"og.paper-order-reconciliation/1","scope":bind,"native_read_at_unknown_ack":native,"read_only_reconciliations":1,"new_submissions":0,
            "new_cancellations":0,"applied_ledger_mutations":0,"authorizes_trade":False,"tape_sha256":TAPEPIN,"as_known_through_seq":stop,
            "source_clock":"synthetic source effective_tick vs knowledge arrival seq; not venue time",
            "basis":"Native proves local held order only. Acceptance, executions, cancellation evidence and corrections come from enrolled fictional adapter register.",
            "current":history[-1]["view"],"history":history}
def story(r):
    print("Paper order paper-40: native receiver recorded 40 requested, HELD ($400). That is not acceptance by an outside venue.")
    for obs in r["history"]:
        p=obs["source_evidence"];v=obs["view"];k=p["kind"]
        if obs["application"]=="CONFLICT_QUARANTINED":msg="Conflicting E1 quantity. Current execution total unresolved; earlier 38 is historical only. Reconcile, do not book the difference."
        elif obs["application"]=="REOBSERVATION_NO_EFFECT":msg=f"Repeated {p['event_id']} with identical terms. Still {v['executed_units']} executed."
        elif k=="unknown_ack":msg="Reply lost. Read the exact original native order: local hold confirmed, external outcome unknown. No resubmission."
        elif k=="accepted":msg="Fixture order register accepted 40; that acknowledgement is not a fill."
        elif k=="fill":msg=f"{v['executed_units']} units evidenced executed; {v['unclassified_units']} unfilled by arithmetic, not known to be working or cancelled."
        elif k=="cancel_requested":msg="Cancellation requested; the remaining unit is still not confirmed cancelled."
        elif k=="cancel_confirmed":msg="The order register confirms just the remaining 1 cancelled. 39 executed, 1 cancelled, none left unclassified."
        else:msg="Linked correction revises E2 from 19 to 18. Now 38 executed, 1 explicitly cancelled, 1 unresolved. No reopening or additional cancellation inferred."
        print(f"{obs['known_seq']}. {msg} [{p['occurrence']}]")
    print("Read-only projection; external settlement unknown. No order, additional submission, reservation release or ledger write.")
if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("--case",choices=list(VIEWS),default="conflict");a.add_argument("--json",action="store_true");params=a.parse_args()
    try:
        result=run(VIEWS[params.case]);print(json.dumps(result,indent=2)) if params.json else story(result)
    except (ValueError,KeyError,IndexError,OSError,subprocess.SubprocessError) as err:
        print(json.dumps({"state":"UNAVAILABLE","authorizes_trade":False,"error":str(err)}));raise SystemExit(2)
