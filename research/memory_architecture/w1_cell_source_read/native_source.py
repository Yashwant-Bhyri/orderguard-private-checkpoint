"""Read the new writer record, if present. Caller already isolated/verifies the closed image and row visibility."""
import hashlib
from orderguard_memory.locator import SourceSpan
def native_source(m,tab,rid,col,quote,row_source,row_since,val):
    db=m.db
    if db.execute("SELECT 1 FROM sqlite_schema WHERE type='table' AND name='cell_sources_v1'").fetchone() is None:
        return None
    # Legacy user-defined tables can occupy this name. They are not the provenance system.
    if db.execute("SELECT 1 FROM tables_ WHERE name='cell_sources_v1'").fetchone():return None
    cols=("mode","attesting_row_id","source_id","source_n","source_log_hash","span_status","source_field","start_byte","end_byte","span_sha256")
    if not {"row_id","col",*cols}<=set(c[1] for c in db.execute("PRAGMA table_info(cell_sources_v1)")):
        return {"status":"UNVERIFIABLE_NATIVE_CELL_SOURCE","native_supplier_receipt":None,"proof":None}
    def record(rowid):
        r=db.execute("SELECT "+",".join(cols)+" FROM cell_sources_v1 WHERE row_id=? AND col=?",(rowid,col)).fetchone()
        return dict(zip(cols,r)) if r else None
    bad={"status":"UNVERIFIABLE_NATIVE_CELL_SOURCE","native_supplier_receipt":None,"proof":None}
    explicit={"supplied","changed","reattested"}
    r=record(rid)
    if not r or r["span_status"]=="legacy_unknown":
        return None  # caller's optional legacy path is labeled retrospective, not a receipt
    if r["mode"] not in explicit|{"inherited"} or type(r["attesting_row_id"])!=int:return bad
    target=r["attesting_row_id"];root=record(target)
    if root is None or root["mode"] not in explicit or root["attesting_row_id"]!=target:return bad
    if r["mode"] in explicit and (target!=rid or r["source_id"]!=row_source):return bad
    if r["mode"]=="inherited" and target==rid:return bad
    if any(r[key]!=root[key] for key in cols if key!="mode"):return bad
    source=m.get(r["source_id"])
    if not source or source["seen_at"]>row_since:return bad
    if db.execute("SELECT n,hash FROM log WHERE id=?",(r["source_id"],)).fetchone()!=(r["source_n"],r["source_log_hash"]):return bad
    if db.execute(f'SELECT source,"{col}" FROM "{tab}" WHERE row_id=?',(target,)).fetchone()!=(r["source_id"],val):return bad
    if db.execute("SELECT quote FROM quotes WHERE row_id=? AND col=?",(target,col)).fetchone()!=(quote,):return bad
    receipt={k:r[k] for k in ("mode","attesting_row_id","source_id","source_n","source_log_hash","span_status")}
    if r["span_status"] in ("ambiguous","normalized_only"):
        if any(r[k] is not None for k in ("source_field","start_byte","end_byte","span_sha256")):return bad
        return {"status":"RECORDED_SOURCE_NO_EXACT_SPAN","native_supplier_receipt":receipt,"proof":None}
    field,lo,hi=r["source_field"],r["start_byte"],r["end_byte"]
    if r["span_status"]!="exact" or field not in ("title","body") or type(lo)!=int or type(hi)!=int:return bad
    try:
        ptr=SourceSpan.pin(r["source_id"],field,source[field],lo,hi)
        reopened=ptr.resolve(r["source_id"],field,source[field])
    except ValueError:return bad
    if reopened!=quote or hashlib.sha256(reopened.encode()).hexdigest()!=r["span_sha256"]:return bad
    return {"status":"RECORDED_CELL_SOURCE_EXACT","native_supplier_receipt":receipt,
            "proof":{"source_id":r["source_id"],"source_seen_at":source["seen_at"],"field":field,
                     "field_sha256":ptr.revision_sha256,"utf8_bytes":[lo,hi],"quote_sha256":r["span_sha256"]}}
