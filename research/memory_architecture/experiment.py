"""Small, deterministic Memory architecture comparison; synthetic data only.

This is research code, not a production backend. The graph arm receives curated
synthetic edges so retrieval can be isolated from entity-extraction quality.
"""
from __future__ import annotations

import argparse
import hashlib
import json
import re
import sqlite3
import statistics
import time
from tempfile import TemporaryDirectory
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Iterable, Iterator

from orderguard_memory import Memory
from orderguard_memory.locator import SourceSpan


@dataclass(frozen=True)
class Record:
    id: str
    recorded_at: str
    kind: str
    origin: str
    title: str
    body: str
    account: str = "PAPER-ACCOUNT-01"
    effective_at: str | None = None
    effective_until: str | None = None
    entity: str | None = None
    fact: str | None = None
    value: str | float | None = None
    supersedes: str | None = None
    span: tuple[int, int] | None = None
    relations: tuple[tuple[str, str, str], ...] = field(default_factory=tuple)
    source_published_at: str | None = None


def _tokens(query: str) -> str:
    toks = list(dict.fromkeys(re.findall(r"\w{2,}", query.lower())))[:60]
    return " OR ".join(f'"{t}"' for t in toks)


class Baseline:
    """Adapter over the checked-in exact-source / FTS Memory implementation."""

    name = "baseline"

    def __init__(self, path: str | Path = ":memory:"):
        self.mem = Memory(path)

    def append(self, r: Record) -> None:
        self.mem.add(r.id, r.recorded_at, r.kind, r.origin, r.title, r.body)

    def search(self, query: str, k: int = 8, as_of: str = "9999") -> list[dict]:
        return self.mem.search(query, k, as_of)

    def records(self) -> list[Record]:
        return [Record(*row) for row in self.mem.db.execute(
            "SELECT id, seen_at, kind, origin, title, body FROM log ORDER BY n"
        )]

    def close(self) -> None:
        self.mem.db.close()


EVENT_DDL = """
CREATE TABLE IF NOT EXISTS events(
  seq INTEGER PRIMARY KEY AUTOINCREMENT, id TEXT UNIQUE NOT NULL,
  account TEXT NOT NULL, recorded_at TEXT NOT NULL, source_published_at TEXT,
  kind TEXT NOT NULL,
  origin TEXT NOT NULL, title TEXT NOT NULL, body TEXT NOT NULL,
  effective_at TEXT, effective_until TEXT, entity TEXT, fact TEXT, value TEXT,
  supersedes TEXT, relations_json TEXT NOT NULL, body_sha256 TEXT NOT NULL,
  previous_hash TEXT NOT NULL, hash TEXT NOT NULL
);
CREATE TRIGGER IF NOT EXISTS events_no_update BEFORE UPDATE ON events
  BEGIN SELECT RAISE(ABORT, 'events are append-only'); END;
CREATE TRIGGER IF NOT EXISTS events_no_delete BEFORE DELETE ON events
  BEGIN SELECT RAISE(ABORT, 'events are append-only'); END;
CREATE VIRTUAL TABLE IF NOT EXISTS event_fts USING fts5(id UNINDEXED, title, body);
CREATE TABLE IF NOT EXISTS fact_projection(
  event_id TEXT PRIMARY KEY, account TEXT NOT NULL, entity TEXT NOT NULL,
  fact TEXT NOT NULL, value TEXT NOT NULL, recorded_at TEXT NOT NULL,
  effective_at TEXT NOT NULL, effective_until TEXT, supersedes TEXT
);
CREATE TABLE IF NOT EXISTS relations(
  event_id TEXT NOT NULL, account TEXT NOT NULL, src TEXT NOT NULL,
  predicate TEXT NOT NULL, dst TEXT NOT NULL,
  PRIMARY KEY(event_id, src, predicate, dst)
);
CREATE INDEX IF NOT EXISTS relations_account_src ON relations(account,src);
CREATE INDEX IF NOT EXISTS relations_account_dst ON relations(account,dst);
CREATE TABLE IF NOT EXISTS source_spans(
  event_id TEXT PRIMARY KEY, field TEXT NOT NULL, revision_sha256 TEXT NOT NULL,
  start_byte INTEGER NOT NULL, end_byte INTEGER NOT NULL
);
"""


class TemporalStore:
    """Typed bitemporal append-only log with projections rebuilt only from events."""

    def __init__(self, path: str | Path = ":memory:", graph_enabled: bool = False,
                 initialize: bool = True):
        self.path = str(path)
        self.graph_enabled = graph_enabled
        self.db = sqlite3.connect(self.path, isolation_level=None, check_same_thread=False)
        if initialize:
            self.db.executescript(EVENT_DDL)
        self.previous_hash = self.db.execute(
            "SELECT hash FROM events ORDER BY seq DESC LIMIT 1"
        ).fetchone()
        self.previous_hash = self.previous_hash[0] if self.previous_hash else ""
        self.next_seq = self.db.execute("SELECT coalesce(max(seq),0)+1 FROM events").fetchone()[0]

    def append(self, r: Record) -> None:
        event_relations = r.relations if self.graph_enabled else ()
        relations_json = json.dumps(event_relations, ensure_ascii=False, separators=(",", ":"))
        body_hash = hashlib.sha256(r.body.encode("utf-8")).hexdigest()
        seq = self.next_seq
        value = None if r.value is None else str(r.value)
        parts = [self.previous_hash, seq, r.id, r.account, r.recorded_at,
                 r.source_published_at, r.kind,
                 r.origin, r.title, r.body, r.effective_at, r.effective_until,
                 r.entity, r.fact, value, r.supersedes, relations_json, body_hash]
        event_hash = hashlib.sha256(json.dumps(parts, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
        self.db.execute(
            "INSERT INTO events(id,account,recorded_at,source_published_at,kind,origin,title,body,effective_at,effective_until,"
            "entity,fact,value,supersedes,relations_json,body_sha256,previous_hash,hash) "
            "VALUES(?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?)",
            (r.id, r.account, r.recorded_at, r.source_published_at, r.kind, r.origin, r.title, r.body,
             r.effective_at, r.effective_until, r.entity, r.fact,
             value, r.supersedes, relations_json,
             body_hash, self.previous_hash, event_hash),
        )
        self.db.execute("INSERT INTO event_fts VALUES(?,?,?)", (r.id, r.title, r.body))
        if r.fact is not None and r.value is not None and r.effective_at is not None:
            self.db.execute(
                "INSERT INTO fact_projection VALUES(?,?,?,?,?,?,?,?,?)",
                (r.id, r.account, r.entity or "", r.fact, str(r.value), r.recorded_at,
                 r.effective_at, r.effective_until, r.supersedes),
            )
        if self.graph_enabled:
            self._insert_relations(r.id, r.account, event_relations)
        if r.span:
            span = SourceSpan.pin(r.id, "body", r.body, *r.span)
            self.db.execute(
                "INSERT INTO source_spans VALUES(?,?,?,?,?)",
                (r.id, "body", span.revision_sha256, span.start_byte, span.end_byte),
            )
        self.previous_hash = event_hash
        self.next_seq += 1

    def _insert_relations(self, event_id: str, account: str, relations: Iterable[tuple[str, str, str]]) -> None:
        self.db.executemany(
            "INSERT OR IGNORE INTO relations VALUES(?,?,?,?,?)",
            [(event_id, account, src.casefold(), pred, dst.casefold())
             for src, pred, dst in relations],
        )

    def verify(self) -> bool:
        previous = ""
        for (seq, event_id, account, recorded_at, source_published_at, kind, origin, title, body,
             effective_at, effective_until, entity, fact, value, supersedes,
             relations_json, body_hash, stored_previous, stored_hash) in self.db.execute(
                "SELECT seq,id,account,recorded_at,source_published_at,kind,origin,title,body,effective_at,effective_until,"
                "entity,fact,value,supersedes,relations_json,body_sha256,previous_hash,hash FROM events ORDER BY seq"
             ):
            parts = [previous, seq, event_id, account, recorded_at, source_published_at, kind, origin, title, body,
                     effective_at, effective_until, entity, fact, value, supersedes, relations_json, body_hash]
            got = hashlib.sha256(json.dumps(parts, ensure_ascii=False, separators=(",", ":")).encode()).hexdigest()
            if stored_previous != previous or body_hash != hashlib.sha256(body.encode("utf-8")).hexdigest() or got != stored_hash:
                return False
            previous = stored_hash
        return True

    def rebuild(self) -> None:
        """Recreate typed facts and graph edges from immutable event payloads."""
        self.db.execute("BEGIN IMMEDIATE")
        try:
            self.db.execute("DELETE FROM fact_projection")
            self.db.execute("DELETE FROM relations")
            cur = self.db.execute(
                "SELECT id,account,recorded_at,effective_at,effective_until,entity,fact,value,supersedes,relations_json "
                "FROM events ORDER BY seq"
            )
            while rows := cur.fetchmany(5000):
                facts, relations = [], []
                for event_id, account, recorded_at, effective_at, effective_until, entity, fact, value, supersedes, rel_json in rows:
                    if fact is not None and value is not None and effective_at is not None:
                        facts.append((event_id, account, entity or "", fact, value, recorded_at,
                                      effective_at, effective_until, supersedes))
                    relations.extend((event_id, account, rel[0].casefold(), rel[1], rel[2].casefold())
                                     for rel in json.loads(rel_json))
                self.db.executemany("INSERT INTO fact_projection VALUES(?,?,?,?,?,?,?,?,?)", facts)
                self.db.executemany("INSERT INTO relations VALUES(?,?,?,?,?)", relations)
            self.db.execute("COMMIT")
        except Exception:
            self.db.execute("ROLLBACK")
            raise

    def fact_as_known(self, account: str, entity: str, fact: str, known_at: str, effective_at: str) -> tuple[str | None, str]:
        rows = self.db.execute(
            "SELECT event_id,value,effective_at,effective_until,supersedes FROM fact_projection "
            "WHERE account=? AND entity=? AND fact=? AND recorded_at<=? AND effective_at<=? "
            "AND (effective_until IS NULL OR effective_until>?) ORDER BY effective_at DESC,recorded_at DESC,event_id",
            (account, entity, fact, known_at, effective_at, effective_at),
        ).fetchall()
        if not rows:
            return None, "unknown"
        visible_ids = {r[0] for r in rows}
        superseded = {r[4] for r in rows if r[4] in visible_ids}
        rows = [r for r in rows if r[0] not in superseded]
        if not rows:
            return None, "unknown"
        latest_valid = rows[0][2]
        peers = [r for r in rows if r[2] == latest_valid]
        values = {r[1] for r in peers}
        if len(values) != 1:
            return None, "conflict"
        return peers[0][1], "supported"

    def search_full(self, query: str, k: int = 8, as_of: str = "9999") -> list[dict]:
        match = _tokens(query)
        if not match:
            return []
        rows = self.db.execute(
            "SELECT e.id,e.recorded_at,e.kind,e.origin,e.title,e.body FROM event_fts f "
            "JOIN events e ON e.id=f.id WHERE event_fts MATCH ? AND e.recorded_at<=? "
            "ORDER BY bm25(event_fts,0,2.0,1.0) LIMIT ?", (match, as_of, k),
        ).fetchall()
        return [dict(zip(("id", "seen_at", "kind", "origin", "title", "body"), row)) for row in rows]

    def records(self) -> list[Record]:
        return [Record(event_id, recorded_at, kind, origin, title, body, account,
                       effective_at, effective_until, entity, fact, value, supersedes,
                       None, tuple(tuple(x) for x in json.loads(relations_json)), source_published_at)
                for (event_id, account, recorded_at, source_published_at, kind, origin, title, body, effective_at,
                     effective_until, entity, fact, value, supersedes, relations_json)
                in self.db.execute(
                    "SELECT id,account,recorded_at,source_published_at,kind,origin,title,body,effective_at,effective_until,"
                    "entity,fact,value,supersedes,relations_json FROM events ORDER BY seq"
                )]

    def close(self) -> None:
        self.db.close()


class PrefixIndex:
    """Physical FTS snapshot containing only records visible at one cutoff."""

    def __init__(self, path: str | Path = ":memory:", create: bool = True):
        self.db = sqlite3.connect(str(path))
        if create:
            self.db.execute("CREATE VIRTUAL TABLE docs USING fts5(id UNINDEXED,title,body)")

    def add(self, event_id: str, title: str, body: str) -> None:
        self.db.execute("INSERT INTO docs VALUES(?,?,?)", (event_id, title, body))

    def search(self, query: str, k: int = 8) -> list[dict]:
        match = _tokens(query)
        if not match:
            return []
        return [dict(zip(("id",), row)) for row in self.db.execute(
            "SELECT id FROM docs WHERE docs MATCH ? ORDER BY bm25(docs,0,2.0,1.0) LIMIT ?", (match, k)
        )]

    @classmethod
    def from_baseline(cls, adapter: Baseline, cutoff: str) -> "PrefixIndex":
        idx = cls()
        cur = adapter.mem.db.execute(
            "SELECT id,title,body FROM log WHERE seen_at<=? ORDER BY n", (cutoff,)
        )
        while rows := cur.fetchmany(5000):
            idx.db.executemany("INSERT INTO docs VALUES(?,?,?)", rows)
        return idx

    @classmethod
    def from_events(cls, adapter: TemporalStore, cutoff: str, path: str | Path = ":memory:") -> "PrefixIndex":
        idx = cls(path)
        cur = adapter.db.execute(
            "SELECT id,title,body FROM events WHERE recorded_at<=? ORDER BY seq", (cutoff,)
        )
        while rows := cur.fetchmany(5000):
            idx.db.executemany("INSERT INTO docs VALUES(?,?,?)", rows)
        idx.db.commit()
        return idx

    def close(self) -> None:
        self.db.close()


def hybrid_search(adapter: TemporalStore, prefix: PrefixIndex, query: str, k: int = 8,
                  as_of: str = "9999") -> list[dict]:
    """Lexical hits plus a bounded, account/time-filtered traversal of curated edges."""
    lexical = prefix.search(query, k)
    query_nodes = list(dict.fromkeys(re.findall(r"[\w]+(?:[-_][\w]+)*", query.casefold())))
    nodes = [node for node in query_nodes if adapter.db.execute(
        "SELECT 1 FROM relations WHERE account=? AND (src=? OR dst=?) LIMIT 1",
        ("PAPER-ACCOUNT-01", node, node),
    ).fetchone()]
    frontier = set(nodes)
    seen_nodes = set(nodes)
    graph_hits: list[str] = []
    for _ in range(3):
        if not frontier:
            break
        marks = ",".join("?" for _ in frontier)
        edges = adapter.db.execute(
            "SELECT r.event_id,r.dst FROM relations r JOIN events e ON e.id=r.event_id "
            f"WHERE r.account=? AND r.src IN ({marks}) AND e.recorded_at<=? ORDER BY e.seq LIMIT 256",
            ("PAPER-ACCOUNT-01", *sorted(frontier), as_of),
        ).fetchall()
        next_frontier = set()
        for event_id, dst in edges:
            graph_hits.append(event_id)
            if dst not in seen_nodes:
                seen_nodes.add(dst)
                next_frontier.add(dst)
        frontier = next_frontier
    ids = list(dict.fromkeys([x["id"] for x in lexical] + graph_hits))[:k]
    docs = {}
    for event_id in ids:
        row = adapter.db.execute(
            "SELECT id,recorded_at,kind,origin,title,body FROM events WHERE id=? AND recorded_at<=?",
            (event_id, as_of),
        ).fetchone()
        if row:
            docs[event_id] = dict(zip(("id", "seen_at", "kind", "origin", "title", "body"), row))
    return [docs[event_id] for event_id in ids if event_id in docs]


def latency_ms(fn, repeats: int = 30) -> dict[str, float]:
    samples = []
    for _ in range(repeats):
        start = time.perf_counter()
        fn()
        samples.append((time.perf_counter() - start) * 1000)
    return {"p50_ms": round(statistics.median(samples), 3),
            "p95_ms": round(sorted(samples)[max(0, int(0.95 * len(samples)) - 1)], 3)}


def reopened_latency_ms(fn, repeats: int = 30) -> dict[str, float]:
    """Measure a query after opening a new SQLite connection for every sample."""
    return latency_ms(fn, repeats)


def baseline_reopened_search(path: Path, query: str, k: int, cutoff: str) -> list[dict]:
    store = Baseline(path)
    try:
        return store.search(query, k, cutoff)
    finally:
        store.close()


def typed_reopened_search(path: Path, query: str, k: int, cutoff: str) -> list[dict]:
    store = TemporalStore(path, initialize=False)
    try:
        return store.search_full(query, k, cutoff)
    finally:
        store.close()


def hybrid_reopened_search(path: Path, prefix_path: Path, query: str, k: int,
                           cutoff: str) -> list[dict]:
    graph = TemporalStore(path, graph_enabled=True, initialize=False)
    prefix = PrefixIndex(prefix_path, create=False)
    try:
        return hybrid_search(graph, prefix, query, k, cutoff)
    finally:
        graph.close()
        prefix.close()


def synthetic_scale_record(i: int) -> Record:
    when = (datetime(2026, 1, 1, tzinfo=timezone.utc) + timedelta(seconds=i)).strftime("%Y-%m-%dT%H:%M:%SZ")
    entity = f"entity_{i % 997:04d}"
    group = f"group_{i % 31:02d}"
    body = f"Synthetic paper record {entity} checksum_{i:07d} cohort {group} state pending sample text."
    return Record(f"scale-{i:07d}", when, "paper_event", "synthetic", "Synthetic ledger row", body,
                  effective_at=when, entity=entity, fact="status", value="pending",
                  relations=((entity, "has_group", group),), source_published_at=when)


def run_scale(size: int, root: Path) -> dict:
    """Measure real SQLite stores. All records are generated, synthetic paper events."""
    root.mkdir(parents=True, exist_ok=True)
    cutoff_i = size * 3 // 4
    cutoff = synthetic_scale_record(cutoff_i - 1).recorded_at
    query = "entity_0017 group_03"
    result: dict = {"events": size, "sqlite_version": sqlite3.sqlite_version, "query": query, "cutoff": cutoff}

    base_path = root / f"baseline-{size}.db"
    base = Baseline(base_path)
    start = time.perf_counter()
    with base.mem._tx():
        for i in range(size):
            base.append(synthetic_scale_record(i))
    result["baseline"] = {"ingest_s": round(time.perf_counter() - start, 3),
                          "db_bytes": base_path.stat().st_size,
                          "warm_filtered_full_index_search": latency_ms(lambda: base.search(query, 10, cutoff)),
                          "reopened_connection_search": reopened_latency_ms(
                              lambda: baseline_reopened_search(base_path, query, 10, cutoff)),
                          "hash_verify_s": None, "projection_replay_s": None}
    start = time.perf_counter()
    baseline_ok = base.mem.verify()
    result["baseline"]["hash_verify_s"] = round(time.perf_counter() - start, 3)
    result["baseline"]["hash_chain_ok"] = baseline_ok
    result["baseline"]["db_bytes"] = base_path.stat().st_size

    typed_path = root / f"typed-{size}.db"
    typed = TemporalStore(typed_path)
    start = time.perf_counter()
    typed.db.execute("BEGIN IMMEDIATE")
    try:
        for i in range(size):
            typed.append(synthetic_scale_record(i))
        typed.db.execute("COMMIT")
    except Exception:
        typed.db.execute("ROLLBACK")
        raise
    result["typed"] = {"ingest_s": round(time.perf_counter() - start, 3),
                       "db_bytes": typed_path.stat().st_size,
                       "warm_filtered_full_index_search": latency_ms(lambda: typed.search_full(query, 10, cutoff)),
                       "reopened_connection_search": reopened_latency_ms(
                           lambda: typed_reopened_search(typed_path, query, 10, cutoff))}
    start = time.perf_counter()
    typed.rebuild()
    result["typed"]["projection_replay_s"] = round(time.perf_counter() - start, 3)
    result["typed"]["db_bytes"] = typed_path.stat().st_size
    start = time.perf_counter()
    result["typed"]["hash_chain_ok"] = typed.verify()
    result["typed"]["hash_verify_s"] = round(time.perf_counter() - start, 3)
    prefix_path = root / f"prefix-{size}.db"
    start = time.perf_counter()
    prefix = PrefixIndex.from_events(typed, cutoff, prefix_path)
    result["typed"]["prefix_index_build_s"] = round(time.perf_counter() - start, 3)
    result["typed"]["prefix_index_bytes"] = prefix_path.stat().st_size
    result["typed"]["prefix_search"] = latency_ms(lambda: prefix.search(query, 10))

    graph_path = root / f"hybrid-{size}.db"
    graph = TemporalStore(graph_path, graph_enabled=True)
    start = time.perf_counter()
    graph.db.execute("BEGIN IMMEDIATE")
    try:
        for i in range(size):
            graph.append(synthetic_scale_record(i))
        graph.db.execute("COMMIT")
    except Exception:
        graph.db.execute("ROLLBACK")
        raise
    result["hybrid"] = {"ingest_s": round(time.perf_counter() - start, 3),
                        "db_bytes": graph_path.stat().st_size,
                        "warm_filtered_full_index_search": latency_ms(lambda: graph.search_full(query, 10, cutoff)),
                        "reopened_connection_full_search": reopened_latency_ms(
                            lambda: typed_reopened_search(graph_path, query, 10, cutoff))}
    start = time.perf_counter()
    graph.rebuild()
    result["hybrid"]["projection_and_graph_replay_s"] = round(time.perf_counter() - start, 3)
    result["hybrid"]["db_bytes"] = graph_path.stat().st_size
    graph_prefix_path = root / f"hybrid-prefix-{size}.db"
    start = time.perf_counter()
    graph_prefix = PrefixIndex.from_events(graph, cutoff, graph_prefix_path)
    result["hybrid"]["prefix_index_build_s"] = round(time.perf_counter() - start, 3)
    result["hybrid"]["prefix_index_bytes"] = graph_prefix_path.stat().st_size
    result["hybrid"]["prefix_plus_graph_search"] = latency_ms(
        lambda: hybrid_search(graph, graph_prefix, query, 10, cutoff)
    )
    result["hybrid"]["reopened_connection_prefix_plus_graph_search"] = reopened_latency_ms(
        lambda: hybrid_reopened_search(graph_path, graph_prefix_path, query, 10, cutoff)
    )
    result["correctness"] = {
        "baseline_hash_chain": baseline_ok,
        "typed_hash_chain": result["typed"]["hash_chain_ok"],
        "hybrid_hash_chain": graph.verify(),
        "baseline_filtered_ids": [d["id"] for d in base.search(query, 10, cutoff)],
        "typed_filtered_ids": [d["id"] for d in typed.search_full(query, 10, cutoff)],
        "typed_prefix_ids": [d["id"] for d in prefix.search(query, 10)],
    }
    base.close()
    typed.close()
    graph.close()
    prefix.close()
    graph_prefix.close()
    return result


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--sizes", type=int, nargs="+", default=[])
    parser.add_argument("--scratch-parent", type=Path, default=Path("work"))
    parser.add_argument("--output", type=Path)
    args = parser.parse_args()
    args.scratch_parent.mkdir(parents=True, exist_ok=True)
    with TemporaryDirectory(prefix="memory-architecture-scale-", dir=args.scratch_parent) as scratch:
        rows = [run_scale(size, Path(scratch) / str(size)) for size in args.sizes]
    rendered = json.dumps(rows, indent=2, ensure_ascii=False)
    if args.output:
        args.output.parent.mkdir(parents=True, exist_ok=True)
        args.output.write_text(rendered + "\n")
    print(rendered)


if __name__ == "__main__":
    main()
