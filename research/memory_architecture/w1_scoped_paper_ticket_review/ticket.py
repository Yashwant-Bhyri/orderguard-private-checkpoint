"""Read-only, offline, scope/alias-only reviewer. No caller-controlled file paths or writes."""
import argparse,hashlib,json,os,re,sqlite3,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];REG=HERE/"registry"
REGPIN="46dff25cbaeede64760cb8b41e08df7a4ff0663f33fea6a727a7dfff7be4d69e"
PAPERS={"native-A":HERE.parent/"w1_g1_vertical_slice/artifacts-run2/paper.sqlite","native-B":HERE.parent/"w1_g1_vertical_slice/artifacts-run2/paper-b.sqlite"}
WITNESS=HERE.parent/"w1_memory_evidence_bundle/witness.py"
BIND={"scope","ticket","mandate","client_order_id","native_order_id","action_sha256","creation_event_sha256","observed_head_sha256"}
def need(condition,label):
    if not condition:raise ValueError(label)
def sha(b):return hashlib.sha256(b).hexdigest()
def pairs(x):
    d=dict(x);need(len(d)==len(x),"duplicate_field");return d
def parse(s):return json.loads(s,object_pairs_hook=pairs)
def verifyfile(path,expected):
    need(path.is_file() and not path.is_symlink() and path.stat().st_size<4*1024*1024 and sha(path.read_bytes())==expected,"pinned_artifact_unavailable")
    need(not any(Path(str(path)+s).exists() for s in ("-wal","-shm","-journal")),"unclosed_fixture")
def registry():
    verifyfile(REG/"registry.json",REGPIN);r=parse((REG/"registry.json").read_bytes())
    need(r["format"]=="og.local-ticket-registry/1","unknown_registry")
    found={}
    for ent in r["entries"]:
        b=ent["binding"];need(set(b)==BIND and re.fullmatch(r"OGT-\d{2}",b["ticket"]) and ent["native_artifact"] in PAPERS,"bad_registry_entry")
        for a in ent["aliases"]:
            ident=(b["scope"],a);need(ident not in found,"ambiguous_registry_key");found[ident]=ent
    return found
def run(cmd,line=""):
    env={k:v for k,v in os.environ.items() if k in ("PATH","TMPDIR","LANG")};env["PYTHONDONTWRITEBYTECODE"]="1"
    p=subprocess.run(cmd,input=line,capture_output=True,text=True,cwd=ROOT,timeout=10,env=env)
    need(p.returncode==0,"reader_failed");return parse(p.stdout)
def stopped(reason,scope=None,ticket=None):
    return {"status":"UNAVAILABLE","reason":reason,"recommendation":"DO_NOT_CLOSE_TICKET","scope":scope,"ticket":ticket,
            "native_observation":None,"finding":None,"economic_permission":False,"ticket_mutated":False,"new_order":False,"owner_notified":None}
def resolve(scope,alias,when):
    entries=registry();entry=entries.get((scope,alias))
    if not entry:return stopped("not_enrolled_for_that_scope")
    b=entry["binding"];t=b["ticket"];paper=PAPERS[entry["native_artifact"]];memory=REG/(t+".sqlite");mapfile=REG/(t+".scope.json")
    verifyfile(paper,entry["snapshot_pin"]);verifyfile(memory,entry["memory_pin"])
    tenant,book=scope.split("/");expected={"v":"og-shadow-read-scope/1","tenant":tenant,"book":book,"mandate_id":b["mandate"],"snapshot_sha256":entry["snapshot_pin"]}
    need(not mapfile.is_symlink() and parse(mapfile.read_bytes())==expected,"read_association_mismatch")
    req={"v":"og-paper-shadow/1","tenant":tenant,"book":book,"mandate_id":b["mandate"],"client_order_id":b["client_order_id"],"action":entry["native_action"]}
    r=run(["node",str(ROOT/"receiver/bridge/paper-v2-shadow.mjs"),"--snapshot",str(paper),"--sha256",entry["snapshot_pin"],"--read-scope",str(mapfile)],json.dumps(req)+"\n")
    need(r["status"]=="observed" and r["new_effect"] is False and r["grants_authority"] is False and r["admission"]=="HOLD","native_evidence_unavailable")
    original=r["original_economic_event"];current=r["current_disposition"]
    need(r["request_id"]==b["client_order_id"] and original["order_id"]==current["order_id"]==b["native_order_id"] and
         original["event_sha256"]==b["creation_event_sha256"] and current["current_native_head"]["hash"]==b["observed_head_sha256"] and
         original["type"]==entry["required_native_creation"] and current["native_status"]==entry["required_native_current"],"native_binding_mismatch")
    cx=sqlite3.connect(paper.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    try:row=cx.execute("SELECT action_hash FROM orders WHERE client_order_id=? AND order_id=?",(b["client_order_id"],b["native_order_id"])).fetchone()
    finally:cx.close()
    need(row==(b["action_sha256"],),"native_action_mismatch")
    cut=10 if when=="earlier" else 20
    m=run([str(ROOT/".venv/bin/python"),"-B",str(WITNESS),"inspect",str(memory),"--scope",scope,"--snapshot-pin",entry["memory_pin"],
            "--catalog-id",entry["catalog_id"],"--catalog-pin",entry["catalog_pin"],"--key","ops-finding","--valid","50","--known",str(cut)])
    need(m["status"]=="EVIDENCE_RESOLVED" and m["scope"]==scope and m["authorizes_action"] is False and m["preview_evidence_ready"] is True
         and m["known_cut"]==cut and m["valid_at"]==50 and len(m["proofs"])==1,"memory_evidence_unavailable")
    proof=m["proofs"][0];lit=proof["quote"];finding=parse(lit)
    need(isinstance(finding,dict) and set(finding)==BIND|{"schema","finding","desk_reference"} and finding["schema"]=="og.fixture.ops-finding/1" and
         all(finding[k]==v for k,v in b.items()) and finding["finding"] in ("MATCHED","UNMATCHED") and
         isinstance(finding["desk_reference"],str) and re.fullmatch(r"[A-Z]{2,4}-[0-9]{2,4}",finding["desk_reference"]) and
         sha(lit.encode())==proof["span_sha256"] and proof["key"]=="ops-finding","unusable_typed_finding")
    # Do NOT decide from revision, presence, recency, narrative substring, ticket type or raw native status alone.
    rec="READY_TO_CLOSE_INTERNAL_TICKET" if finding["finding"]=="MATCHED" else "ASK_OPERATIONS"
    verifyfile(paper,entry["snapshot_pin"]);verifyfile(memory,entry["memory_pin"])
    return {"status":"OBSERVED","ticket":t,"scope":scope,"request_id":b["client_order_id"],"native_order_id":b["native_order_id"],
            "recommendation":rec,"finding":{"value":finding["finding"],"desk_reference":finding["desk_reference"],"known_cut":cut,"effective_tick":50,
                "source":proof["source_id"],"revision":proof["revision"],"span_bytes":[proof["start"],proof["end"]],"span_sha256":proof["span_sha256"],
                "source_sha256":proof["source_sha256"],"catalog_sha256":entry["catalog_pin"],"native_action_sha256":finding["action_sha256"]},
            "native_observation":{"original":original["type"],"amount_cents":original["notional_cents"],"current":current["native_status"],
                "reserved_now_cents":current["order_residual_reserved_cents"],"creation_event_sha256":original["event_sha256"],"closed_head":current["current_native_head"]},
            "temporal_scope":"Memory observation at requested knowledge cut; native disposition at independently pinned closed head",
            "economic_permission":False,"ticket_mutated":False,"new_order":False,"owner_notified":None,"shared_commit_authority":False}
def render(d):
    if d["status"]!="OBSERVED":return f"Unavailable ({d['reason']}). Do not close the ticket. No order or ticket was changed."
    n=d["native_observation"];f=d["finding"]
    title=f"{d['ticket']} · {d['scope']} · native request {d['request_id']}"
    verdict=("Ready to close this internal ticket: operations recorded an exact match." if d["recommendation"]=="READY_TO_CLOSE_INTERNAL_TICKET"
              else "Keep this ticket open and ask operations for a match.")
    return (f"{title}\n{verdict}\n\nThe local paper record shows ${n['amount_cents']/100:,.2f} originally {n['original']}; it is now {n['current']}. "
            f"${n['reserved_now_cents']/100:,.2f} remains reserved for this order.\n"
            f"The desk finding is {f['value']} (reference {f['desk_reference']}; {f['source']}, knowledge cut {f['known_cut']}).\n"
            "No order was placed, no ticket was changed, and owner-notice delivery is unknown.")
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("scope");p.add_argument("ticket");p.add_argument("--as-known",choices=["earlier","latest"],default="latest");p.add_argument("--json",action="store_true");a=p.parse_args()
    try:d=resolve(a.scope,a.ticket,a.as_known)
    except (ValueError,KeyError,TypeError,OSError,sqlite3.Error,subprocess.SubprocessError) as e:
        d=stopped("fixture_or_reader_could_not_verify")
    print(json.dumps(d,sort_keys=True,indent=2) if a.json else render(d))
    raise SystemExit(0 if d["status"]=="OBSERVED" else 2)
