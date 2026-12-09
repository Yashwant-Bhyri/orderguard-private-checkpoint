"""Inspect a pinned CLOSED SYNTHETIC S0 ledger export. Never open the caller's DB in SQLite."""
import argparse
from contextlib import closing
import hashlib
import json
from decimal import Decimal
import os
from pathlib import Path
import re
import sqlite3
import stat
import tempfile

FROZEN_PIN="51f3d252e6057e4184d900564926cf52bec60489a34d8ca700f471a35dc9e167"
SCHEMA="c3d76393d78a28fcf3217f9999b8d7bd6fb3db2bcdba155e318ba3970de01bbe"
MAX_FILE=2*1024*1024
MAX_ROWS=120
BOOKS={"A":"g1a-synthetic-A","B":"g1a-synthetic-B"}
NATIVE_GAPS=("owner_authenticated_policy_generation","compared_memory_cut_at_reserve","shared_budget_generation",
             "quote_source_asof_and_expiry","trusted_decision_time","original_signed_or_receiver_acknowledged_receipt",
             "durable_refusal_journal","verified_external_execution_or_settlement")
NOT="NOT_REPRESENTED"
class Invalid(Exception):pass
def req(b,e):
    if not b:raise Invalid(e)
def sha(b):return hashlib.sha256(b).hexdigest()
def parse(raw):
    def pairs(rows):
        d={}
        for k,v in rows:req(k not in d,"duplicate_key");d[k]=v
        return d
    def reject(_):raise Invalid("nonfinite_json")
    return json.loads(raw,object_pairs_hook=pairs,parse_constant=reject)
def digest(x):return isinstance(x,str) and re.fullmatch("[a-f0-9]{64}",x) is not None
def shape(o,keys):req(isinstance(o,dict) and set(o)==set(keys),"unrecognized_manifest_or_shape")
def nat(n):return type(n) is int and 0<=n<2**63
def fixed_fd(root,name):
    # All names are constants from this reader, never supplied by a manifest.
    fd=os.open(name,os.O_RDONLY|os.O_NOFOLLOW|os.O_NONBLOCK,dir_fd=root)
    with os.fdopen(fd,"rb") as f:
        st=os.fstat(f.fileno())
        req(stat.S_ISREG(st.st_mode) and st.st_nlink==1 and 0<st.st_size<=MAX_FILE,"unacceptable_file")
        data=f.read(MAX_FILE+1);req(len(data)==st.st_size,"unstable_file")
        return data
def no_sidecars(root,name):
    for ext in ("-wal","-shm","-journal"):
        try:os.stat(name+ext,dir_fd=root,follow_symlinks=False)
        except FileNotFoundError:continue
        raise Invalid("sidecar_present_not_a_closed_export")
def checkfile(root,name,h,db=False):
    req(digest(h),"bad_expected_digest")
    if db:no_sidecars(root,name)
    raw=fixed_fd(root,name)
    if db:no_sidecars(root,name)
    req(sha(raw)==h,"digest_mismatch")
    return raw

def archive_capture(arch,book,order_id,admission_event):
    if arch is None:return {"state":"ARCHIVE_NOT_SUPPLIED","response":None,"original_receipt_proved":False}
    mode,label=("native_seed","held") if book=="A" else ("native_disjoint","clean")
    cut=arch["observations"][mode]
    req(cut["mandate"]==BOOKS[book],"archive_scope_mismatch")
    response=cut["decisions"][label]
    if response.get("orderId")!=order_id:
        return {"state":"NO_MATCHING_CAPTURE","response":None,"original_receipt_proved":False}
    event=next((e for e in cut["events"] if e.get("orderId")==order_id and e.get("seq")==admission_event["seq"]),None)
    req(event is not None and event.get("hash")==admission_event["hash"] and event.get("type")==admission_event["type"]
        and response.get("decision")==admission_event["type"] and type(response.get("ledgerEffect")) is bool
        and response.get("trustedPrice")==admission_event["payload"]["trustedPrice"]
        and Decimal(str(response.get("notionalUsd")))*100==admission_event["payload"]["notionalCents"],
        "capture_and_scoped_origin_disagree")
    return {"state":"CAPTURED_NATIVE_CALL_RESPONSE","decision":response["decision"],"reason":response["reason"],
            "ledgerEffect_returned":response.get("ledgerEffect"),"linked_native_event_seq":admission_event["seq"],
            "original_receipt_proved":False,"basis":"archived structured return; not exact delivered reply bytes or signed acknowledgment"}
def snapshot(raw,book,archive):
    # Hash and bound input BEFORE using sqlite. SQLite only sees this private throwaway copy.
    try:
        private_copy=tempfile.TemporaryDirectory(prefix="og-s0-read-")
    except OSError:raise Invalid("private_scratch_unavailable")
    with private_copy as temp:
        p=Path(temp)/"copy.sqlite"
        try:p.write_bytes(raw)
        except OSError:raise Invalid("private_scratch_unavailable")
        with closing(sqlite3.connect(p.as_uri()+"?mode=ro&immutable=1",uri=True)) as db:
            db.execute("pragma query_only=on");db.execute("pragma trusted_schema=off")
            steps=[0]
            def stop():
                steps[0]+=1
                return int(steps[0]>2500)
            db.set_progress_handler(stop,1000)
            schema=db.execute("select type,name,tbl_name,sql from sqlite_schema order by type,name,tbl_name limit 33").fetchall()
            fh=sha(json.dumps(schema,separators=(",",":"),ensure_ascii=True).encode())
            req(fh==SCHEMA and db.execute("pragma user_version").fetchone()==(0,),"unrecognized_native_schema")
            req(db.execute("pragma quick_check(1)").fetchone()==("ok",),"sqlite_integrity_failed")
            meta=dict(db.execute("select k,v from meta limit 17"))
            req(meta.get("schema")=="1","unrecognized_native_schema")
            req(meta.get("mandate_id")==BOOKS[book],"wrong_scoped_snapshot")
            orders=db.execute("select seq,order_id,client_order_id,quantity,limit_price,trusted_price,notional_cents,status,side,symbol,fill_price from orders order by seq limit 121").fetchall()
            events=db.execute("select seq,type,order_id,payload,prev_hash,hash from events order by seq limit 121").fetchall()
            req(len(orders)<=MAX_ROWS and len(events)<=MAX_ROWS and len(meta)<=16,"row_budget_exceeded")
            genesis="0"*64;origin={};count_types={};states={};revoked_at=None
            for n,(seq,typ,oid,body,prev,dg) in enumerate(events,1):
                req(seq==n and prev==genesis and sha("|".join((prev,str(seq),typ,oid or "",body)).encode())==dg,"event_chain_mismatch")
                genesis=dg;payload=parse(body);req(isinstance(payload,dict),"bad_event_payload")
                count_types[typ]=count_types.get(typ,0)+1
                if typ in ("held","filled"):
                    req(isinstance(oid,str) and oid not in origin and revoked_at is None,"duplicate_or_after_revoke_origin")
                    states[oid]=typ
                    origin[oid]={"seq":seq,"type":typ,"hash":dg,"payload":payload}
                elif typ=="revoked":
                    req(oid is None and payload.get("mandateId")==BOOKS[book] and revoked_at is None,"unrecognized_revocation")
                    revoked_at=str(seq)
                    states={k:("cancelled" if v=="held" else v) for k,v in states.items()}
                elif typ in ("approved","cancelled"):
                    req(oid in states and states[oid]=="held","unrecognized_status_transition")
                    states[oid]="filled" if typ=="approved" else "cancelled"
                else:raise Invalid("event_type_outside_reader_coverage")
            req(meta.get("revoked_seq")==revoked_at,"inconsistent_revocation_flag")
            out=[];seen=set()
            for seq,oid,client,qty,limit,mark,cents,state,side,symbol,fill in orders:
                req(oid not in seen and oid in origin,"order_without_unique_origin");seen.add(oid)
                a=origin[oid];facts=a["payload"]
                req(seq==a["seq"] and side==facts.get("side") and symbol==facts.get("symbol") and facts.get("clientOrderId")==client and facts.get("notionalCents")==cents and facts.get("quantity")==qty
                    and facts.get("limitPrice")==limit and facts.get("trustedPrice")==mark and nat(cents),"source_event_order_mismatch")
                req(oid=="og_"+sha((BOOKS[book]+"|"+client).encode())[:16],"order_not_bound_to_fixture_mandate")
                req(state==states[oid] and ((fill==mark) if state=="filled" else (fill is None)),"current_state_disagrees_with_events")
                out.append({"client_order_id":client,"current_row_state":state,"recorded_notional_cents":cents,
                            "historical_admission_event":{"type":a["type"],"seq":a["seq"],"event_sha256":a["hash"]},
                            "original_observation":archive_capture(archive,book,oid,a),
                            "recorded_reference_price":mark,"quote_freshness":NOT})
            req(seen==set(origin),"unmatched_origin_event")
            return {"snapshot_evidence":"OBSERVED_CLOSED_COPY","schema_fingerprint":fh,"book":book,
                    "recorded_native_order_rows":len(orders),"recorded_native_event_rows":len(events),
                    "current_held_order_rows":sum(x["current_row_state"]=="held" for x in out),
                    "current_held_notional_cents":sum(x["recorded_notional_cents"] for x in out if x["current_row_state"]=="held"),
                    "event_types":count_types,"orders":out}
def inspect(root,pin):
    fd=os.open(root,os.O_RDONLY|os.O_DIRECTORY|os.O_NOFOLLOW)
    try:
        doc=checkfile(fd,"manifest.json",pin)
        m=parse(doc);shape(m,("format","kind","source","books","archive_sha256"))
        req(m["format"]=="og-native-s0-frozen/1" and m["kind"]=="closed_synthetic_paper_export"
            and m["source"]=="independent_native_run1","unrecognized_export_boundary");shape(m["books"],BOOKS)
        archive=None
        if m["archive_sha256"] is not None:
            archive=parse(checkfile(fd,"observations.json",m["archive_sha256"]))
            req(archive.get("scope")=="separate synthetic fixture controls; no provider or real orders","unrecognized_archive")
        out={}
        for book in BOOKS:
            x=m["books"][book];shape(x,("mandate","snapshot_sha256"));req(x["mandate"]==BOOKS[book],"unrecognized_mandate")
            if x["snapshot_sha256"] is None:
                out[book]={"snapshot_evidence":"NOT_SUPPLIED","recorded_native_order_rows":None,"current_held_order_rows":None,
                           "current_held_notional_cents":None,"orders":None}
            else:
                data=checkfile(fd,"scope-"+book.lower()+".closed.sqlite",x["snapshot_sha256"],db=True)
                out[book]=snapshot(data,book,archive)
        complete=all(r["snapshot_evidence"]=="OBSERVED_CLOSED_COPY" for r in out.values())
        return {"result":"READ_OK" if complete else "INCOMPLETE_EVIDENCE","boundary":"closed synthetic native paper snapshots only",
                "manifest_sha256":pin,"books":out,"native_v2_fields":{k:NOT for k in NATIVE_GAPS},
                "new_effects_since_any_earlier_cut":None,"external_economic_effect_count":None,
                "native_memory_receiver_binding":"NOT_DEMONSTRATED","production_authority":False}
    finally:os.close(fd)
def safe(root,pin):
    try:return inspect(root,pin)
    except Invalid as e:reason=str(e)
    except FileNotFoundError:reason="declared_export_evidence_missing"
    except (OSError,sqlite3.Error,ValueError,UnicodeError,KeyError,IndexError,TypeError,RuntimeError,ArithmeticError):reason="unreadable_or_inconsistent_export"
    return {"result":"REJECTED","reason":reason,"recorded_native_order_rows":None,"external_economic_effect_count":None}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("--root",type=Path,required=True);p.add_argument("--manifest-sha256",required=True)
    a=p.parse_args();r=safe(a.root,a.manifest_sha256);print(json.dumps(r,indent=2,sort_keys=True))
    raise SystemExit({"READ_OK":0,"INCOMPLETE_EVIDENCE":2,"REJECTED":1}[r["result"]])
