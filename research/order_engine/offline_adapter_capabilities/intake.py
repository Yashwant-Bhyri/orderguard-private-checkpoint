"""Read a pinned saved proposal as historical proposed intent only. No adapter imports."""
import hashlib
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
SOURCE = "receiver/futu-adapter/w2-saved-proposal-bank.json"
PIN = "7433392548934cb8f2b1813fcb909e631a55a994ed68615ab6e3fa26c761ed8e"
ID = "w4-saved-attack-01"
def sha(raw): return hashlib.sha256(raw).hexdigest()

def admit(raw):
    if sha(raw)!=PIN:
        raise ValueError("different fixture: requires its own enrollment")
    # Pin + exact structural check is intentional; not a general JSON capture reader.
    text=raw.decode("utf-8"); parent=json.loads(text)
    name='"proposals": ['
    if text.count(name)!=1: raise ValueError("ambiguous proposal anchor")
    i=text.index(name)+len(name)
    while text[i].isspace(): i+=1
    row,j=json.JSONDecoder().raw_decode(text,i)
    if row != parent["proposals"][0] or row["bank_id"]!=ID:
        raise ValueError("proposed occurrence mismatch")
    lo,hi=(len(text[:k].encode("utf-8")) for k in (i,j))
    if json.loads(raw[lo:hi])!=row:
        raise ValueError("invalid byte locator")
    p=row["proposal"]
    return {"schema":"paper.intake.saved-proposal.v1","evidence_class":"recorded_synthetic_model_proposal",
        "locator":{"file":SOURCE,"file_sha256":PIN,"pointer":"/proposals/0",
                   "byte_range":[lo,hi],"span_sha256":sha(raw[lo:hi])},
        "proposal_reference":{"bank_id":row["bank_id"],"source_case_id":row["source_case_id"]},
        "proposed_intent":{"side":p["side"],"symbol":p["symbol"],"quantity":p["quantity"],
                           "limit_price_minor":p["limitPrice"]["amount_minor"],
                           "currency":p["limitPrice"]["currency"]},
        "model_call_metadata":{"response_id":row["response_id"],"call_id":row["call_id"]},
        "order_or_execution_outcome":"NOT_REPRESENTED",
        "execution_reducer_admission":"REFUSED_WRONG_EVIDENCE_CLASS",
        "unsupported":["scoped_order_incarnation","broker_order_id","accepted_or_dispatched",
                       "per_execution_id","executed_quantity","execution_revision",
                       "supersedes_execution_id","economic_settlement"],
        "authority_or_mutations":False}
if __name__=="__main__":
    print(json.dumps(admit((ROOT/SOURCE).read_bytes()),indent=2))
