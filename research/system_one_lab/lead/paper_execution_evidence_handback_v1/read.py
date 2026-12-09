"""Read one enrolled paper source at its own cut. Does not drive a receiver or resolve a venue."""
from __future__ import annotations
import argparse
import hashlib
import importlib.util
import json
from pathlib import Path

HERE = Path(__file__).resolve().parent
ORDER = HERE.parents[2] / "order_engine"
GAP = ORDER / "paper_corrective_lifecycle_v1"
NATIVE = ORDER / "paper_revocation_race_v1"
PIN_PHYSICAL_READER = "ac20b126f194f2ad323b11710a9bde5a47532b40b4a6fc72a32170fd9afe33ed"
PIN_GAP = "508068c030f0b9f5f0d1d3495d05c817b1babec97161dddde61457a2aa9d8f1e"
PIN_REVIEW = "435ed304e8b6512919700c036d8c62eec65a3948e69ab3422e36cc448bdbef80"
PIN_DATABASE = "d4bd8a69001a389059ee23c46a7029325965cebb6018f40327663e933cad90b2"
PIN_MANIFEST = "07c6378165367b6cd0afd1bf3b579c9dd04a234b42cb2b2703b469c06509bb11"
SCHEMA = "og.operator.paper-execution-evidence/1"
CHECKED = HERE.parent / "authority_math_adapter" / "checked_view.py"

def sha(b):
    return hashlib.sha256(b).hexdigest()

def ensure(value):
    if not value:
        raise ValueError("unsupported source")

def pinned(path, pin):
    data = path.read_bytes()
    ensure(sha(data) == pin)
    return data

def render(values, *, subject, scope, receipt, cut, kind, pins, draft):
    # The allowlist below enrolls the original inputs; this derived digest binds the projection
    # to the existing checked-vs-advisory display. It is not a new source signature.
    spec = importlib.util.spec_from_file_location("og_execution_evidence_checked", CHECKED)
    c = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(c)
    fact = dict(status="observed", subject=subject, scope=scope, unit="paper asset units",
                source_kind=kind, known_at=cut, effective_at="named local cut only",
                values=values, evidence_receipts=pins,
                claim_limit="Distinct local source only; no current venue state, cash, permission or delivered report.")
    return dict(schema=SCHEMA, status="observed_bounded_source", draft=draft,
                scope=scope, current_local_order_receipt=receipt,
                evidence=c.combine(fact, expected_fact_sha256=c.receipt_digest(fact)),
                **limits())

def limits():
    return dict(verified_execution_replacement=None, corrected_execution_total=None,
                current_working_units=None, available_cash=None, venue_outcome=None,
                owner_delivery=None, dispatch_allowed=False, reader_applied_events=False)

def unknown():
    return dict(schema=SCHEMA,status="not_established",scope=None,current_local_order_receipt=None,
                evidence=None,draft="The selected source does not establish an order receipt or an execution correction for this original.",
                **limits())

def aggregate(source):
    cp = source["checkpoint"]
    proposals = source["native_reconciliation_proposals_not_applied"]
    ensure(cp["entries"] == 3 and cp["prior_order_cumulative_units"] == 39 and
           source["unchanged_source_head_after_two_reads"] is True and
           source["current_corrected_units"] is None and
           source["any_proposal_identifies_original_execution_or_replacement"] is False and
           source["cash_or_reservation_release_established_by_this_probe"] is False)
    prior = cp["prior_order_cumulative_units"]
    surface = source["fictional_external_order_total_units"]
    ensure(type(prior) is int and type(surface) is int and surface < prior and
           all(p["filled"] == prior for arm in proposals.values() for p in arm if p["kind"]=="transition") and
           all(p["order_id"] == "paper-source-gap" for arm in proposals.values()
               for p in arm if p["kind"]=="transition"))
    vals = dict(prior_local_order_cumulative_units=prior,
                hypothetical_input_cumulative_units=surface,
                report_from_venue=None, original_execution_id=None,
                business_execution_revision_id=None)
    return render(vals,subject="paper-source-gap",scope="isolated C12 rehearsal",
                  kind="C12 in-memory checkpoint and hypothetical reconciliation input",cut=cp["local_chain_head"],
                  pins=[PIN_GAP],receipt=None,
                  draft=f"The in-memory paper ledger recorded {prior} units at its earlier cut. The test then supplied {surface} as a hypothetical cumulative total. No accepted record links it to a particular execution. The corrected total is unknown; the test applied no change or release.")

def native(raw):
    m = pinned(NATIVE/"pins.txt",PIN_MANIFEST).decode().splitlines()
    ensure(PIN_REVIEW+"  cases/clean/review.json" in m and PIN_DATABASE+"  cases/clean/receiver.sqlite" in m)
    pinned(NATIVE/"cases/clean/receiver.sqlite",PIN_DATABASE)
    c = raw["at_cut"]; s=raw["scope"]; h=raw["handoff"]; r=h["native_call"]["call_return"]
    [row]=c["orders_for_original"]; [event]=c["events"]; sdk=h["sdk_result"]
    ensure(raw["schema"]=="og.paper-revocation-cut/1" and c["physical_sha256"]==PIN_DATABASE and
           c["chain_verified"] is True and c["closed_source_only"] is True and
           s["receiver_epoch"]==c["receiver_epoch"] and s["mandate_id"]==c["mandate_id"] and
           s["client_order_id"]==row["client_order_id"]==sdk["idempotency_key"]=="paper-original" and
           h["sdk_received_native_reply"] is True and h["source"]=="observed_local_call_return" and
           h["sdk_type"]=="Fill" and r["decision"]==row["status"]==event["type"]=="filled" and
           r["orderId"]==row["order_id"]==event["order_id"]==sdk["order_id"] and
           event["seq"]==c["cut"]["seq"] and event["hash"]==c["cut"]["hash"] and
           row["quantity"]==sdk["quantity"]==40 and row["symbol"]==sdk["symbol"]=="SYN" and
           h["venue_ack"] is None and raw["venue_ack"] is None)
    # A separately produced closed-source projection confirms which local occurrence is present.
    # Neither its event hash nor the SDK's order ID is an external execution ID.
    phys = json.loads(pinned(ORDER/"paper_execution_source_gap_v1/native-full-fill.json",PIN_PHYSICAL_READER))
    q=phys["source"]; orig=phys["original"]
    ensure(q["physical_sha256"]==c["physical_sha256"] and q["native_head"]==c["cut"] and
           q["native_event_seq"]==event["seq"] and q["native_event_hash"]==event["hash"] and
           all(phys["scope"][k]==s[k] for k in ("tenant","book","mandate_id","receiver_epoch")) and
           orig["client_order_id"]==s["client_order_id"] and orig["native_order_id"]==row["order_id"] and
           phys["local_simulated_full_fill"]["units"]==row["quantity"] and
           phys["active_execution_revision"] is None and phys["replacement_or_bust"] is None)
    qty=row["quantity"]
    receipt=dict(kind="local_paper_filled_order_at_cut",original=s["client_order_id"],
                 local_order_id=row["order_id"], quantity=qty,unit=row["symbol"],
                 local_receiver_event_seq=event["seq"],local_receiver_event_hash=event["hash"])
    vals=dict(local_order_status=row["status"], original_order_qty=qty,
              bounded_paper_filled_qty=qty, local_sdk_observed_reply=True,
              original_execution_id=None,business_execution_revision_id=None)
    return render(vals,subject=s["client_order_id"],scope=s["receiver_epoch"]+"/book/"+s["book"],
                  kind="closed local paper order and matching retained SDK return",cut=c["cut"]["hash"],
                  pins=[PIN_REVIEW,PIN_DATABASE,PIN_PHYSICAL_READER],receipt=receipt,
                  draft=f"The enrolled paper receiver recorded a full {qty}-unit SYN fill and the local SDK received that reply. This is an order-level record at the displayed cut, not a venue confirmation or a receipt replacing an earlier execution.")

def read(branch,expected_original=None):
    try:
        ensure(branch in ("aggregate-only","native-order"))
        orig = "paper-source-gap" if branch=="aggregate-only" else "paper-original"
        if expected_original is not None and expected_original!=orig:
            return unknown()
        if branch=="aggregate-only":
            return aggregate(json.loads(pinned(GAP/"observation.json",PIN_GAP)))
        return native(json.loads(pinned(NATIVE/"cases/clean/review.json",PIN_REVIEW)))
    except (OSError, ValueError, KeyError, IndexError, TypeError, UnicodeError, ImportError):
        return unknown()

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("branch",choices=("aggregate-only","native-order"))
    p.add_argument("--expected-original")
    print(json.dumps(read(**vars(p.parse_args())),indent=2,sort_keys=True))
