"""Fictional scoped evidence selection A/B, verified writer and actual MCP for both arms."""

import argparse
import asyncio
from collections import defaultdict, Counter
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import platform
import sqlite3
import statistics
import subprocess
import sys
import tempfile
import time

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from orderguard_memory import current_evidence as contract
from orderguard_memory.evidence_bundle import CATALOG, MAX_DOCUMENT, MAX_SNAPSHOT, MAX_VERSIONS
from orderguard_memory.store import Memory

ENV = "ORDERGUARD_MEMORY_EVIDENCE_"
CAT = "selection-catalog-v1"
META = "fixture-revision-declaration-v1"
SOURCE = "memory-evidence-source-v1"
DAY = "fixture-day-seal-v1"
STAMP = "2042-01-01T00:00:00Z"
ARMS = ("scan", "indexed")
TIERS = (1, 4, 12)
BOOKS = ("north", "south")
STREAM = "fixture/warehouse-selection/v1"
RUNTIME = "synthetic_local_committed_writer_actual_python_mcp_stdio"


def require(ok, msg):
    if not ok:
        raise ValueError(msg)


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha(data):
    return hashlib.sha256(data).hexdigest()


def clock():
    return time.perf_counter_ns()


def elapsed(start):
    return (clock() - start) / 1e6


def seed_writer(path, scope, raw_events, catalog, days):
    mem = Memory(path)
    by_day, declared = defaultdict(list), defaultdict(list)
    for row in raw_events:
        if row["scope"] == scope:
            by_day[row["day"]].append(row)
    for revision in catalog["revisions"]:
        declared[revision["known_from"]].append(revision)
    book = scope.rsplit("/", 1)[-1]
    with closing(mem.db):
        mem.add(contract.HEADER_ID, STAMP, contract.HEADER_KIND, scope, "enrollment",
                wire({"scope": scope, "stream": STREAM + "/" + book}).decode("utf-8"))
        for day in range(1, days + 1):
            for event in by_day[day]:
                mem.add(event["id"], event["seen_at"], event["kind"], scope, event["title"], event["body"])
            for declaration in declared[day]:
                sid = "declaration/" + declaration["pointer"]["source_id"]
                mem.add(sid, STAMP, META, scope, declaration["key"], wire(declaration).decode("utf-8"))
            mem.add(f"day/{day}", STAMP, DAY, scope, str(day), "")
        counts = dict(mem.db.execute("SELECT kind,count(*) FROM log GROUP BY kind").fetchall())
        require(sum(counts.values()) == 1 + days + len(catalog["revisions"]) + sum(map(len, by_day.values())),
                "unexpected number of committed writer rows")
    return counts


def verified(mem, scope, days):
    start = clock()
    require(mem.verify(), "writer chain mismatch")
    conn = mem.db
    require(conn.execute("SELECT n,kind,origin,body FROM log WHERE id=?", (contract.HEADER_ID,)).fetchone()
            == (1, contract.HEADER_KIND, scope, wire({"scope": scope, "stream": STREAM + "/" + scope.rsplit("/",1)[-1]}).decode("utf-8")),
            "wrong writer scope marker")
    require(not conn.execute("SELECT 1 FROM log WHERE origin<>? LIMIT 1", (scope,)).fetchone(), "mixed scope")
    mapping = {int(title): n for title, n in conn.execute("SELECT title,n FROM log WHERE kind=? ORDER BY n", (DAY,))}
    seq, digest = conn.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()
    require(list(mapping) == list(range(1, days + 1)) and seq == mapping[days], "unexpected committed day-seal map")
    return mapping, (seq, digest), elapsed(start)


def make_index(mem, head):
    start = clock()
    side = sqlite3.connect(":memory:")
    side.execute("CREATE TABLE keyed(key TEXT NOT NULL, seq INTEGER NOT NULL PRIMARY KEY)")
    side.execute("CREATE INDEX key_seq ON keyed(key,seq)")
    side.executemany("INSERT INTO keyed VALUES(?,?)", mem.db.execute(
        "SELECT title,n FROM log WHERE kind=? AND n<=? ORDER BY n", (META, head[0])))
    side.commit()
    return side, elapsed(start), side.execute("PRAGMA page_count").fetchone()[0] * side.execute("PRAGMA page_size").fetchone()[0]


def closure(roots, get):
    # Include all revisions for every reached key, not just the current winner. Otherwise
    # conflict, older knowledge cuts and explicitly pinned supersession checks can silently change.
    todo = sorted(set(roots))
    seen, out = set(), []
    while todo:
        key = todo.pop()
        if key in seen:
            continue
        seen.add(key)
        found = get(key)
        out.extend(found)
        todo.extend(dep["key"] for _, rev in found for dep in rev["deps"])
    require(len(out) <= MAX_VERSIONS, "selection exceeds pinned revision cap; do not publish partial closure")
    return sorted(out, key=lambda row: row[0])


def scan_selector(mem, roots, head):
    by_key, source = defaultdict(list), {}
    inspected = 0
    for seq, sid, kind, title, body in mem.db.execute(
            "SELECT n,id,kind,title,body FROM log WHERE n<=? ORDER BY n", (head[0],)):
        inspected += 1
        if kind == META:
            by_key[title].append((seq, json.loads(body)))
        elif kind == SOURCE:
            source[sid] = (title, body)
    chosen = closure(roots, by_key.__getitem__)
    sources = {sid: source[sid] for _, rev in chosen if (sid := rev["pointer"]["source_id"]) in source}
    return chosen, sources, inspected


def indexed_selector(mem, side, roots, head):
    inspected = 0
    def seek(key):
        nonlocal inspected
        rows = []
        for (seq,) in side.execute("SELECT seq FROM keyed WHERE key=? AND seq<=? ORDER BY seq", (key, head[0])):
            row = mem.db.execute("SELECT title,kind,body FROM log WHERE n=?", (seq,)).fetchone()
            inspected += 1
            require(row[:2] == (key, META), "index membership mismatch")
            rows.append((seq, json.loads(row[2])))
        return rows
    chosen = closure(roots, seek)
    sources = {}
    for sid in sorted({rev["pointer"]["source_id"] for _, rev in chosen}):
        row = mem.db.execute("SELECT kind,title,body FROM log WHERE id=? AND n<=?", (sid, head[0])).fetchone()
        inspected += 1
        if row is not None:
            require(row[0] == SOURCE, "index selected a non-source occurrence")
            sources[sid] = row[1:]
    return chosen, sources, inspected


def publish(root, scope, day_cuts, head, chosen, sources):
    start = clock()
    revs = [{**r, "known_from": day_cuts[r["known_from"]]} for _, r in chosen]
    data = wire({"schema": CATALOG, "scope": scope, "through_cut": head[0], "revisions": revs})
    require(len(data) <= MAX_DOCUMENT, "catalog exceeds pinned document cap")
    export = root / "selected.sqlite"
    mem = Memory(export)
    with closing(mem.db):
        for sid, (title, body) in sorted(sources.items()):
            require(len(body.encode("utf-8")) <= MAX_DOCUMENT, "body exceeds pinned document cap")
            mem.add(sid, STAMP, SOURCE, scope, title, body)
        mem.add(CAT, STAMP, "memory-evidence-catalog-v1", scope, "selected evidence", data.decode("utf-8"))
        require(mem.verify(), "detached selected export must verify")
    with export.open("rb") as file:
        os.fsync(file.fileno())
        raw = file.read(MAX_SNAPSHOT + 1)
    require(len(raw) <= MAX_SNAPSHOT and raw[18:20] == b"\x01\x01", "snapshot exceeds cap or is not closed")
    export_sha, cat_sha = sha(raw), sha(data)
    manifest = {
        "schema": contract.PUBLICATION_SCHEMA, "scope": scope, "stream": STREAM + "/" + scope.rsplit("/", 1)[-1],
        "through": head[0], "source_head": head[1], "export": export.name,
        "export_sha256": export_sha, "catalog_id": CAT, "catalog_sha256": cat_sha,
    }
    next_pointer = root / ".active.next"
    pointer = root / "active.json"
    with next_pointer.open("wb") as f:
        f.write(wire(manifest))
        f.flush()
        os.fsync(f.fileno())
    next_pointer.replace(pointer)
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    return manifest, elapsed(start), len(raw)


async def mcp(repo, writer, root, manifest, queries, days, day_cuts):
    spawned = clock()
    selected = str(root / manifest["export"])
    params = StdioServerParameters(command=sys.executable, args=["-B","-m","orderguard_mcp"], cwd=str(root),
                                  env={"PYTHONPATH":str(repo / "python"), "ORDERGUARD_HOME":str(root),
                                       "OG_LLM":"replay", "ORDERGUARD_RECEIVER_URL":"",
                                       ENV+"SCOPE":manifest["scope"], ENV+"WRITER_STREAM":manifest["stream"],
                                       ENV+"WRITER_DB":str(writer), ENV+"PUBLICATION":str(root/"active.json"),
                                       ENV+"EXPORT":selected, ENV+"EXPORT_SHA256":manifest["export_sha256"],
                                       ENV+"CATALOG_ID":CAT, ENV+"CATALOG_SHA256":manifest["catalog_sha256"]})
    replies, durations = {}, defaultdict(list)
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            startup = elapsed(spawned)
            for q in queries:
                known = day_cuts.get(q["known_cut"], manifest["through"] + 1)
                require(q["known_cut"] in day_cuts or q["known_cut"] == days + 1,
                        "oracle requests unmapped knowledge day")
                args = {"claim_key":q["claim_key"], "valid_at":q["valid_at"]}
                tool = "read_current_memory_evidence" if q["known_cut"] == days else "compare_memory_evidence"
                if tool == "compare_memory_evidence":
                    args.update(earlier_known_cut=known-1, later_known_cut=known)
                start = clock()
                reply = await client.call_tool(tool, args)
                durations[tool].append(elapsed(start))
                require(not reply.isError and reply.structuredContent == json.loads(reply.content[0].text),
                        "actual MCP result invalid")
                payload = reply.structuredContent
                require(payload["authorizes_action"] is False, "evidence cannot authorize action")
                if tool == "read_current_memory_evidence":
                    require(payload["sampled_writer_frontier"]["sequence"] == known, "tool changed current writer cut")
                    shaped = payload["evidence"]
                    if shaped is None:
                        # The current API redacts all proof/error context for gaps; attach only
                        # the status. Check that status, and check key attribution separately via historical route.
                        shaped = {"status":payload["status"], "proofs":[], "scope":payload["scope"],
                                  "known_cut":known, "valid_at":q["valid_at"], "authorizes_action":False}
                    elif shaped["status"] != payload["status"]:
                        raise ValueError("unexpected result wrapper status")
                else:
                    shaped = payload["later"]
                require(shaped["authorizes_action"] is False and
                        (shaped["known_cut"], shaped["valid_at"], shaped["scope"]) == (known, q["valid_at"], q["scope"]),
                        "MCP returned wrong cut or scope")
                wanted = [{**p, "known_from":day_cuts[p["known_from"]]} for p in q["expected_proofs"]]
                require(shaped["status"] == q["expected_status"] and shaped["proofs"] == wanted,
                        f"frozen oracle mismatch: {q['case']}")
                if tool == "compare_memory_evidence":
                    require(shaped.get("unresolved_key") == q["unresolved_key"],
                            f"abstention reason key mismatch: {q['case']}")
                elif shaped["status"] != "EVIDENCE_RESOLVED":
                    audit = await client.call_tool("compare_memory_evidence",
                                                   {**args,"earlier_known_cut":known-1,"later_known_cut":known})
                    require(not audit.isError and audit.structuredContent["authorizes_action"] is False,
                            "historical audit of current abstention unavailable")
                    reason = audit.structuredContent["later"]
                    require(reason["status"] == shaped["status"] and reason["proofs"] == [] and
                            reason.get("unresolved_key") == q["unresolved_key"],
                            f"archive reason audit mismatch: {q['case']}")
                replies[q["case"]] = payload
    return replies, startup, dict(durations)


async def trial(repo, root, writer, scope, queries, days, arm, side=None):
    total = clock()
    root.mkdir()
    roots = {q["claim_key"] for q in queries}
    with closing(Memory(writer).db) as conn:
        conn.execute("PRAGMA query_only=ON")
        conn.execute("BEGIN")
        mem = Memory(db=conn)
        day_cuts, head, verify_ms = verified(mem, scope, days)
        selection = clock()
        if arm == "scan":
            chosen, sources, work = scan_selector(mem, roots, head)
        else:
            require(side[1] == head, "derived index frontier differs from verified source")
            chosen, sources, work = indexed_selector(mem, side[0], roots, head)
    selection_ms = elapsed(selection)
    manifest, export_ms, size = publish(root, scope, day_cuts, head, chosen, sources)
    payloads, startup_ms, calls = await mcp(repo, writer, root, manifest, queries, days, day_cuts)
    return payloads, manifest, {"verified_ms":verify_ms, "selection_ms":selection_ms, "export_ms":export_ms,
                                "stdio_startup_ms":startup_ms, "primary_mcp_calls_ms":calls, "end_to_end_ms":elapsed(total),
                                "source_rows_inspected_or_sought":work, "selected_revisions":len(chosen),
                                "selected_source_documents":len(sources), "export_bytes":size}


def stats(samples):
    return {"samples":len(samples), "min_ms":min(samples), "median_ms":statistics.median(samples), "max_ms":max(samples)}


async def missing_index_witness(repo, root, writer, scope, query, days):
    # A stored frontier label is not proof that an index is complete. Delete one indexed
    # declaration while keeping the authentic writer and schema valid. The frozen oracle
    # should catch this subtle failure at the actual transport, not rerank around it.
    with closing(Memory(writer).db) as conn:
        conn.execute("PRAGMA query_only=ON")
        conn.execute("BEGIN")
        mem = Memory(db=conn)
        _, head, _ = verified(mem, scope, days)
        side, _, _ = make_index(mem, head)
    with closing(side):
        require(side.execute("DELETE FROM keyed WHERE key=?", (query["claim_key"],)).rowcount == 1,
                "negative control did not remove its declaration")
        try:
            await trial(repo, root, writer, scope, [query], days, "indexed", (side, head))
        except (ValueError, BaseExceptionGroup) as exc:
            leaves = [exc]
            while any(isinstance(x, BaseExceptionGroup) for x in leaves):
                leaves = [y for x in leaves for y in (x.exceptions if isinstance(x, BaseExceptionGroup) else [x])]
            require(len(leaves) == 1 and isinstance(leaves[0], ValueError) and
                    str(leaves[0]) == f"frozen oracle mismatch: {query['case']}",
                    "negative control failed before reaching the frozen transport assertion")
        else:
            raise ValueError("frozen transport oracle did not reject the incomplete derived index")
    return {"case":query["case"], "status":"ORACLE_REJECTED_MISSING_INDEX_DECLARATION",
            "timed_trial":False, "autonomous_product_index_authentication_proven":False}


async def run(repo, fixture, repeats):
    manifest_raw = (fixture / "manifest.json").read_bytes()
    manifest = json.loads(manifest_raw)
    raw_catalog, raw_expected = (fixture / "catalogs.json").read_bytes(), (fixture / "expected.json").read_bytes()
    require(sha(raw_catalog) == manifest["catalogs_sha256"] and sha(raw_expected) == manifest["expected_sha256"],
            "fixture or oracle hash mismatch")
    catalogs, queries = json.loads(raw_catalog), json.loads(raw_expected)
    days = manifest["days"]
    out = {"schema":"og.path1.evidence-selection-probe/v1", "evidence_level":RUNTIME, "result":"PASS",
           "fixture_manifest_sha256":sha(manifest_raw), "fixture_scope":"screened fictional warehouse only",
           "checkout":subprocess.check_output(["git","rev-parse","HEAD"], cwd=repo, text=True).strip(),
           "runtime":{"python":sys.version.split()[0],"sqlite":sqlite3.sqlite_version,"platform":platform.system(),
                      "reported_cpu_count":os.cpu_count()},
           "warmups_per_arm_scope_tier":1, "recorded_repeats_per_arm_scope_tier":repeats,
           "alternation":"same writer, self-verify each arm, deterministic alternating AB/BA within each scope and tier",
           "timing_scope":"index build and journal ingest not in warm trials, both reported; no cache reset. "
                          "End-to-end includes actual MCP process startup and shutdown, primary calls and auxiliary "
                          "archive probes for redacted current abstention reasons. Single host, no service SLO.",
           "tiers":{}}
    with tempfile.TemporaryDirectory(prefix="og-selection-run-") as temp:
        root = Path(temp)
        for tier in TIERS:
            tier_root = root / str(tier)
            tier_root.mkdir()
            config = manifest["tiers"][str(tier)]
            raw = (fixture / config["file"]).read_bytes()
            require(sha(raw) == config["sha256"], "tier fixture hash mismatch")
            all_events = [json.loads(line) for line in raw.splitlines()]
            require(len(all_events) == config["count"], "tier count mismatch")
            out["tiers"][str(tier)] = {"raw_fixture_occurrences":len(all_events), "scopes":{}}
            for book in BOOKS:
                book_root = tier_root / book
                book_root.mkdir()
                writer = book_root / "writer.sqlite"
                catalog = catalogs[book]
                scope = catalog["scope"]
                scoped = [q for q in queries if q["scope"] == scope]
                start = clock()
                counts = seed_writer(writer, scope, all_events, catalog, days)
                ingest_ms = elapsed(start)
                with closing(Memory(writer).db) as conn:
                    conn.execute("PRAGMA query_only=ON")
                    conn.execute("BEGIN")
                    mem = Memory(db=conn)
                    day_cuts, head, index_build_verify_ms = verified(mem, scope, days)
                    index, index_build_ms, index_bytes = make_index(mem, head)
                with closing(index):
                    recorded = {arm:[] for arm in ARMS}
                    for repeat in range(repeats + 1):
                        order = ARMS if repeat % 2 == 0 else tuple(reversed(ARMS))
                        both = {}
                        for arm in order:
                            both[arm] = await trial(repo, book_root / f"{repeat}-{arm}", writer, scope, scoped, days, arm,
                                                    (index,head) if arm == "indexed" else None)
                            if repeat:
                                recorded[arm].append(both[arm][2])
                        require(both["scan"][:2] == both["indexed"][:2], "arm output/pin/status parity failed")
                    raw_count = counts.get(SOURCE,0) + counts.get("memory-background-v1",0)
                    require(raw_count == config["per_scope"][book], "scoped raw count mismatch")
                    section = {"scope":scope, "raw_scoped_occurrences":raw_count, "committed_writer_rows":sum(counts.values()),
                               "declaration_rows":counts[META],"day_marker_rows":counts[DAY],"enrollment_rows":1,
                               "verified_writer_frontier":{"sequence":head[0],"head":head[1]},
                               "catalog_revisions_available":len(catalog["revisions"]),"query_roots":len({q["claim_key"] for q in scoped}),
                               "oracle_cases_per_trial_per_arm":len(scoped),"oracle_status_counts":dict(Counter(q["expected_status"] for q in scoped)),
                               "ingest_ms":ingest_ms,"index_build_ms":index_build_ms,"index_build_verify_ms":index_build_verify_ms,
                               "index_allocated_bytes":index_bytes,
                               "same_detached_export":both["scan"][1]["export_sha256"],"arms":{}}
                    for arm, values in recorded.items():
                        distilled = {metric:stats([one[metric] for one in values]) for metric in
                                     ("verified_ms","selection_ms","export_ms","stdio_startup_ms","end_to_end_ms")}
                        distilled["primary_mcp_calls_ms"] = {
                            tool:stats([t for one in values for t in one["primary_mcp_calls_ms"][tool]])
                            for tool in values[0]["primary_mcp_calls_ms"]}
                        for field in ("source_rows_inspected_or_sought","selected_revisions","selected_source_documents","export_bytes"):
                            require(len({one[field] for one in values}) == 1, "replicates structurally differ")
                            distilled[field] = values[0][field]
                        section["arms"][arm] = distilled
                    out["tiers"][str(tier)]["scopes"][book] = section
        negative = next(q for q in queries if q["case"] == "old_unrelated_scope")
        out["falsifier"] = await missing_index_witness(repo, root / "negative-control",
                                                        root / "1" / "south" / "writer.sqlite",
                                                        catalogs["south"]["scope"], negative, days)
    require((fixture / "manifest.json").read_bytes() == manifest_raw and
            (fixture / "expected.json").read_bytes() == raw_expected, "fixture metadata changed")
    return out


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--repo", type=Path, required=True)
    p.add_argument("--fixture", type=Path, required=True)
    p.add_argument("--report", type=Path, required=True)
    p.add_argument("--repeats", type=int, choices=(2,4,6), default=4)
    args = p.parse_args()
    report = asyncio.run(asyncio.wait_for(run(args.repo.resolve(),args.fixture.resolve(),args.repeats), timeout=180))
    args.report.write_bytes(wire(report)+b"\n")
    print("PASS: exact product MCP evidence/status parity across all three tiers and both scopes.")


if __name__ == "__main__":
    main()
