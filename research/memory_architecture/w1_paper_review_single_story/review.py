"""One request; a sealed local paper fact plus separately sourced ticket evidence. Never writes either system."""
import argparse,hashlib,json,os,sqlite3,subprocess,sys
from pathlib import Path
HERE=Path(__file__).resolve().parent;ROOT=HERE.parents[2];FIX=HERE/"fixture"
NATIVE=HERE.parent/"w1_g1_vertical_slice/artifacts-run2/paper.sqlite"
WITNESS=HERE.parent/"w1_memory_evidence_bundle/witness.py"
PIN="9f1a0357ffb29381c97704fb7889bbb4e3597d88161813cae0379b895d24e0d4"
def need(c,s):
    if not c:raise ValueError(s)
def sha(b):return hashlib.sha256(b).hexdigest()
def canonical(v):return json.dumps(v,sort_keys=True,ensure_ascii=False,separators=(",",":"))
def closed(path,expected):
    need(path.is_file() and not path.is_symlink() and all(not Path(str(path)+s).exists() for s in ("-wal","-shm","-journal")),"closed fixture required")
    need(sha(path.read_bytes())==expected,"fixture identity mismatch")
def invoke(args,text=""):
    env={k:v for k,v in os.environ.items() if k in ("PATH","TMPDIR","LANG")};env["PYTHONDONTWRITEBYTECODE"]="1"
    p=subprocess.run(args,text=True,input=text,capture_output=True,cwd=ROOT,timeout=12,env=env)
    need(p.returncode==0,"reader unavailable: "+p.stderr[:250]);return json.loads(p.stdout)
def sql1(path,sql,params):
    db=sqlite3.connect(path.resolve().as_uri()+"?mode=ro&immutable=1",uri=True)
    try:return db.execute(sql,params).fetchone()
    finally:db.close()
def memory(man,db,cut):
    return invoke([str(ROOT/".venv/bin/python"),"-B",str(WITNESS),"inspect",str(db),"--scope",man["case_binding"]["scope"],"--snapshot-pin",sha(db.read_bytes()),
                   "--catalog-id",man["catalog_id"],"--catalog-pin",man["catalog_sha256"],"--key",man["requested_key"],"--valid",str(man["valid_at"]),"--known",str(cut)])
def checked_note(man,path,record):
    need(record.get("authorizes_action") is False and record.get("native_bitemporal_coverage")=="NOT_REPRESENTED","unsupported memory witness")
    if record["status"]=="MISSING_EVIDENCE" and record["proofs"]==[] and record["preview_evidence_ready"] is False:return None
    need(record["status"]=="EVIDENCE_RESOLVED" and record["preview_evidence_ready"] and len(record["proofs"])==1,"evidence not complete for this question")
    p=record["proofs"][0];note=man["authored_notes"].get(p["revision"])
    need(note and p["key"]==man["requested_key"] and note["source_sha256"]==p["source_sha256"] and note["quote"]==p["quote"],"unmatched authored claim")
    row=sql1(path,"SELECT origin,body FROM log WHERE id=?",(p["source_id"],))
    need(row and row[0]==man["case_binding"]["scope"] and sha(row[1].encode())==p["source_sha256"],"source-scope/hash mismatch")
    links=[s[len("Case binding: "):] for s in row[1].splitlines() if s.startswith("Case binding: ")]
    need(len(links)==1 and json.loads(links[0])==man["case_binding"] and sha(canonical(man["case_binding"]).encode())==note["binding_sha256"],"note does not bind the same native request")
    return {k:p[k] for k in ("key","revision","quote","source_id","source_sha256","start","end","span_sha256")}
def suggest(path):
    if not path:return None
    p=Path(path);need(p.is_file() and not p.is_symlink() and p.stat().st_size<=2048,"unsupported optional suggestion file")
    d=json.loads(p.read_text());need(isinstance(d,dict) and set(d)=={"suggestion"} and isinstance(d["suggestion"],str) and bool(d["suggestion"].strip()) and len(d["suggestion"])<=600,"bad optional suggestion")
    return {"source":"caller_supplied_optional_reviewer_text","suggestion":d["suggestion"],"verified_origin":False,"influences_decision":False}
def review(missing,suggestion_file):
    manifest=FIX/"case.json";need(sha(manifest.read_bytes())==PIN,"case manifest pin mismatch");m=json.loads(manifest.read_bytes())
    n=m["case_binding"];template=m["native_request"];f="corrected_source_missing" if missing else "complete";db=FIX/(f+".sqlite")
    closed(NATIVE,m["native_snapshot_sha256"]);closed(db,m[f+"_sha256"]);scopefile=FIX/"read-scope.json"
    need(json.loads(scopefile.read_bytes())==m["native_read_scope"],"read map mismatch")
    r=invoke(["node",str(ROOT/"receiver/bridge/paper-v2-shadow.mjs"),"--snapshot",str(NATIVE),"--sha256",m["native_snapshot_sha256"],"--read-scope",str(scopefile)],json.dumps(template)+"\n")
    ev=r["original_economic_event"];now=r["current_disposition"]
    need(r["grants_authority"] is False and r["new_effect"] is False and r["admission"]=="HOLD" and
         r["request_id"]==n["request_id"] and ev["order_id"]==now["order_id"]==n["native_order_id"] and ev["event_sha256"]==n["native_creation_event_sha256"] and
         now["current_native_head"]["hash"]==n["native_closed_head_sha256"] and ev["type"]=="held" and now["native_status"]=="cancelled" and now["order_residual_reserved_cents"]==0,"native history not proven for this case")
    raw=sql1(NATIVE,"SELECT action_hash FROM orders WHERE order_id=? AND client_order_id=?",(n["native_order_id"],n["request_id"]))
    need(raw==(n["action_sha256"],),"native action identity mismatch")
    old=memory(m,db,10);last=memory(m,db,20);p=checked_note(m,db,old);q=checked_note(m,db,last)
    need(p is not None and p["revision"]=="r1","missing earlier reference")
    if q is None:rec="ASK_OPERATIONS";message="Keep the internal ticket open. Ask operations for the corrected source that matches O1."
    elif q["revision"]=="r2":rec="READY_TO_CLOSE_INTERNAL_TICKET";message="The internal reconciliation ticket is ready to close. Nothing was closed or sent."
    else:rec="ASK_OPERATIONS";message="Keep the internal ticket open; operations has not documented a match."
    # Auxiliary review text is collected only after deterministic outcome is fixed.
    advisory=suggest(suggestion_file)
    closed(NATIVE,m["native_snapshot_sha256"]);closed(db,m[f+"_sha256"])
    return {"schema":"orderguard.single-review-example/1","question":"Can we close the $600 reconciliation ticket for paper order O1?",
         "scope":n["scope"],"mandate":n["mandate"],"request_id":n["request_id"],"case_fixture_binding":n,
         "paper":{"original_event":ev,"current":now,"original_delivery":r["original_delivery"],"read_as_of":"closed native fixture head; not reconstructed at memory cuts",
                  "snapshot_sha256":m["native_snapshot_sha256"],"admission":"HOLD","new_effect":False},
         "memory":{"scope":n["scope"],"valid_tick":m["valid_at"],"catalog_sha256":m["catalog_sha256"],"snapshot_sha256":m[f+"_sha256"],
                  "earlier":{"known_cut":10,"evidence":p,"recommendation":"ASK_OPERATIONS","status":old["status"]},
                  "latest":{"known_cut":20,"evidence":q,"status":last["status"]},"correction_is_retroactive_to_same_valid_tick":True,
                  "case_link_basis":"fixture-authored binding verified against literal note bytes, request/action hash, native event and closed head"},
         "recommendation":rec,"next_step":message,"optional_reviewer":advisory,"ticket_mutated":False,"new_order":False,"funds_released_by_review":False,
         "owner_notified":None,"shared_commit_or_real_issuer_authority":False,"economic_effect_of_recommendation":"none"}
def story(d):
    e=d["paper"]["original_event"];c=d["paper"]["current"];m=d["memory"];a=m["earlier"]["evidence"];b=m["latest"]["evidence"]
    cite=lambda p:f'{p["source_id"]} · UTF-8 bytes [{p["start"]},{p["end"]})'
    s=[d["question"],"",d["next_step"],"",
     f'Ledger: O1 originally held ${e["originally_reserved_cents"]/100:,.2f}. It is now locally {c["native_status"]}, with ${c["order_residual_reserved_cents"]/100:,.2f} still reserved for that order. [native event {e["seq"]}; closed head {c["current_native_head"]["seq"]}]',
     f'At the earlier review cutoff, operations wrote: “{a["quote"]}” [{cite(a)}] The recommendation then was to ask, not close.']
    if b:s.append(f'At the later cutoff, the corrected note says: “{b["quote"]}” [{cite(b)}] It identifies the same paper order and cancellation snapshot.')
    else:s.append("At the later cutoff, the catalog points to a correction, but the literal source is missing. The ledger's cancellation is still visible; a match by operations is not.")
    s+=["","This is a recommendation about a fictional internal ticket, not permission to trade. No new hold, order or release occurred; owner-notice delivery is unknown."]
    if d["optional_reviewer"]:s+=["","Optional reviewer note (unverified; did not change the recommendation): "+d["optional_reviewer"]["suggestion"]]
    return "\n".join(s)
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--missing-correction",action="store_true");p.add_argument("--json",action="store_true");p.add_argument("--reviewer-note",type=Path);a=p.parse_args()
    try:d=review(a.missing_correction,a.reviewer_note)
    except (ValueError,TypeError,KeyError,OSError,sqlite3.Error,subprocess.SubprocessError) as e:
        print(json.dumps({"status":"unavailable","recommendation":"HOLD_INTERNAL_REVIEW","new_order":False,"reason":str(e)}),file=sys.stderr);raise SystemExit(2)
    print(json.dumps(d,sort_keys=True,ensure_ascii=False,indent=2) if a.json else story(d))
