"""Read one visible native table cell from a single explicitly enrolled closed-paper image."""
import argparse, hashlib,json,re,sqlite3,sys
from contextlib import closing
from pathlib import Path
from datetime import datetime
D=Path(__file__).resolve().parent;sys.path.insert(0,str(D.parents[2]/"python"))
from orderguard_memory.store import Memory,NAME,squash
from orderguard_memory.locator import SourceSpan
from native_source import native_source
PH="1496e8db76f82b80ea1febfa5c94721fc58dc6dcfe97d0bb48e82d1b33cec566"
def sha(x):return hashlib.sha256(x).hexdigest()
def require(ok,why):
    if not ok:raise ValueError(why)
def utc(s):
    require(isinstance(s,str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9:]{8}Z",s),"CANONICAL_SEEN_TIME_REQUIRED")
    datetime.strptime(s,"%Y-%m-%dT%H:%M:%SZ")
def enrolled(name,scope):
    b=(D/"fixture/pins.json").read_bytes();require(sha(b)==PH,"NO_PIN")
    pins=json.loads(b);require(name in pins,"NOT_ENROLLED");pin=pins[name]
    require(pin["scope"]==scope and pin["closed_single_book"] is True,"SCOPE_NOT_ENROLLED")
    raw=(D/"fixture"/(name+".sqlite")).read_bytes()
    require(0<len(raw)<=8<<20 and sha(raw)==pin["sha256"],"CLOSED_IMAGE_MISMATCH")
    return raw,pin

def cell(name,scope,tab,rid,col,as_seen):
    raw,pin=enrolled(name,scope)
    return explain_closed(raw,pin,scope,tab,rid,col,as_seen)

def explain_closed(raw,pin,scope,tab,rid,col,as_seen):
    """Trusted caller must obtain its scope/digest policy separately, outside the requester.
    No untrusted policy parameter is exposed by the operator CLI."""
    require(pin["scope"]==scope and pin["closed_single_book"] is True,"SCOPE_NOT_ENROLLED")
    require(isinstance(raw,bytes) and 0<len(raw)<=8<<20 and sha(raw)==pin["sha256"],"CLOSED_IMAGE_MISMATCH")
    require(type(pin["through_n"]) is int and 0<pin["through_n"]<=4096,"UNSUPPORTED_PREFIX_BOUND")
    utc(as_seen)
    require(type(rid)==int and rid>0 and isinstance(tab,str) and NAME.fullmatch(tab) and isinstance(col,str) and NAME.fullmatch(col),"INVALID_SELECTOR")
    result={"scope":scope,"snapshot_sha256":pin["sha256"],"closed_source_log_through_n":pin["through_n"],
            "row_as_of_seen_at":as_seen,"actual_filing_commit_time":None,"business_effective_time":None,
            "table":tab,"row_id":rid,"column":col,"native_supplier_receipt":None,"world_fact_verified":False,"proof":None}
    with closing(sqlite3.connect(":memory:")) as db:
        db.deserialize(raw);db.execute("PRAGMA query_only=ON");m=Memory(db=db)
        require(m.verify() and db.execute("SELECT count(*),max(n) FROM log").fetchone()==(pin["through_n"],pin["through_n"]),"PREFIX_MISMATCH")
        schema=m.schema();require(tab in schema and col in schema[tab]["columns"],"UNKNOWN_TABLE_OR_COLUMN")
        # Use actual native seen-at projection; do not display invisible/superseded row ids.
        q=m.query(f'SELECT row_id,source,known_from,"{col}" FROM "{tab}" WHERE row_id={rid}',as_seen,limit=1)
        if "error" in q:raise ValueError("NATIVE_QUERY_REJECTED")
        if len(q["rows"])!=1:return result|{"status":"ROW_NOT_VISIBLE"}
        _,row_src,row_since,val=q["rows"][0];utc(row_since)
        result.update(row_version_source=row_src,row_version_seen_from=row_since,value=val)
        r=db.execute("SELECT quote FROM quotes WHERE row_id=? AND col=?",(rid,col)).fetchone()
        if r is None or not isinstance(r[0],str) or not squash(r[0]):return result|{"status":"NO_CELL_QUOTE"}
        quote=r[0];result["stored_cell_quote"]=quote
        recorded=native_source(m,tab,rid,col,quote,row_src,row_since,val)
        if recorded is not None:return result|recorded
        # Deliberately conservative: every visible source in this closed single-book slice,
        # not just documents which the model currently deems relevant, using writer's normalization.
        candidates=[]
        for (sid,) in db.execute("SELECT id FROM log ORDER BY n"):
            d=m.get(sid);utc(d["seen_at"])
            if d["seen_at"]<=row_since and squash(quote) in squash(d["title"]+" "+d["body"]):candidates.append(d)
        result["compatible_source_ids"]=[d["id"] for d in candidates]
        if len(candidates)!=1:return result|{"status":"AMBIGUOUS_COMPATIBLE_SOURCE" if candidates else "SOURCE_UNAVAILABLE"}
        d=candidates[0];hits=[]
        for field in ("title","body"):
            valraw=d[field].encode();qraw=quote.encode();start=0
            while (idx:=valraw.find(qraw,start))!=-1:
                hits.append((field,idx,idx+len(qraw)));start=idx+1
                if len(hits)>1:break
        if len(hits)!=1:return result|{"status":"AMBIGUOUS_SPAN" if hits else "NO_EXACT_SOURCE_BYTES"}
        field,lo,hi=hits[0];ptr=SourceSpan.pin(d["id"],field,d[field],lo,hi)
        require(ptr.resolve(d["id"],field,d[field])==quote,"SPAN_REOPEN_FAILED")
        return result|{"status":"ONE_COMPATIBLE_EXACT_SOURCE","source_role":"row version source" if d["id"]==row_src else "earlier compatible source, not row version source",
                       "proof":{"source_id":d["id"],"source_seen_at":d["seen_at"],"field":field,"field_sha256":ptr.revision_sha256,
                             "utf8_bytes":[lo,hi],"quote_sha256":sha(quote.encode())}}
if __name__=="__main__":
    p=argparse.ArgumentParser();p.add_argument("fixture",choices=["carried","ambiguous","normalized"]);p.add_argument("table");p.add_argument("row",type=int)
    p.add_argument("column");p.add_argument("--scope",required=True);p.add_argument("--seen-through",required=True)
    a=p.parse_args();print(json.dumps(cell(a.fixture,a.scope,a.table,a.row,a.column,a.seen_through),indent=2))
