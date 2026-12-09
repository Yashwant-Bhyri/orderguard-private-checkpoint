"""Small pure presentation helpers; never observe/mutate a ledger, call a venue, or send the draft."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import sys

D=Path(__file__).resolve().parent
sys.path.insert(0,str(D.parent/"authority_math_adapter"))
from checked_view import combine,receipt_digest

def sha(data):return hashlib.sha256(data).hexdigest()
def require(c):
    if not c:raise ValueError("unadmitted")
def unique(pairs):
    r={}
    for k,v in pairs:
        if k in r:raise ValueError("duplicate field")
        r[k]=v
    return r
def parse_registered(data,digest):
    require(type(data) is bytes and 0<len(data)<=128*1024 and sha(data)==digest)
    d=json.loads(data.decode('utf-8'),object_pairs_hook=unique)
    require(type(d) is dict)
    return d
def unknown(reason):
    return {"schema":"og.operator.revocation-handback/1","status":"not_established","reason":reason,
            "draft":"I can’t verify the sequence or the final local status of this paper request from this record.",
            "draft_sent":False,"permission":False,"may_resend":False,"receiver_final_status":None,"reservation_from_request":None,
            "disjoint_operator_control":None,"venue_outcome":None,"available_cash":None,"side_effects":[]}
def checked(scope, subject, cut, pins, values):
    fact={"subject":subject,"scope":scope,"unit":"one scoped paper request",
          "source_kind":"enrolled revocation paper fixture","known_at":cut,"effective_at":"receiver-local recorded stages only",
          "status":"observed","values":values,"evidence_receipts":pins,
          "claim_limit":"No financial permission, account completeness, live venue status, owner-message delivery or proof beyond this bounded paper path."}
    return combine(fact,expected_fact_sha256=receipt_digest(fact))

def owner_copy(*,quantity, earlier, known_decision, snapshot, request_reserve_zero):
    """Natural-language projection only. All arguments except quantity are finite, checked observations.
    Never interpolate model text, the second book, fiscal identity, or a receiver's arbitrary reason.
    """
    require((not earlier and quantity is None) or (type(quantity) is int and 0<quantity<=10**9))
    require(type(earlier) is bool and type(snapshot) is bool and type(request_reserve_zero) is bool)
    require(known_decision in (None,"denied_at_commit"))
    parts=[]
    if earlier:
        parts.append(f"The {quantity}-unit paper request passed the earlier check; that was not a final approval.")
    if known_decision=="denied_at_commit":
        parts.append("The paper receiver refused this request when it checked again after revocation.")
    if snapshot:
        parts.append("At the checked cut, the local ledger showed the mandate revoked and no matching order.")
    if request_reserve_zero:
        require(snapshot)
        parts.append("No reserve for this request was recorded at that cut.")
    if known_decision is None:
        parts.append("This read does not establish which reply the original caller received.")
    parts.append("This is a local paper record, not a venue confirmation. It grants no permission to retry or release cash.")
    return " ".join(parts)
