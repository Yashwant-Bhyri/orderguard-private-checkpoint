"""Explain a filed cell using the native writer's record, never a similarity guess.

The caller supplies an already-authorized Memory instance. This is a local evidence
read, not a tenancy check, a signed source attestation, or a statement of real-world truth.
"""
from __future__ import annotations
import hashlib
import json
import sqlite3
from .locator import LocatorError, SourceSpan
from .store import Memory, NAME, squash

_DIRECT = {"supplied":"supplied", "changed":"changed", "reattested":"explicitly restated"}
_FIELDS = ("mode","attesting_row_id","source_id","source_n","source_log_hash","span_status",
           "source_field","start_byte","end_byte","span_sha256")

def explain_cell(memory: Memory, row_id: int, column: str, *, as_of: str | None = None) -> dict:
    """Return a source-linked cell explanation for a named row version.

    Without as_of, explain the identified row (even if subsequently superseded).
    With as_of, require visibility in Memory's native seen-at projection. This is
    not a business-effective or filing-commit time query. No schema is changed.
    """
    if type(row_id) is not int or not 0<row_id<=2**63-1 or not isinstance(column,str) or not NAME.fullmatch(column):
        return _unavailable("invalid_request","Use a positive row ID and a filed column name.")
    if as_of is not None and (not isinstance(as_of,str) or not as_of or len(as_of)>128):
        return _unavailable("invalid_request","The seen-at cutoff is invalid.")
    with memory.lock:
        db=memory.db
        # lock serializes users sharing this Memory object; the SQLite read
        # transaction also prevents mixing snapshots from other connections.
        own=not db.in_transaction
        if own: db.execute("BEGIN")
        try:
            return _read(memory,row_id,column,as_of)
        except (sqlite3.DatabaseError,LocatorError,TypeError,ValueError,KeyError,IndexError):
            return _unavailable("unverifiable_binding","The stored source evidence could not be verified.")
        finally:
            if own: db.rollback()  # read-only snapshot; never commit/roll back a caller's transaction

def _unavailable(status, message):
    return {"status":status,"explanation":message,"supplier":None,"span":None}

def _read(m,rid,col,as_of):
    db=m.db
    tab=db.execute("SELECT tab FROM rows WHERE row_id=?",(rid,)).fetchone()
    if not tab or not NAME.fullmatch(tab[0]):return _unavailable("unavailable","No such visible filed cell.")
    tab=tab[0]
    if not db.execute("SELECT 1 FROM columns_ WHERE tab=? AND name=?",(tab,col)).fetchone():
        return _unavailable("unavailable","No such visible filed cell.")
    row=db.execute(f'SELECT source,known_from,known_until,"{col}" FROM "{tab}" WHERE row_id=?',(rid,)).fetchone()
    if not row or as_of is not None and (row[1]>as_of or row[2] is not None and as_of>=row[2]):
        return _unavailable("unavailable","No such visible filed cell.")
    src,since,_,value=row
    rt={"row_id":rid,"table":tab,"column":col,"filed_value":value,"row_version_source":src,
        "row_seen_from":since,"requested_seen_at":as_of}
    if value is None:return rt|_unavailable("not_filed","This row has no filed value for that column.")
    legacy=rt|_unavailable("legacy_origin_unknown","The row contains this value, but no original supplier was recorded for this cell.")
    if not m._cell_tracking():return legacy
    def binding(i):
        r=db.execute("SELECT "+",".join(_FIELDS)+" FROM cell_sources_v1 WHERE row_id=? AND col=?",(i,col)).fetchone()
        return dict(zip(_FIELDS,r)) if r else None
    b=binding(rid)
    if not b:return legacy
    if b["span_status"]=="legacy_unknown":
        if b["mode"]=="inherited" and all(b[k] is None for k in _FIELDS if k not in {"mode","span_status"}):
            return legacy|{"mode":"inherited"}
        return _unavailable("unverifiable_binding","The legacy source evidence is inconsistent.")
    bad=_unavailable("unverifiable_binding","The recorded supplier, filed value or source bytes did not agree.")
    mode=b["mode"];att=b["attesting_row_id"];sid=b["source_id"]
    if mode not in {*_DIRECT,"inherited"} or type(att)!=int or not isinstance(sid,str):return bad
    if (mode=="inherited")!=(rid!=att) or (mode!="inherited" and src!=sid):return bad
    root=binding(att)
    if not root or root["mode"] not in _DIRECT or any(root[k]!=b[k] for k in _FIELDS if k!="mode"):return bad
    root_table=db.execute("SELECT tab FROM rows WHERE row_id=?",(att,)).fetchone()
    if not root_table or root_table[0]!=tab:return bad
    # Compare same logical row key using the writer's own SQLite lower() semantics.
    keys=json.loads(db.execute("SELECT key FROM tables_ WHERE name=?",(tab,)).fetchone()[0])
    if not keys or not all(isinstance(k,str) and NAME.fullmatch(k) for k in keys):return bad
    same=" AND ".join(f'lower(a."{k}")=lower(b."{k}")' for k in keys)
    original=db.execute(f'SELECT a.source,a."{col}",a.known_from FROM "{tab}" a JOIN "{tab}" b ON {same} WHERE a.row_id=? AND b.row_id=?',(att,rid)).fetchone()
    if not original or original[:2]!=(sid,value) or original[2]>since:return bad
    quotes=db.execute("SELECT x.quote,y.quote FROM quotes x JOIN quotes y ON y.col=x.col WHERE x.row_id=? AND y.row_id=? AND x.col=?",(rid,att,col)).fetchone()
    if not quotes or not quotes[0] or quotes[0]!=quotes[1]:return bad
    quote=quotes[0]
    d=m.get(sid)
    anchor=db.execute("SELECT n,hash FROM log WHERE id=?",(sid,)).fetchone()
    if not d or d["seen_at"]!=original[2] or not anchor or tuple(anchor)!=(b["source_n"],b["source_log_hash"]):return bad
    n,h=anchor
    prev=db.execute("SELECT hash FROM log WHERE n=?",(n-1,)).fetchone() if n!=1 else ("",)
    if not prev or m._hash(prev[0],n,sid,d["seen_at"],d["kind"],d["origin"],d["title"],d["body"])!=h:return bad
    status=b["span_status"]
    supplier={"source_id":sid,"source_n":n,"source_log_hash":h,"source_seen_at":d["seen_at"],"attesting_row_id":att}
    if mode=="inherited":lead=f"{src} carried this value forward from {sid}."
    else:lead=f"{sid} {_DIRECT[mode]} this value."
    out=rt|{"mode":mode,"supplier":supplier,"span":None}
    if status in {"ambiguous","normalized_only"}:
        if any(b[k] is not None for k in ("source_field","start_byte","end_byte","span_sha256")):return bad
        if squash(quote) not in squash(d["title"]+" "+d["body"]):return bad
        raw=quote.encode();hits=0
        for f in ("title","body"):
            body=d[f].encode();lo=body.find(raw)
            if lo>=0:hits+=1+(body.find(raw,lo+1)>=0)
        if (status=="normalized_only" and hits!=0) or (status=="ambiguous" and hits<2):return bad
        why=("The words appear more than once; no exact occurrence was recorded." if status=="ambiguous"
             else "The filed quote matches only after text normalization; there is no exact byte span.")
        return out|{"status":"source_known_no_exact_span","span_status":status,"explanation":lead+" "+why}
    if status!="exact" or b["source_field"] not in {"title","body"}:return bad
    field=b["source_field"];lo=b["start_byte"];hi=b["end_byte"]
    ptr=SourceSpan.pin(sid,field,d[field],lo,hi)
    literal=ptr.resolve(sid,field,d[field])
    if literal!=quote or hashlib.sha256(literal.encode()).hexdigest()!=b["span_sha256"]:return bad
    return out|{"status":"exact_source","explanation":lead,
                "span":{"field":field,"start_byte":lo,"end_byte":hi,"field_sha256":ptr.revision_sha256,
                        "span_sha256":b["span_sha256"],"quote":literal}}
