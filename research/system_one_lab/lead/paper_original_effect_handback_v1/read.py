"""Show one enrolled paper original occurrence, without an execution or send path."""
from __future__ import annotations
import argparse,hashlib,json
from pathlib import Path

HERE=Path(__file__).resolve().parent
SCHEMA="og.operator.paper-original-effect/1"

def withheld():
    # Deliberately identical for invalid references, wrong scopes and unsupported source kinds.
    # Do not echo attacker-controlled strings, foreign identifiers or source metadata.
    return {"schema":SCHEMA,"status":"withheld","read_evidence":None,"paper_original":None,
            "draft":"I can’t establish an original paper execution for the requested order and cut from this source.",
            "corrected_or_cumulative_units":None,"replacement":None,"venue_execution":None,
            "settlement":None,"available_cash":None,"owner_delivery":None,"action":"none"}

def unique(items):
    out={}
    for k,v in items:
        if k in out:raise ValueError("duplicate")
        out[k]=v
    return out

def checked_file(path,pin):
    with path.open("rb") as stream:
        raw=stream.read(128*1024+1)
    if not 0<len(raw)<=128*1024 or hashlib.sha256(raw).hexdigest()!=pin:
        raise ValueError("not enrolled")
    obj=json.loads(raw.decode("utf-8"),object_pairs_hook=unique)
    if not isinstance(obj,dict):raise ValueError("unexpected structure")
    return obj

ORDER=HERE.parents[2]/"order_engine"
SRC = ORDER/"paper_corrective_lifecycle_v1/original-v1"
MANIFEST_PIN = "e8f73de7fcec8c0bbde9464c5201b29d6ffd3785d2b8db1f84470c8438b9ad96"
SCOPE = "isolated-tenant/paper-book"
REF = {"original":"3cb180d6cd1238f828038aa4512d8ab62b9277cc00dc77c450ec975d125a3144",
       "approved":"482a08de1242deb82dea7be0c665d78e2fb85b2f14baf5ae9bc7686caca0cfd6",
       "held":"81fa42192d2bef78ea5066ea5ad501da27c7c0425e3b436618692029cfe640e0"}

def require(ok):
    if not ok:raise ValueError("unsupported evidence")

def select(branch,original,head,wirepin):
    return {"scope":SCOPE,"original":original,"branch":branch,"head":head,
            "file":SRC/("verified-"+branch+".json"),"pin":wirepin}

ENROLLED = {
    "before-approval":select("held","paper-sim-approval","9e99563454ba3b6b1a8f96f57580241f2445df48bba5a547e0301d384eb8d500","8a63f000551a74adc559d2004cd53d75e90de7d08b6bffb916d46dd7adaa7d90"),
    "after-approval":select("approved","paper-sim-approval","fd194eb76abf443ce154879cdc5f0e2d8c20df1cfb32f54431005187e33a7256","6f7be4f7713312ee5e062e4af9c8e545bd8f5517c07bb6c68d964dce99eb72c6"),
    "direct-original":select("original","paper-sim-original","fd194eb76abf443ce154879cdc5f0e2d8c20df1cfb32f54431005187e33a7256","275e6747a6fbcae6c5e3401ae141088a2ca8969344b4f834f2faf97ff9eeae53"),
}

def read(selector, expected_scope=None, expected_original=None, expected_cut=None):
    e=ENROLLED.get(selector)
    if e is None:return withheld()
    if ((expected_scope is not None and expected_scope!=e.get("scope"))
       or (expected_original is not None and expected_original!=e.get("original"))
       or (expected_cut is not None and expected_cut!=e.get("head"))):
        return withheld()
    try:
        doc=checked_file(e["file"],e["pin"])
        return project(doc,e)
    except (OSError,ValueError,KeyError,TypeError,UnicodeError,IndexError):
        return withheld()

def project(doc,e):
    # Do not trust a matching digest of an arbitrary document by itself.
    branch=e.get("branch")
    if branch not in ("held","approved","original"):return withheld()
    pins=checked_file(SRC/"pins.json",MANIFEST_PIN)
    require(e["pin"]==pins["verified-"+branch+".json"])
    qp="read-"+branch+".json"; q=checked_file(SRC/qp,pins[qp])
    db="held-cut.sqlite" if branch=="held" else "paper.sqlite"
    require(hashlib.sha256((SRC/db).read_bytes()).hexdigest()==pins[db])
    require(hashlib.sha256((SRC/"source-public.pem").read_bytes()).hexdigest()==pins["source-public.pem"])
    scope=checked_file(SRC/"scope.json",pins["scope.json"])
    require(q["scope"]==scope and q["clientOrderId"]==e["original"] and
            scope["tenantId"]+"/"+scope["bookId"]==e["scope"] and q["exactHead"]["hash"]==e["head"])
    ref=checked_file(ORDER/"paper_original_effect_readback_v1"/(branch+".json"),REF[branch])
    require(ref["schema"]=="og.read-local-original-occurrence/1" and ref["may_act"] is False
            and ref["venue_ack"] is None and ref["execution_correction"] is None)
    view=withheld()
    src=dict(kind="local verified paper read", scope=e["scope"], original=e["original"],
             native_order_id=q["orderId"], action_hash=q["actionHash"],ledger_incarnation=scope["ledgerId"],
             exact_journal_cut=q["exactHead"],physical_sha256=pins[db], scoped_query_sha256=pins[qp],
             readback_sha256=e["pin"], independent_physical_view_sha256=REF[branch], manifest_sha256=MANIFEST_PIN)
    if branch=="held":
        # Bare no_original_observed JSON contains no identity. We only use it as part of
        # an independently replayed, specifically enrolled query / DB / signer / exact-cut tuple.
        require(doc=={"status":"no_original_observed","receipt":None} and
                ref["status"]=="unknown" and ref["reason"]=="no_completed_local_effect_at_pinned_cut" and
                ref["occurrence"] is None)
        view.update(status="no_original_observed_at_this_paper_cut",read_evidence=src,
                    draft=f"No original-execution receipt was observed for this paper order at local journal cut {q['exactHead']['seq']}. That does not establish what happened later or at a venue.")
        return view
    rec=doc["receipt"];b=rec["body"];order=b["order"];v=b["executed"];known=b["knownBy"]
    require(doc["status"]=="verified_local_original" and b["type"]=="orderguard.local-paper.original-execution.v1"
            and b["source"]=="L8_local_full_at_trusted_price" and b["scope"]==scope
            and b["revision"]==1 and b["order"]["id"]==q["orderId"] and
            order["clientId"]==q["clientOrderId"] and order["actionHash"]==q["actionHash"]
            and known["eventType"]==("approved" if branch=="approved" else "filled")
            and 0<known["seq"]<=q["exactHead"]["seq"]
            and (known["seq"]!=q["exactHead"]["seq"] or rec["eventHash"]==q["exactHead"]["hash"])
            and type(v["units"]) is int and v["units"]>0 and v["unit"]=="instrument_units"
            and v["priceUsdPerUnit"]=="10" and order["symbol"]=="SYN"
            and doc["actionAuthority"] is False and doc["venueAck"] is None and doc["correction"] is None
            and len(b["executionOccurrenceId"])==32 and len(rec["eventHash"])==64 and len(rec["signature"])>0)
    checked=ref["occurrence"]
    require(ref["status"]=="verified_local_original_occurrence" and ref["scope"]==scope and
            ref["original"]==order and ref["source_cut"]["physical_sha256"]==pins[db] and
            ref["source_cut"]["native_head"]==q["exactHead"] and checked["id"]==b["executionOccurrenceId"]
            and checked["revision"]==b["revision"] and checked["source_event_type"]==known["eventType"]
            and checked["source_event_seq"]==known["seq"] and checked["source_event_hash"]==rec["eventHash"]
            and checked["executed"]==v and checked["signature_verified"] is True and
            checked["publisher_public_key_spki_sha256"]==scope["sourceKeySha256"])
    detail=dict(local_occurrence_id=b["executionOccurrenceId"],record_kind="original",
                occurrence_revision=b["revision"],local_event_seq=known["seq"],local_event_hash=rec["eventHash"],
                source_key_sha256=scope["sourceKeySha256"],signature_evidence="independently verified against enrolled local paper source key",
                units_of_this_occurrence=v["units"],symbol=order["symbol"],price_usd_per_unit=v["priceUsdPerUnit"])
    view.update(status="verified_original_paper_occurrence",read_evidence=src,paper_original=detail,
                draft=f"At local journal cut {q['exactHead']['seq']}, the paper receiver's signed receipt identifies an original execution of {v['units']} {order['symbol']} at ${v['priceUsdPerUnit']} per unit. That is this occurrence's size, not a revised cumulative total. It establishes neither a correction nor a venue execution.")
    return view

if __name__=="__main__":
    a=argparse.ArgumentParser(description=__doc__);a.add_argument("selector")
    a.add_argument("--expected-scope");a.add_argument("--expected-original");a.add_argument("--expected-cut")
    print(json.dumps(read(**vars(a.parse_args())),indent=2,sort_keys=True))
