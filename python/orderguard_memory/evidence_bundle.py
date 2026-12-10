"""Read bounded, exact Memory evidence from a pinned, closed snapshot. Never an authorization.

Memory.get alone has no native bitemporal revision catalog. v1 accepts an explicit,
independently trusted, scope-specific catalog in the snapshot; otherwise it says GAP.
Input bytes must represent a self-contained SQLite export (no unmerged WAL). Do not
use this method to inspect live files. Its time units are the catalog issuer's integer
valid ticks and distinct, monotone knowledge cuts, not Memory.seen_at.
"""
from __future__ import annotations

from contextlib import closing, contextmanager
import hashlib
import json
import re
import sqlite3
from dataclasses import dataclass
from .store import Memory
from .locator import LocatorError, SourceSpan

SCHEMA = "orderguard.memory.evidence-bundle/v1"
CATALOG = "orderguard.memory.pinned-catalog/v1"
MAX_SNAPSHOT = 4 * 1024 * 1024
MAX_DOCUMENT = 128 * 1024
MAX_VERSIONS, MAX_CLAIMS, MAX_DEPS = 128, 24, 12
MAX_SPAN, MAX_BUNDLE = 4096, 32768
_ID = re.compile(r"[A-Za-z0-9_./:-]{1,128}\Z")
_HEX = re.compile(r"[a-f0-9]{64}\Z")


@dataclass(frozen=True)
class CatalogPin:
    """From trusted configuration/export capture, never use hashes supplied by the input dataset alone."""
    snapshot_sha256: str
    scope: str
    catalog_id: str | None = None
    catalog_sha256: str | None = None


@dataclass(frozen=True)
class ClaimRequest:
    key: str
    expected_revision: str | None = None


class _Stop(Exception):
    def __init__(self, code, key=None):
        super().__init__(code)
        self.code, self.key = code, key


def _need(v, code, key=None):
    if not v:
        raise _Stop(code, key)


def _id(v):
    return isinstance(v, str) and _ID.fullmatch(v) is not None


def _hex(v):
    return isinstance(v, str) and _HEX.fullmatch(v) is not None


def _tick(v):
    return type(v) is int and 0 <= v < 2**63


def _h(b):
    return hashlib.sha256(b).hexdigest()


def _unique(pairs):
    d = dict(pairs)
    _need(len(d) == len(pairs), "INVALID_CATALOG")
    return d


def _read(mem, sid, kind, scope):
    obj = mem.get(sid)
    _need(obj is not None, "MISSING_EVIDENCE")
    _need(obj["id"] == sid and obj["kind"] == kind and obj["origin"] == scope, "SOURCE_BINDING_MISMATCH")
    body = obj["body"]
    _need(isinstance(body, str) and len(body) <= MAX_DOCUMENT, "RESOURCE_LIMIT")
    raw = body.encode("utf-8")
    _need(len(raw) <= MAX_DOCUMENT, "RESOURCE_LIMIT")
    return body, raw


def _parse(body, scope, known, required_through=None):
    cat = json.loads(body, object_pairs_hook=_unique)
    _need(isinstance(cat, dict) and set(cat) == {"schema", "scope", "through_cut", "revisions"}
          and cat["schema"] == CATALOG and cat["scope"] == scope and _tick(cat["through_cut"]), "INVALID_CATALOG")
    _need(known <= cat["through_cut"], "COVERAGE_GAP")
    _need(required_through is None or required_through == cat["through_cut"], "CATALOG_FRONTIER_MISMATCH")
    versions = cat["revisions"]
    _need(isinstance(versions, list) and len(versions) <= MAX_VERSIONS, "RESOURCE_LIMIT")
    index = {}
    for v in versions:
        _need(isinstance(v, dict) and set(v) == {"key","revision","previous","known_from","valid_from","valid_until","deps","pointer"}, "INVALID_CATALOG")
        k,r,p=v["key"],v["revision"],v["previous"]
        _need(_id(k) and _id(r) and (p is None or _id(p)) and _tick(v["known_from"]) and v["known_from"] <= cat["through_cut"]
              and _tick(v["valid_from"]) and (v["valid_until"] is None or (_tick(v["valid_until"]) and v["valid_until"]>v["valid_from"])), "INVALID_CATALOG")
        deps=v["deps"]; ref=v["pointer"]
        _need(isinstance(deps,list) and len(deps)<=MAX_DEPS, "RESOURCE_LIMIT")
        _need(all(isinstance(x,dict) and set(x)=={"key","revision"} and _id(x["key"]) and _id(x["revision"]) for x in deps)
              and len({x["key"] for x in deps})==len(deps), "INVALID_CATALOG")
        _need(isinstance(ref,dict) and set(ref)=={"source_id","source_sha256","start","end","span_sha256"}
              and _id(ref["source_id"]) and _hex(ref["source_sha256"]) and _hex(ref["span_sha256"])
              and _tick(ref["start"]) and _tick(ref["end"]) and 0<ref["end"]-ref["start"]<=MAX_SPAN, "INVALID_CATALOG")
        history=index.setdefault(k,{})
        _need(r not in history, "INVALID_CATALOG")
        history[r]=v
    for arr in index.values():
        for v in arr.values():
            p=arr.get(v["previous"]) if v["previous"] is not None else None
            if v["previous"] is not None:
                _need(p is not None and p["known_from"]<v["known_from"] and
                      (p["valid_from"],p["valid_until"])==(v["valid_from"],v["valid_until"]), "INVALID_CORRECTION_LINK")
    return index


@contextmanager
def _pinned_catalog(snapshot, pin, known_cut, required_catalog_through=None):
    """Bounded read-only connection and independently pinned index."""
    _need(type(snapshot) is bytes and 0<len(snapshot)<=MAX_SNAPSHOT, "RESOURCE_LIMIT")
    _need(_h(snapshot)==pin.snapshot_sha256, "SNAPSHOT_DIGEST_MISMATCH")
    _need(pin.catalog_id is not None and pin.catalog_sha256 is not None, "NATIVE_BITEMPORAL_CATALOG_NOT_REPRESENTED")
    _need(_id(pin.catalog_id) and _hex(pin.catalog_sha256), "INVALID_PIN")
    # A closed DELETE-journal SQLite image only. Do not interpret incomplete WAL exports.
    _need(snapshot[:16]==b"SQLite format 3\x00" and snapshot[18:20]==b"\x01\x01", "UNSUPPORTED_SNAPSHOT")
    with closing(sqlite3.connect(":memory:", isolation_level=None)) as conn:
        _need(hasattr(conn,"deserialize") and hasattr(conn,"setlimit"), "SQLITE_BOUNDED_READER_UNAVAILABLE")
        conn.deserialize(snapshot)
        conn.execute("PRAGMA query_only=ON")
        conn.execute("PRAGMA trusted_schema=OFF")
        conn.setlimit(sqlite3.SQLITE_LIMIT_LENGTH,MAX_DOCUMENT*2)
        conn.setlimit(sqlite3.SQLITE_LIMIT_SQL_LENGTH,4096)
        # Cap SQLite work in addition to the snapshot/row/output byte limits.
        ticks=0
        def stop_large_work():
            nonlocal ticks
            ticks+=1
            return int(ticks>1000)
        conn.set_progress_handler(stop_large_work,1000)
        # Memory() would initialize a missing store: prevent that path entirely.
        row=conn.execute("SELECT type FROM sqlite_master WHERE name='log'").fetchone()
        _need(row==("table",), "UNSUPPORTED_MEMORY_SCHEMA")
        mem=Memory(db=conn)
        body,raw=_read(mem,pin.catalog_id,"memory-evidence-catalog-v1",pin.scope)
        _need(_h(raw)==pin.catalog_sha256, "CATALOG_DIGEST_MISMATCH")
        index=_parse(body,pin.scope,known_cut,required_catalog_through)
        yield mem, index


def _eligible_heads(index, key, valid_at, known_cut, expected=None):
    history = index.get(key)
    _need(history is not None, "MISSING_EVIDENCE", key)
    def valid(v):
        return v["valid_from"] <= valid_at and (v["valid_until"] is None or valid_at < v["valid_until"])
    if expected is not None:
        requested = history.get(expected)
        _need(requested is not None, "MISSING_EVIDENCE", key)
        _need(requested["known_from"] <= known_cut, "NOT_YET_KNOWN", key)
        _need(valid(requested), "OUTSIDE_VALIDITY", key)
    known = [v for v in history.values() if v["known_from"] <= known_cut]
    _need(known, "NOT_YET_KNOWN", key)
    live = [v for v in known if valid(v)]
    _need(live, "OUTSIDE_VALIDITY", key)
    replaced = {v["previous"] for v in live if v["previous"] is not None}
    return [v for v in live if v["revision"] not in replaced]


class _ProofReader:
    """Validate declared source paths and keep one shared size budget."""
    def __init__(self, mem, index, scope, valid_at, known_cut, *, excluded_key=None):
        self.mem, self.index, self.scope = mem, index, scope
        self.valid_at, self.known_cut, self.excluded_key = valid_at, known_cut, excluded_key
        self.done, self.visiting = {}, set()
        self.used, self.direct_count = 0, 0

    def _reserve(self):
        _need(len(self.done) + len(self.visiting) + self.direct_count < MAX_CLAIMS, "RESOURCE_LIMIT")

    def _verify_span(self, v):
        key, ref = v["key"], v["pointer"]
        try:
            text, _ = _read(self.mem, ref["source_id"], "memory-evidence-source-v1", self.scope)
        except _Stop as exc:
            raise _Stop(exc.code, key) from exc
        span = SourceSpan(ref["source_id"], "body", ref["source_sha256"], ref["start"], ref["end"])
        try:
            quote = span.resolve(ref["source_id"], "body", text)
        except LocatorError as exc:
            raise _Stop("PROOF_MISMATCH", key) from exc
        raw = quote.encode("utf-8")
        _need(_h(raw) == ref["span_sha256"], "PROOF_MISMATCH", key)
        self.used += len(raw)
        _need(self.used <= MAX_BUNDLE, "RESOURCE_LIMIT")
        return {"key":key, "revision":v["revision"], "known_from":v["known_from"], "valid_from":v["valid_from"],
                "valid_until":v["valid_until"], "dependencies":v["deps"], "source_field":"body",
                "encoding":"UTF-8", **ref, "quote":quote}

    def _dependencies(self, v):
        for dep in v["deps"]:
            self.resolve(dep["key"], dep["revision"])

    def inspect_direct(self, v):
        self._reserve()
        self.direct_count += 1
        self._dependencies(v)
        span = self._verify_span(v)
        del span["dependencies"]
        return span

    def resolve(self, key, expected):
        _need(key != self.excluded_key and key not in self.visiting, "DEPENDENCY_CYCLE", key)
        heads = _eligible_heads(self.index, key, self.valid_at, self.known_cut, expected)
        _need(len(heads) == 1, "AMBIGUOUS_EVIDENCE", key)
        v = heads[0]
        _need(expected is None or expected == v["revision"], "SUPERSEDED", key)
        if key in self.done:
            return
        self._reserve()
        self.visiting.add(key)
        try:
            self._dependencies(v)
            self.done[key] = self._verify_span(v)
        finally:
            self.visiting.remove(key)


def read_evidence_bundle(snapshot: bytes, pin: CatalogPin, requests: tuple[ClaimRequest, ...], *,
                         valid_at: int, known_cut: int, required_catalog_through: int | None = None) -> dict:
    """JSON-compatible paper-preview evidence; fail closed without returning partial spans.

    The exact supplied key(s) and every pinned dependency must resolve. A pin names a
    trusted catalog of coverage, not a cryptographic attestation of the source's claims.
    Supersession requires an explicit correction chain, never latest-write-wins ties.
    'NOT_YET_KNOWN' is disclosed only for an explicitly named trusted key/revision.
    No search, external model, input mutation, production adapter or live call.
    """
    base={"schema":SCHEMA,"status":"INCOMPLETE","preview_evidence_ready":False,"authorizes_action":False,
          "basis":None,"native_bitemporal_coverage":"NOT_REPRESENTED",
          "catalog_authenticity":"not_verified","proofs":[]}
    try:
        _need(isinstance(pin,CatalogPin) and _id(pin.scope) and _hex(pin.snapshot_sha256)
              and _tick(valid_at) and _tick(known_cut) and isinstance(requests,tuple) and 0<len(requests)<=MAX_CLAIMS
              and (required_catalog_through is None or _tick(required_catalog_through))
              and all(isinstance(r,ClaimRequest) and _id(r.key) and (r.expected_revision is None or _id(r.expected_revision)) for r in requests)
              and len({r.key for r in requests})==len(requests), "INVALID_REQUEST")
        base.update(scope=pin.scope,valid_at=valid_at,known_cut=known_cut)
        with _pinned_catalog(snapshot, pin, known_cut, required_catalog_through) as (mem, index):
            reader = _ProofReader(mem, index, pin.scope, valid_at, known_cut)
            for request in requests:
                reader.resolve(request.key, request.expected_revision)
            base.update(status="EVIDENCE_RESOLVED",preview_evidence_ready=True,proofs=list(reader.done.values()),
                        basis="externally_pinned_catalog_and_memory_source_bytes",
                        catalog_authenticity="trusted_caller_pin_not_signature_verification",
                        snapshot_sha256=pin.snapshot_sha256,catalog_sha256=pin.catalog_sha256,requested=[r.key for r in requests])
    except _Stop as e:
        base["status"]=e.code
        if e.key is not None:base["unresolved_key"]=e.key
    except (sqlite3.Error,UnicodeError,ValueError,KeyError,TypeError,RecursionError,OverflowError):
        base["status"]="INVALID_OR_UNREADABLE_EVIDENCE"
    return base
