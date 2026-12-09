"""Read a single staged telling history; no transport, receiver, service or live clock."""
from datetime import datetime, timezone
from hashlib import sha256
from pathlib import Path
import argparse
import json

HERE = Path(__file__).resolve().parent
C09 = HERE.parent / "c09_due_review_adapter"
PINS = {
    "observed.json": "9395877d4cf4ce9fdfebb6cc768894c068b75641b7c6eb47e56fd1da71a731ce",
    "report-v1.txt": "b9fc77d0270cf2c651b715fb9456ce1ff0515a5dbbeab0515626489f2fae2317",
    "addendum-v2.txt": "5545ad742024f605161ec8b374f23dfc5c741656b719fb109d1cba4c3d3199b6",
    "paper_owner_receipt.json": "27328da455bd6f305177b4f66f786834b781735cd80b3d5b766920babce347d6",
}
DEST = "paper-owner:north-gallery"
def pinned(path):
    raw = path.read_bytes()
    if sha256(raw).hexdigest() != PINS[path.name]:
        raise ValueError(f"pinned input differs: {path.name}")
    return raw

def instant(text):
    stamp = datetime.strptime(text, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    if stamp.strftime("%Y-%m-%dT%H:%M:%SZ") != text:
        raise ValueError("canonical UTC seconds required")
    return stamp

def document(record, version, filename):
    content = pinned(HERE / filename)
    return {"version":version, "scope":record["scope"], "destination":DEST,
            "occurrence_id":record["occurrence_id"], "written_at":record["window"]["through"],
            "source_state":record["state"], "source_c09_observation_sha256":PINS["observed.json"],
            "body_sha256":sha256(content).hexdigest(), "body_utf8":content.decode("utf8")}

def accepts(doc, receipt, as_of):
    """A local accepted receipt is still NOT proof a human read the message."""
    if not receipt: return False
    expected = {"schema":"og.simulated-owner-channel-receipt/v1", "mode":"paper_only",
                "issuer":"fictional-gallery-owner-channel", "status":"destination_accepted_bytes",
                "scope":doc["scope"], "occurrence_id":doc["occurrence_id"],
                "destination":doc["destination"], "document_version":doc["version"],
                "body_sha256":doc["body_sha256"]}
    if not all(receipt.get(k) == v for k,v in expected.items()): return False
    return instant(doc["written_at"]) <= instant(receipt["accepted_at"]) <= instant(receipt["recorded_at"]) <= as_of

def inspect(as_of, include_paper_channel=False):
    cut = instant(as_of)
    src = json.loads(pinned(C09 / "observed.json"))
    first, desk, later = (src[k] for k in ("first", "replay_with_ack", "separate_discharge"))
    if not (first["state"] == "review_due" and first["completion"] == "unknown" and
            first["scope"] == "North-gallery" and first["due_at"] == "2026-12-14T20:30:00Z" and
            desk["state"] == "already_acknowledged" and desk["completion"] == "unknown" and
            later["state"] == "review_already_discharged" and later["completion"] == "review_discharge_evidenced" and
            all((r['scope'],r['obligation'],r['occurrence_id']) == (first['scope'],first['obligation'],first['occurrence_id']) for r in (desk,later))):
        raise ValueError("unrecognized staged observations")
    docs = []
    if instant(first["window"]["through"]) <= cut:
        docs.append(document(first, "initial/v1", "report-v1.txt"))
    if instant(later["window"]["through"]) <= cut:
        addition = document(later, "addendum/v2", "addendum-v2.txt")
        addition["appends_to_body_sha256"] = docs[0]["body_sha256"]
        docs.append(addition)
    receipt = json.loads(pinned(HERE / "paper_owner_receipt.json")) if include_paper_channel else None
    for doc in docs:
        verified = accepts(doc, receipt, cut)
        doc.update({"paper_owner_channel":"destination_accepted_exact_bytes" if verified else "no_matching_receipt",
                    "human_read_status":"unknown", "actual_owner_delivery":"not_sent_by_this_adapter"})
    return {"schema":"og.paper.owner-draft-history/v1", "paper_as_of":as_of, "scope":first["scope"],
            "recipient":DEST, "actual_external_delivery":"not_attempted", "action":"none",
            "desk_inbox_ack":"evidenced" if instant(desk["window"]["through"])<=cut else "not_yet_evidenced",
            "review_completion":"registrar_evidenced" if len(docs)==2 else "unknown",
            "underlying_crate_arrival":"unknown", "documents":docs}

if __name__ == "__main__":
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("--as-of",required=True,help="simulated cutoff, UTC with Z")
    p.add_argument("--with-paper-receipt",action="store_true",help="include pre-pinned fictional channel receipt")
    a=p.parse_args()
    print(json.dumps(inspect(a.as_of,a.with_paper_receipt),ensure_ascii=False,indent=2))
