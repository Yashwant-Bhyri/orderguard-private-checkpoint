"""Independent read-only witness for small, stopped stock paper ledgers.

Use capture --manifest STOCK_DRIVER_MANIFEST --out NEW.json before/after the reader.
Then compare --before PRE --after POST [--out NEW.json]. The caller must supply
independently trusted scope, review and native head pins; a self-consistent DB
is not a trust root. This intentionally does not replace signed-identity
verification, attest to delivery, or derive cash balance or buying power.
"""
from __future__ import annotations
import argparse
from contextlib import closing
from datetime import datetime, timezone
from decimal import Decimal
import hashlib
import json
from pathlib import Path
import re
import sqlite3
import stat
import sys

FORMAT = "orderguard.paper.economics.stopped.v1"
HEX64 = re.compile(r"[a-f0-9]{64}")
ID = re.compile(r"[A-Za-z0-9._:-]{1,128}")
SCOPES = {"tenantId", "bookId", "ledgerId", "parentId", "mandateId", "sourceKeySha256"}
IDENT = {"scope", "reviewId", "orderId", "clientOrderId", "actionHash", "heldEvent", "exactNativeHead"}


class Unverified(ValueError):
    """Safe machine-readable failure; never echo DB paths or untrusted data."""


def need(condition, code):
    if not condition:
        raise Unverified(code)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def encoded(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False, allow_nan=False).encode()


def utc():
    return datetime.now(timezone.utc).isoformat(timespec="microseconds")


def unique(pairs):
    out = {}
    for k, v in pairs:
        need(k not in out, "duplicate_field")
        out[k] = v
    return out


def load_json(s):
    return json.loads(s, object_pairs_hook=unique)


def valid_pin(x):
    return (type(x) is dict and set(x) == {"seq", "hash"} and type(x["seq"]) is int and
            x["seq"] > 0 and type(x["hash"]) is str and HEX64.fullmatch(x["hash"]))


def check_identity(i):
    need(type(i) is dict and set(i) == IDENT and type(i["scope"]) is dict and set(i["scope"]) == SCOPES, "identity_shape")
    s = i["scope"]
    need(all(type(s[k]) is str and ID.fullmatch(s[k]) for k in SCOPES), "invalid_scope")
    need(re.fullmatch(r"[a-f0-9]{32}",s["ledgerId"]) and HEX64.fullmatch(s["sourceKeySha256"]), "invalid_generation")
    need(all(type(i[k]) is str and ID.fullmatch(i[k]) for k in ("orderId","clientOrderId","reviewId","actionHash")), "invalid_subject")
    need(re.fullmatch(r"[a-f0-9]{32}",i["reviewId"]) and HEX64.fullmatch(i["actionHash"]), "invalid_subject")
    need(valid_pin(i["heldEvent"]) and valid_pin(i["exactNativeHead"]), "invalid_head")


def closed(path):
    st = path.lstat()
    need(stat.S_ISREG(st.st_mode) and 0 < st.st_size <= 64 * 1024 * 1024, "not_small_regular_image")
    for suffix in (".lock", "-wal", "-shm", "-journal"):
        try:
            path.with_name(path.name+suffix).lstat()
        except FileNotFoundError:
            continue
        raise Unverified("image_not_closed")
    return st.st_dev, st.st_ino, st.st_size, st.st_mtime_ns, st.st_ctime_ns


def capture(ledger: Path, identity: dict) -> dict:
    """Capture raw order accounting for one externally pinned paper held-review."""
    check_identity(identity)
    path = Path(ledger).absolute()
    before = closed(path)
    digest = sha(path.read_bytes())
    s = identity["scope"]
    with closing(sqlite3.connect(path.as_uri()+"?mode=ro&immutable=1", uri=True)) as db:
        db.row_factory = sqlite3.Row
        db.execute("PRAGMA query_only=ON")
        db.execute("PRAGMA trusted_schema=OFF")
        db.execute("BEGIN")
        for name in ("meta", "events", "orders"):
            need(tuple(db.execute("SELECT type FROM sqlite_master WHERE name=?", (name,)).fetchone() or ()) == ("table",), "missing_native_table")
        meta = dict(db.execute("SELECT k,v FROM meta"))
        need(meta.get("schema") == "2" and meta.get("paper_held_review_v1") == "enabled", "review_not_enrolled")
        need(meta.get("mandate_id") == s["mandateId"] and load_json(meta["paper_execution_source_v1"]) == s, "wrong_enrollment")
        policy = load_json(meta["paper_policy"])
        need(policy["ledgerId"] == s["ledgerId"] and policy["parentId"] == s["parentId"], "wrong_generation")
        prev = "0"*64
        created, states, review_ids = {}, {}, set()
        target = None
        seq = 0
        for e in db.execute("SELECT seq,type,order_id,payload,prev_hash,hash FROM events ORDER BY seq"):
            seq += 1
            typ, oid = e["type"], e["order_id"]
            need(e["seq"] == seq and e["prev_hash"] == prev, "chain_gap")
            prev = sha("|".join((prev,str(seq),typ,oid or "",e["payload"])).encode())
            need(prev == e["hash"], "chain_hash")
            data = load_json(e["payload"])
            need(type(data) is dict,"event_shape")
            if typ in ("held","filled"):
                need(type(oid) is str and oid not in created, "creation_identity")
                created[oid] = (seq,data)
                states[oid] = typ
                if typ == "held":
                    rec = data["paperHeldReviewV1"]
                    body = rec["body"]
                    rid = body["reviewId"]
                    need(body["type"] == "orderguard.local-paper.held-review.v1" and body["scope"] == s and
                         body["held"] == {"seq":seq,"previousHash":e["prev_hash"]} and
                         body["order"]["orderId"] == oid and body["order"]["clientOrderId"] == data["clientOrderId"] and
                         type(rid) is str and re.fullmatch(r"[a-f0-9]{32}",rid) and rid not in review_ids and
                         type(rec["signature"]) is str and re.fullmatch(r"[A-Za-z0-9_-]{86}",rec["signature"]), "held_identity")
                    review_ids.add(rid)
                    if rid == identity["reviewId"]:
                        need({"seq":seq,"hash":prev} == identity["heldEvent"] and
                             body["order"] == {k:identity[k] for k in ("orderId","clientOrderId","actionHash")}, "wrong_held_binding")
                        target = oid
            elif typ in ("approved","cancelled"):
                need(states.get(oid) == "held", "invalid_transition")
                states[oid] = "filled" if typ == "approved" else "cancelled"
            elif typ == "revoked":
                states = {k:"cancelled" if v=="held" else v for k,v in states.items()}
            elif typ != "policy_activated":
                raise Unverified("unsupported_native_event")
        need({"seq":seq,"hash":prev} == identity["exactNativeHead"], "head_not_exact")
        need(target is not None,"review_not_found")
        order_stream = hashlib.sha256()
        remaining = set(created)
        totals = {k:0 for k in ("held","filled","cancelled")}
        counts = dict(totals)
        target_terms = None
        for row in db.execute("SELECT * FROM orders ORDER BY seq"):
            row = dict(row)
            oid,status=row["order_id"],row["status"]
            need(oid in remaining and status == states[oid], "economic_state_mismatch")
            remaining.remove(oid)
            cseq, d = created[oid]
            need(cseq == row["seq"] and all(d[a] == row[b] for a,b in (
                 ("clientOrderId","client_order_id"),("symbol","symbol"),("side","side"),("quantity","quantity"),
                 ("limitPrice","limit_price"),("trustedPrice","trusted_price"),("notionalCents","notional_cents"))), "economic_terms_mismatch")
            need(type(row["quantity"]) is int and row["quantity"] > 0 and type(row["notional_cents"]) is int and row["notional_cents"]>0,
                 "notional_out_of_scope")
            # Bounded fixture contract: exact-cent products only; do not guess rounding policy at half cent.
            need(Decimal(str(row["trusted_price"])) * row["quantity"] * 100 == row["notional_cents"], "notional_out_of_scope")
            need(row["fill_price"] == (row["trusted_price"] if status=="filled" else None), "fill_state_mismatch")
            if "paperHeldReviewV1" in d:
                need(row["action_hash"] == d["paperHeldReviewV1"]["body"]["order"]["actionHash"],"action_hash_mismatch")
            totals[status] += row["notional_cents"]; counts[status] += 1
            order_stream.update(encoded(row)+b"\n")
            if oid == target:
                target_terms={"status":status,"notionalUsdCents":row["notional_cents"]}
        need(not remaining and target_terms is not None,"economic_row_missing")
    need(closed(path) == before and sha(path.read_bytes()) == digest, "image_changed")
    return {"scope":s,"reviewId":identity["reviewId"],"heldEvent":identity["heldEvent"],"exactNativeHead":identity["exactNativeHead"],
            "rawOrderRowsSha256":order_stream.hexdigest(),"imageSha256":digest,"target":target_terms,"orderCounts":counts,
            "grossNotionalUsdCents":totals}


def capture_manifest(manifest):
    started=utc()
    books=manifest["books"]
    need(type(books) is dict and 2 <= len(books) <= 20, "need_two_stopped_books")
    snapshots={}
    for label, entry in books.items():
        need(type(label) is str and ID.fullmatch(label), "unsafe_label")
        identity=entry["identity"]; check_identity(identity)
        h=identity["exactNativeHead"]
        outside=entry["exactHead"]
        need(outside==h or outside==f"{h['seq']}:{h['hash']}", "separate_head_mismatch")
        snapshots[label]=capture(Path(entry["ledger"]),identity)
    need(len({v["scope"]["ledgerId"] for v in snapshots.values()})>=2,"distinct_generation_control_required")
    return {"format":FORMAT,"sampleStartedUtc":started,"sampleEndedUtc":utc(),"books":snapshots}


def compare(before,after):
    need(before.get("format") == after.get("format") == FORMAT,"unknown_witness_format")
    need(before.get("books") and type(before["books"]) is dict and before["books"].keys()==after.get("books",{}).keys(),"different_subject_set")
    times=[datetime.fromisoformat(doc[k]) for doc in (before,after) for k in ("sampleStartedUtc","sampleEndedUtc")]
    need(all(t.tzinfo is not None for t in times) and times==sorted(times),"nonsequential_samples")
    need(len({v["scope"]["ledgerId"] for v in before["books"].values()})>=2,"distinct_generation_control_required")
    for label, item in before["books"].items():
        need(item==after["books"][label],"stopped_images_or_economics_changed")
    return {"status":"unchanged","unchanged":True,"beforeSampleUtc":before["sampleEndedUtc"],"afterSampleUtc":after["sampleStartedUtc"],
        "books":{k:{"target":v["target"],"counts":v["orderCounts"],"grossNotionalUsdCents":v["grossNotionalUsdCents"]} for k,v in before["books"].items()},
        "receiverSends":"unobserved","cashBalance":"unobserved","actionAuthority":False}


def main():
    ap=argparse.ArgumentParser(description=__doc__)
    cmd=ap.add_subparsers(dest="op",required=True)
    c=cmd.add_parser("capture"); c.add_argument("--manifest",type=Path,required=True); c.add_argument("--out",type=Path,required=True)
    c=cmd.add_parser("compare"); c.add_argument("--before",type=Path,required=True); c.add_argument("--after",type=Path,required=True); c.add_argument("--out",type=Path)
    a=ap.parse_args()
    try:
        if a.op=="capture":
            result=capture_manifest(load_json(a.manifest.read_text()))
        else:
            result=compare(load_json(a.before.read_text()),load_json(a.after.read_text()))
        out=json.dumps(result,sort_keys=True,allow_nan=False)
        if a.out:
            with a.out.open("x",encoding="utf-8") as f: f.write(out+"\n")
        else: print(out)
    except (OSError,sqlite3.Error,ValueError,KeyError,TypeError,IndexError,ArithmeticError) as exc:
        print(json.dumps({"status":"unverified","reason":str(exc) if isinstance(exc,Unverified) else "invalid_or_unavailable_input"}))
        return 2
    return 0


if __name__=="__main__":
    sys.exit(main())
