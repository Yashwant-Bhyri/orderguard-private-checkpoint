"""Opt-in read-only Look/librarian replay view for *sealed native Memory images* and independent scope pins."""
from __future__ import annotations
from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
import re
import sqlite3
import sys
from typing import Mapping

ROOT = Path(__file__).resolve().parents[3]
sys.path[:0] = [str(ROOT / "python"), str(ROOT / "research" / "memory_architecture")]
from orderguard_memory.store import Memory
from experiment import PrefixIndex, _tokens

MAX_ROWS = 4096
MAX_IMAGE = 12 << 20
MAX_TEXT = 6 << 20
COLS = ("id", "seen_at", "kind", "origin", "title", "body")
class Unsupported(ValueError):
    """No historically isolated transcript can be produced."""
def utc(x):
    if not isinstance(x, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", x):
        raise Unsupported("NONCANONICAL_UTC")
    try: datetime.strptime(x, "%Y-%m-%dT%H:%M:%SZ")
    except ValueError as e: raise Unsupported("INVALID_UTC") from e

@dataclass(frozen=True)
class PrefixPin:
    # Supplied by trusted caller *independently of* the Memory image or model;
    # one authorized book and an exhaustive source-id -> book classification through n.
    scope: str
    through_n: int
    through_hash: str
    as_of: str
    membership: Mapping[str, str]

class LookView:
    """Limited reader for Look.check + librarian.answer(use_tables=False), not a mutable Memory."""
    def __init__(self, db, as_of):
        self.db, self.as_of = db, as_of
        self.shortlists = []
    def get(self, item):
        row = self.db.execute("SELECT id,seen_at,kind,origin,title,body FROM log WHERE id=?", (item,)).fetchone()
        return dict(zip(COLS, row)) if row else None
    def search(self, words, k=8, as_of=None):
        if as_of != self.as_of: raise Unsupported("VIEW_CUTOFF_MISMATCH")
        if type(k) != int or not 1 <= k <= 64 or not isinstance(words,str) or len(words)>4096:
            raise Unsupported("QUERY_BOUND")
        q = _tokens(words)
        # Same FTS5 tokenizer, weights and term-OR as PrefixIndex.search, but declare the tie break.
        rows = self.db.execute("SELECT id FROM docs WHERE docs MATCH ? ORDER BY bm25(docs,0,2.0,1.0),id COLLATE BINARY LIMIT ?", (q,k)) if q else []
        ids = [r[0] for r in rows]
        self.shortlists.append(tuple(ids))
        return [self.get(i) for i in ids]

@contextmanager
def open_view(image: bytes, pin: PrefixPin, *, scope: str, as_of: str):
    """No file or live DB handle; pass one deliberately closed, bounded standalone native image.
    No external authority for pin or completeness is established by this function."""
    if not isinstance(image,bytes) or not 0<len(image)<=MAX_IMAGE: raise Unsupported("IMAGE_BOUND")
    if not isinstance(pin,PrefixPin) or not scope or pin.scope!=scope: raise Unsupported("SCOPE_PIN_REQUIRED")
    utc(as_of)
    if as_of != pin.as_of: raise Unsupported("CUTOFF_PIN_MISMATCH")
    if (type(pin.through_n)!=int or not 1<=pin.through_n<=MAX_ROWS
        or not isinstance(pin.through_hash,str) or not re.fullmatch("[a-f0-9]{64}",pin.through_hash)):
        raise Unsupported("INVALID_PREFIX_PIN")
    if not isinstance(pin.membership,Mapping) or len(pin.membership)!=pin.through_n: raise Unsupported("INCOMPLETE_SCOPE_MEMBERSHIP")
    membership = dict(pin.membership)
    if not all(type(v) is str and v and type(k) is str and k for k,v in membership.items()):
        raise Unsupported("INCOMPLETE_SCOPE_MEMBERSHIP")
    with closing(sqlite3.connect(":memory:")) as source, closing(PrefixIndex()) as prefix:
        # Fail closed if the driver can't consume the single standalone image. No URI fallback.
        try:
            source.deserialize(image)
            source.execute("PRAGMA trusted_schema=OFF")
            source.execute("PRAGMA query_only=ON")
            if not source.execute("SELECT 1 FROM sqlite_schema WHERE name='log' AND type='table'").fetchone():
                raise Unsupported("NATIVE_LOG_MISSING")
            rows=source.execute("SELECT n,id,seen_at,kind,origin,title,body,hash FROM log WHERE n>=1 AND n<=? ORDER BY n",(pin.through_n,))
            prefix.db.execute("CREATE TABLE log(n INTEGER, id TEXT PRIMARY KEY,seen_at TEXT,kind TEXT,origin TEXT,title TEXT,body TEXT)")
            head=""; count=size=0
            for n, item, seen, kind, origin, title, body, rowhash in rows:
                count+=1
                if n!=count or item not in membership or not all(type(v) is str for v in (item,seen,kind,origin,title,body)):
                    raise Unsupported("PREFIX_OR_SCOPE_MISMATCH")
                size+=sum(len(v.encode("utf-8")) for v in (item,seen,kind,origin,title,body))
                if size>MAX_TEXT: raise Unsupported("PREFIX_TEXT_BOUND")
                head=Memory._hash(head,n,item,seen,kind,origin,title,body)
                if head!=rowhash: raise Unsupported("NATIVE_CHAIN_MISMATCH")
                row_scope=membership.pop(item)
                if row_scope!=scope: continue
                utc(seen)
                if seen<=as_of:
                    prefix.add(item,title,body)
                    prefix.db.execute("INSERT INTO log VALUES(?,?,?,?,?,?,?)",(n,item,seen,kind,origin,title,body))
            if count!=pin.through_n or membership or head!=pin.through_hash: raise Unsupported("ACKNOWLEDGED_PREFIX_MISMATCH")
            prefix.db.commit()
            prefix.db.execute("PRAGMA query_only=ON")
        except (sqlite3.Error, AttributeError) as e:
            raise Unsupported("UNSUPPORTED_NATIVE_IMAGE") from e
        yield LookView(prefix.db, as_of)

def load_closed_fixture(path: Path) -> bytes:
    # Quiescent exported fixture precondition. Never point this offline demo at a live DB.
    if any(Path(str(path)+ext).exists() for ext in ("-wal","-shm","-journal")):
        raise Unsupported("NOT_STANDALONE")
    with path.open("rb") as f: image=f.read(MAX_IMAGE+1)
    if len(image)>MAX_IMAGE: raise Unsupported("IMAGE_BOUND")
    return image
