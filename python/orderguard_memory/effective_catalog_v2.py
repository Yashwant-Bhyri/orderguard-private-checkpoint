"""One scoped atomic claim, fully superseded intervals, read-only paper evidence.

An independently trusted issuer may explicitly retract an ENTIRE prior interval and
replace it with a differently bounded interval at a new knowledge cut. No implied
carry-forward. Not a general dependency resolver, factual authority or trading gate.
"""
from __future__ import annotations
import hashlib
import json
import re
import sqlite3
from .evidence_bundle import CatalogPin
from .locator import LocatorError, SourceSpan
from .store import Memory

SCHEMA="orderguard.memory.whole-interval-catalog/v2"
RESULT="orderguard.memory.effective-claim/v2"
MAX_DB=4*1024*1024
MAX_DOC=64*1024
MAX_CHAIN=24
MAX_SPAN=2048
ID=re.compile(r"[a-zA-Z0-9_.:/-]{1,128}\Z")
HEX=re.compile(r"[a-f0-9]{64}\Z")
def _id(s):return type(s) is str and ID.fullmatch(s) is not None
def _hex(s):return type(s) is str and HEX.fullmatch(s) is not None
def _tick(t):return type(t) is int and 0<=t<2**63
def _interval(v):
    return isinstance(v,list) and len(v)==2 and _tick(v[0]) and _tick(v[1]) and v[0]<v[1]
def _sha(b):return hashlib.sha256(b).hexdigest()
def spec_sha256(revision):
    """Canonical, version-specific commitment to metadata, exact source span and predecessor."""
    return _sha(json.dumps(revision,sort_keys=True,separators=(",",":"),ensure_ascii=True,allow_nan=False).encode("ascii"))
class _Gap(Exception):pass
def _require(ok,code):
    if not ok:raise _Gap(code)
def _object(pairs):
    d=dict(pairs);_require(len(d)==len(pairs),"INVALID_CATALOG");return d
def _shape(obj,keys):return isinstance(obj,dict) and set(obj)==set(keys.split())
def _text(mem,sid,role,scope):
    row=mem.get(sid)
    _require(row is not None,"SOURCE_MISSING")
    _require(row["id"]==sid and row["kind"]==role and row["origin"]==scope,"SCOPE_OR_ROLE_MISMATCH")
    body=row["body"]
    _require(isinstance(body,str) and len(body)<=MAX_DOC,"RESOURCE_LIMIT")
    raw=body.encode("utf8");_require(len(raw)<=MAX_DOC,"RESOURCE_LIMIT")
    return body,raw

def _lineage(cat,scope,key,known):
    _require(_shape(cat,"schema scope key semantics known_from known_through complete history_count head history") and
             cat["schema"]==SCHEMA and cat["semantics"]=="sole_atomic_claim_replace_whole_interval" and cat["scope"]==scope,"INVALID_CATALOG")
    _require(cat["key"]==key,"KEY_NOT_COVERED")
    _require(cat["complete"] is True and _tick(cat["known_from"]) and cat["known_from"]==0 and _tick(cat["known_through"]),"LINEAGE_INCOMPLETE")
    _require(known<=cat["known_through"],"COVERAGE_GAP")
    seq=cat["history"];head=cat["head"]
    _require(isinstance(seq,list) and 0<len(seq)<=MAX_CHAIN,"RESOURCE_LIMIT")
    _require(type(cat["history_count"]) is int and cat["history_count"]==len(seq) and _shape(head,"id spec_sha256") and _id(head["id"]) and _hex(head["spec_sha256"]),"LINEAGE_INCOMPLETE")
    by={}
    for row in seq:
        _require(_shape(row,"id known_from valid dependencies source supersedes")
                 and _id(row["id"]) and _tick(row["known_from"]) and row["known_from"]<=cat["known_through"] and _interval(row["valid"]),"INVALID_REVISION")
        _require(row["dependencies"]==[],"DEPENDENCIES_UNSUPPORTED")
        p=row["source"]
        _require(_shape(p,"id field body_sha256 start end span_sha256") and _id(p["id"]) and p["field"]=="body"
                 and _hex(p["body_sha256"]) and _hex(p["span_sha256"]) and _tick(p["start"]) and _tick(p["end"])
                 and 0<p["end"]-p["start"]<=MAX_SPAN,"INVALID_POINTER")
        _require(row["id"] not in by,"AMBIGUOUS_LINEAGE")
        by[row["id"]]=row
    roots=[];children={}
    for row in seq:
        link=row["supersedes"]
        if link is None:roots.append(row["id"]);continue
        _require(_shape(link,"id spec_sha256 whole_interval") and _id(link["id"]) and _hex(link["spec_sha256"]) and _interval(link["whole_interval"]),"INVALID_SUPERSESSION")
        prior=by.get(link["id"])
        _require(prior is not None,"LINEAGE_INCOMPLETE")
        _require(link["id"] not in children,"AMBIGUOUS_LINEAGE")
        _require(prior["known_from"]<row["known_from"] and link["whole_interval"]==prior["valid"] and spec_sha256(prior)==link["spec_sha256"],"SUPERSESSION_MISMATCH")
        children[prior["id"]]=row["id"]
    _require(len(roots)==1,"AMBIGUOUS_LINEAGE")
    chain=[];cur=roots[0]
    while cur is not None:
        chain.append(by[cur]);cur=children.get(cur)
    _require(len(chain)==len(seq) and head["id"]==chain[-1]["id"] and head["spec_sha256"]==spec_sha256(chain[-1]),"LINEAGE_INCOMPLETE")
    return [v for v in chain if v["known_from"]<=known]

def resolve_effective_claim(snapshot:bytes,pin:CatalogPin,key:str,*,valid_at:int,known_cut:int)->dict:
    """Return a pinned literal proof, a *catalog-relative* no-applicable result, or a gap.

    No heuristic, ranking, fallback, current-state authorization or native receiver
    state. All earlier known revisions on a successful selection are reopened and
    verified. A supported absence is distinct from a missing/unverifiable source.
    """
    out={"schema":RESULT,"status":"INCOMPLETE","coverage_basis":"unverified","proof":None,
         "authorizes_action":False,"native_bitemporal_coverage":"NOT_REPRESENTED"}
    conn=None
    try:
        _require(type(snapshot) is bytes and 0<len(snapshot)<=MAX_DB,"RESOURCE_LIMIT")
        _require(isinstance(pin,CatalogPin) and _id(pin.scope) and _hex(pin.snapshot_sha256) and _id(key) and _tick(valid_at) and _tick(known_cut),"INVALID_REQUEST")
        out.update(scope=pin.scope,key=key,valid_at=valid_at,known_cut=known_cut)
        _require(_sha(snapshot)==pin.snapshot_sha256,"SNAPSHOT_DIGEST_MISMATCH")
        _require(pin.catalog_id is not None and pin.catalog_sha256 is not None,"NATIVE_LINEAGE_NOT_REPRESENTED")
        _require(_id(pin.catalog_id) and _hex(pin.catalog_sha256),"INVALID_REQUEST")
        _require(snapshot[:16]==b"SQLite format 3\x00" and snapshot[18:20]==b"\x01\x01","UNSUPPORTED_SNAPSHOT")
        conn=sqlite3.connect(":memory:",isolation_level=None)
        _require(hasattr(conn,"deserialize") and hasattr(conn,"setlimit"),"BOUNDED_READER_UNAVAILABLE")
        conn.deserialize(snapshot);conn.execute("PRAGMA query_only=ON");conn.execute("PRAGMA trusted_schema=OFF")
        conn.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,MAX_DOC*2);conn.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH,4096)
        steps=0
        def limit():
            nonlocal steps
            steps+=1;return int(steps>1000)
        conn.set_progress_handler(limit,1000)
        _require(conn.execute("SELECT type FROM sqlite_master WHERE name='log'").fetchone()==("table",),"UNSUPPORTED_SNAPSHOT")
        mem=Memory(db=conn)
        s,raw=_text(mem,pin.catalog_id,"memory-effective-catalog-v2",pin.scope)
        _require(_sha(raw)==pin.catalog_sha256,"CATALOG_DIGEST_MISMATCH")
        chain=_lineage(json.loads(s,object_pairs_hook=_object),pin.scope,key,known_cut)
        _require(chain,"NOT_YET_KNOWN")
        # Verify the withdrawn occurrence as well as the new occurrence. An unavailable
        # predecessor cannot turn into a claim that an interval is known to be empty.
        quote=None
        for row in chain:
            p=row["source"]
            body,_=_text(mem,p["id"],"memory-effective-source-v2",pin.scope)
            span=SourceSpan(p["id"],"body",p["body_sha256"],p["start"],p["end"])
            try:quote=span.resolve(p["id"],"body",body)
            except LocatorError as exc:raise _Gap("PROOF_MISMATCH") from exc
            _require(_sha(quote.encode())==p["span_sha256"],"PROOF_MISMATCH")
        selected=chain[-1];from_tick,to_tick=selected["valid"]
        out.update(coverage_basis="externally_pinned_complete_single_key_lineage",catalog_sha256=pin.catalog_sha256,
                   snapshot_sha256=pin.snapshot_sha256)
        if not from_tick<=valid_at<to_tick:
            # Do not expose out-of-range content as operative evidence.
            out.update(status="NO_APPLICABLE_EVIDENCE",absence_scope="only_the_declared_claim_in_the_pinned_catalog")
        else:
            out.update(status="EVIDENCE_RESOLVED",proof={"key":key,"revision":selected["id"],"valid_interval":selected["valid"],
                "known_from":selected["known_from"],"encoding":"UTF-8","quote":quote,**selected["source"]})
    except _Gap as e:out["status"]=str(e)
    except (sqlite3.Error,TypeError,ValueError,UnicodeError,RecursionError,OverflowError,KeyError):out["status"]="INVALID_OR_UNREADABLE_EVIDENCE"
    finally:
        if conn is not None:conn.close()
    return out
