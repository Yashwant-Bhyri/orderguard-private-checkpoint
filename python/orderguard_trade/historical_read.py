"""Offline, opt-in Look/librarian read against an independently enrolled closed Memory export.

No default trust, live database, network, model, or order operation. CLI trust inputs are
local operator configuration, never fields in a model/tool request. See HISTORICAL_READ.md.
"""
from __future__ import annotations

import argparse
from contextlib import closing, contextmanager
from dataclasses import dataclass
from datetime import datetime, timezone
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import stat
import sys
from types import MappingProxyType
from typing import Mapping

from orderguard_memory import librarian
from orderguard_memory.store import Memory
from .look import Look

MAX_IMAGE, MAX_POLICY, MAX_ROWS, MAX_TEXT, MAX_PROMPT = 12 << 20, 1 << 20, 4096, 6 << 20, 128 << 10
COLS = ("id", "seen_at", "kind", "origin", "title", "body")


class Unavailable(ValueError):
    """A safe historic reconstruction is unavailable; do not fall back to live Look."""


def require(check, code):
    if not check:
        raise Unavailable(code)


def sha(b):
    return hashlib.sha256(b).hexdigest()


def utc(s):
    require(isinstance(s, str) and re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", s),
            "canonical_utc_seconds_required")
    try:
        return datetime.strptime(s, "%Y-%m-%dT%H:%M:%SZ").replace(tzinfo=timezone.utc)
    except ValueError:
        raise Unavailable("invalid_utc_cut") from None


def unique(pairs):
    out = {}
    for k, v in pairs:
        require(k not in out, "duplicate_operator_policy_field")
        out[k] = v
    return out


@dataclass(frozen=True)
class ScopeAuthorization:
    # Existing Memory rows have NO tenant/book column. Their membership comes only from this issuer.
    scope: str
    membership: Mapping[str, str]


@dataclass(frozen=True)
class AcknowledgedPrefix:
    native_seq: int
    native_hash: str
    seen_through: str


def read_pinned_file(path, digest, limit, closed=False):
    require(isinstance(path, str) and path and isinstance(digest, str) and re.fullmatch("[a-f0-9]{64}", digest),
            "independent_operator_enrollment_required")
    p = Path(path)
    if closed:
        require(not any(os.path.lexists(str(p) + x) for x in ("-wal", "-shm", "-journal")), "standalone_export_required")
    with os.fdopen(os.open(p, os.O_RDONLY | os.O_NOFOLLOW | os.O_NONBLOCK), "rb") as f:
        st = os.fstat(f.fileno())
        require(stat.S_ISREG(st.st_mode) and 0 < st.st_size <= limit, "operator_input_bounds")
        data = f.read(limit + 1)
    require(len(data) == st.st_size and sha(data) == digest, "operator_digest_mismatch")
    if closed:
        require(data.startswith(b"SQLite format 3\x00") and data[18:20] == b"\x01\x01", "standalone_export_required")
    return data


def operator_inputs():
    # HOST configuration: no CLI arguments allow the requester to select a file, redefine
    # membership, supply an expected hash, or bless whatever happens to be on disk.
    pin = read_pinned_file(os.getenv("OG_HISTORY_POLICY_FILE"), os.getenv("OG_HISTORY_POLICY_SHA256"), MAX_POLICY)
    d = json.loads(pin, object_pairs_hook=unique)
    require(isinstance(d, dict) and set(d) == {"scope", "through_n", "through_hash", "as_of", "membership"},
            "invalid_operator_policy")
    membership = d["membership"]
    require(type(d["scope"]) is str and 0 < len(d["scope"]) <= 256 and
            type(d["through_n"]) is int and 0 < d["through_n"] <= MAX_ROWS and
            type(d["through_hash"]) is str and re.fullmatch("[a-f0-9]{64}", d["through_hash"]), "invalid_acknowledged_prefix")
    require(isinstance(membership, dict) and len(membership) == d["through_n"] and
            all(isinstance(k, str) and k and isinstance(v, str) and v for k, v in membership.items()), "incomplete_membership")
    utc(d["as_of"])
    a = ScopeAuthorization(d["scope"], MappingProxyType(membership))
    p = AcknowledgedPrefix(d["through_n"], d["through_hash"], d["as_of"])
    return a, p, sha(pin)


class _ReadView:
    def __init__(self, db, cut):
        self.db, self.cut, self.shown = db, cut, []

    def get(self, id):
        r = self.db.execute("SELECT id,seen_at,kind,origin,title,body FROM log WHERE id=?", (id,)).fetchone()
        return dict(zip(COLS, r)) if r else None

    def search(self, terms, k=8, as_of=None):
        require(k == 8 and as_of == self.cut, "unexpected_librarian_request")
        tokens = list(dict.fromkeys(re.findall(r"\w{2,}", terms.lower())))[:60]
        query = " OR ".join(f'"{t}"' for t in tokens)
        rows = self.db.execute("SELECT id FROM docs WHERE docs MATCH ? ORDER BY bm25(docs,0,2.0,1.0),id COLLATE BINARY LIMIT 8",
                               (query,)) if query else []
        self.shown = [self.get(id) for (id,) in rows]
        return self.shown


@contextmanager
def _view(image, auth, ack, *, scope, seen, known):
    # Rebuild scoped term statistics BEFORE ranking. No query, preamble or direct open
    # gets access to the all-dates FTS table. Derived tables are deliberately unsupported.
    require(scope == auth.scope, "scope_not_authorized")
    require(type(known) is int and known == ack.native_seq and seen == ack.seen_through, "cut_not_acknowledged")
    with closing(sqlite3.connect(":memory:")) as source, closing(sqlite3.connect(":memory:")) as view:
        source.deserialize(image)
        source.execute("PRAGMA trusted_schema=OFF")
        source.execute("PRAGMA query_only=ON")
        view.execute("PRAGMA temp_store=MEMORY")
        view.execute("CREATE VIRTUAL TABLE docs USING fts5(id UNINDEXED,title,body)")
        view.execute("CREATE TABLE log(n INTEGER,id TEXT PRIMARY KEY,seen_at TEXT,kind TEXT,origin TEXT,title TEXT,body TEXT)")
        head, count, size = "", 0, 0
        membership = dict(auth.membership)
        rows = source.execute("SELECT n,id,seen_at,kind,origin,title,body,hash FROM log WHERE n BETWEEN 1 AND ? ORDER BY n", (known,))
        for n, id, time, kind, origin, title, body, digest in rows:
            count += 1
            require(n == count and all(type(v) is str for v in (id,time,kind,origin,title,body)) and id in membership,
                    "prefix_or_membership_mismatch")
            size += sum(len(v.encode()) for v in (id,time,kind,origin,title,body))
            require(size <= MAX_TEXT, "prefix_text_bound")
            head = Memory._hash(head, n, id, time, kind, origin, title, body)
            require(head == digest, "native_chain_mismatch")
            if membership.pop(id) != scope:
                continue
            utc(time)
            if time <= seen:
                view.execute("INSERT INTO docs VALUES(?,?,?)", (id,title,body))
                view.execute("INSERT INTO log VALUES(?,?,?,?,?,?,?)", (n,id,time,kind,origin,title,body))
        require(count == known and not membership and head == ack.native_hash, "acknowledged_prefix_mismatch")
        view.commit()
        view.execute("PRAGMA query_only=ON")
        yield _ReadView(view, seen)


def historical_read(*, scope, known_through, seen_through, query=None, open_id=None):
    """Return scoped reconstructed evidence only. Request fields cannot grant access or alter the trust roots."""
    require((query is None) != (open_id is None), "provide_one_search_or_open")
    text = query if query is not None else open_id
    require(type(text) is str and 0 < len(text.strip()) and len(text.encode()) <= 4096, "request_bound")
    when = utc(seen_through)
    auth, ack, policy_sha = operator_inputs()
    require(scope == auth.scope and type(known_through) is int and known_through == ack.native_seq
            and seen_through == ack.seen_through, "scope_or_cut_not_enrolled")
    image = read_pinned_file(os.getenv("OG_HISTORY_CLOSED_EXPORT"), os.getenv("OG_HISTORY_EXPORT_SHA256"), MAX_IMAGE, closed=True)
    with _view(image, auth, ack, scope=scope, seen=seen_through, known=known_through) as view:
        # Script requests ONE normal librarian operation. The second callback captures the
        # final real rendered prompt and stops; no model, gateway, news source or order.
        prompts = []
        operation = {"search": query} if query is not None else {"open": open_id}
        def offline(prompt):
            require(len(prompt.encode()) <= MAX_PROMPT and len(prompts) < 2, "render_bound_exceeded")
            prompts.append(prompt)
            return json.dumps(operation if len(prompts) == 1 else {"answer":"stop: transcript capture only","sources":[]})
        look = Look(view, offline, news=None)
        look.check("Inspect archive only", when.timestamp())
        require(len(prompts) in (0, 2), "render_incomplete")
        if open_id is not None:
            doc = view.get(open_id)
            shown = [doc] if doc else []
        else:
            shown = view.shown
        return {"schema":"og.offline-look-history/1", "status": "reported_evidence" if shown else "no_matching_visible_evidence",
                "scope":scope, "known_prefix":{"seq":known_through, "hash":ack.native_hash}, "seen_through":seen_through,
                "scope_policy_sha256":policy_sha, "closed_export_sha256":sha(image), "operation":operation,
                "owner_context":look.owner_said(), "items":[{"id": d["id"], "shown": librarian.show(d, 900) if query is not None else librarian.show(d)} for d in shown],
                "rendered_prompt_sha256":sha(prompts[-1].encode()) if prompts else None,
                "model_ran":False, "establishes_original_decision":False, "may_act":False}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--scope", required=True)
    p.add_argument("--known-through", type=int, required=True, help="acknowledged native commit number")
    p.add_argument("--seen-through", required=True, help="native seen_at upper bound in UTC seconds")
    op=p.add_mutually_exclusive_group(required=True)
    op.add_argument("--query"); op.add_argument("--open-id")
    try:
        result = historical_read(**vars(p.parse_args()))
    except (Unavailable, ValueError, OSError, sqlite3.Error, AttributeError, RecursionError) as e:
        code = str(e) if isinstance(e, Unavailable) else "closed_evidence_unavailable"
        print(json.dumps({"status":"unavailable","reason":code,"items":[],"owner_context":[],"may_act":False}))
        return 2
    print(json.dumps(result, ensure_ascii=False, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
