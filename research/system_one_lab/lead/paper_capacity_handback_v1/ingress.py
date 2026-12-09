"""Owner-only private read helper; no account or ledger calls."""
import hashlib
import json
import re
from pathlib import Path
D=Path(__file__).resolve().parent

def sha(b):return hashlib.sha256(b).hexdigest()
def need(ok):
    if not ok: raise ValueError("not admitted")
def unique(pairs):
    obj={}
    for k,v in pairs:
        if k in obj:raise ValueError("duplicate field")
        obj[k]=v
    return obj
def read_bytes(raw, trusted_sha):
    need(isinstance(trusted_sha,str) and re.fullmatch("[0-9a-f]{64}",trusted_sha) and type(raw) is bytes and
         0<len(raw)<=256*1024 and sha(raw)==trusted_sha)
    obj=json.loads(raw.decode("utf8"),object_pairs_hook=unique,parse_constant=lambda _:(_ for _ in ()).throw(ValueError()))
    need(type(obj) is dict);return obj

def unavailable():
    # No passthrough of raw exception, query params or foreign membership/amount.
    return {"schema":"og.owner.paper-capacity-handback/1","status":"not_established","source_verified":False,
            "draft":"I can’t verify the local capacity outcome for your request from this evidence.",
            "earlier_check":None,"observed_final_reply":None,"local_amount_charged_at_cut":None,
            "available_cash":None,"venue_outcome":None,"permission":False,"may_retry":False,"draft_sent":False,"actions":[]}

def owner_fact(output):
    """Fail if the public surface starts copying nested or out-of-contract fields.
    Evidence sources may include other members. Never return or coerce arbitrary source/display text here.
    """
    allowed={"schema","status","source_verified","draft","earlier_check","observed_final_reply",
             "local_amount_charged_at_cut","available_cash","venue_outcome","permission","may_retry","draft_sent","actions"}
    need(type(output) is dict and set(output)==allowed)
    need(output["schema"]=="og.owner.paper-capacity-handback/1" and output["venue_outcome"] is None and
         output["available_cash"] is None and all(output[k] is False for k in ("permission","may_retry","draft_sent")) and
         output["actions"]==[])
    n=output["local_amount_charged_at_cut"]
    if n is not None:need(type(n) is dict and set(n)=={"minor_units","currency"} and
                          type(n["minor_units"]) is int and 0<=n["minor_units"]<=10**15 and n["currency"]=="USD")
    need(type(output["draft"]) is str and len(output["draft"])<=650)
    return output

def usd_minor(n):
    need(type(n) is int and 0<=n<=10**15)
    dollars,cents=divmod(n,100)
    return f"${dollars:,}"+(f".{cents:02d}" if cents else "")

def wording(earlier,receipt,charge):
    """Only native-consumer *normalized* statuses may select language. Never echo raw ids or text."""
    need(earlier is True or earlier is None)
    need(receipt in (None,"committed_to_paper_book","denied_by_capacity"))
    need(charge is None or (type(charge) is int and 0<=charge<=10**15))
    parts=[]
    if earlier:parts.append("Your paper request fit the limits at its earlier check. That was not a final commitment.")
    if receipt=="committed_to_paper_book":parts.append("The local paper ledger accepted the request.")
    if receipt=="denied_by_capacity":parts.append("The local ledger returned a capacity refusal for this request.")
    if charge is None:
        parts.append("I can’t verify an amount charged to the paper capacity limit.")
    elif charge==0:
        parts.append("No charge for your request was recorded at the verified cut.")
    else:
        parts.append(usd_minor(charge)+" was recorded against the paper limit for this request at the verified cut.")
    if receipt is None:parts.append("The original decision reply is not established here.")
    parts.append("This is not a cash balance, a venue execution, or permission to retry.")
    return " ".join(parts)
