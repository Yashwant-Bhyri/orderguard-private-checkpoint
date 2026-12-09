"""Read-only, independent inspection of *synthetic* fixture-reviewer proof SQLite only."""
from collections import Counter
from contextlib import closing
import hashlib
import json
import sqlite3

def packet_audit(outputs,db):
    """Check that the ordered IDs logged agree with the scoped, captured byte packet."""
    errors=Counter(); checked=no_packet=spans=0
    uri=db.resolve().as_uri()+"?mode=ro"
    with closing(sqlite3.connect(uri,uri=True)) as conn:
        for out in outputs:
            if out.get("op")!="decision":continue
            digest=out.get("packet_sha256")
            if digest is None:
                no_packet+=1;continue
            checked+=1
            scope=[out["tenant"],out["book"],"fixture-reviewer"]
            key=json.dumps(scope,ensure_ascii=True,separators=(",",":"))
            p=conn.execute("select b,digest,boundary,recipient from pkt where s=? and p=?",(key,out.get("packet_id"))).fetchone()
            if p is None: errors["missing_scoped_packet"]+=1;continue
            raw,dg,boundary,recipient=p
            if dg!=digest or hashlib.sha256(raw).hexdigest()!=digest: errors["packet_bytes_digest_mismatch"]+=1;continue
            packet=json.loads(raw)
            if (packet.get("scope")!=dict(zip(("tenant","book","role"),scope))
                    or packet.get("request_id")!=out.get("request_id")
                    or recipient!=packet.get("recipient") or boundary!="model_request"):
                errors["captured_scope_request_or_boundary_mismatch"]+=1
            facts=packet.get("facts");proof=packet.get("proof")
            if not isinstance(facts,dict) or not isinstance(proof,dict) or facts.keys()!=proof.keys():
                errors["proof_shape"]+=1;continue
            if [r.get("id") for r in facts.values()]!=out.get("evidence_ids"):
                errors["logged_order_not_captured_order"]+=1
            for kind,record in facts.items():
                r=proof[kind]
                if not isinstance(r,dict) or r.get("occ")!=record.get("id"):
                    errors["bad_proof_pointer"]+=1;continue
                src=conn.execute("select b,digest from src where s=? and occ=? and rev=?",(key,r.get("occ"),r.get("revision"))).fetchone()
                if src is None:
                    errors["no_scoped_source"]+=1;continue
                data,source_digest=src;lo,hi=r.get("start"),r.get("end")
                if source_digest!=r.get("source_digest") or hashlib.sha256(data).hexdigest()!=source_digest:
                    errors["source_digest_mismatch"]+=1;continue
                if type(lo) is not int or type(hi) is not int or not 0<=lo<hi<=len(data):
                    errors["invalid_source_span"]+=1;continue
                if (json.loads(data[lo:hi])!=record or record.get("kind")!=kind
                        or type(record.get("seq")) is not int or record["seq"]>packet.get("read_cut",-1)):
                    errors["captured_fact_not_visible_span"]+=1;continue
                spans+=1
    return {"pass":not errors,"decision_packets_checked_including_replays":checked,
            "decisions_without_packet":no_packet,"resolved_span_references_including_repeats":spans,
            "errors":dict(errors)}
