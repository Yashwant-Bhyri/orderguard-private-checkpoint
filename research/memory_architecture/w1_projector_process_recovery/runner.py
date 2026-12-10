"""Exercise crash between durable source intake and atomic evidence publication, locally."""

import argparse
import asyncio
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import select
import signal
import sqlite3
import subprocess
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from orderguard_memory.store import Memory


ENV = "ORDERGUARD_MEMORY_EVIDENCE_"
TOOL = "compare_memory_evidence"
CAT_ID = "scoped-catalog-v1"
CAT_SCHEMA = "orderguard.memory.pinned-catalog/v1"
REV = "fictional-claim-revision"
HEARTBEAT = "fictional-heartbeat"
TIME = "2027-01-01T00:00:00Z"
EFFECTIVE = (1, 30)
WORDS = {
    "north/original": "北 warehouse counted 8 cartons.",
    "north/correction": "北 warehouse corrected the count to 7 cartons.",
    "south/original": "South warehouse counted 18 cartons.",
    "south/heartbeat": "Independent heartbeat, no claim revision.",
}


def check(condition, note):
    if not condition:
        raise RuntimeError(note)


def json_bytes(value):
    return json.dumps(value, sort_keys=True, ensure_ascii=False, separators=(",", ":")).encode("utf-8")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def sync_dir(path):
    directory = os.open(path, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(directory)
    finally:
        os.close(directory)


def atomic_write(path, value):
    with tempfile.NamedTemporaryFile(dir=path.parent, prefix=".pending-", delete=False) as f:
        f.write(json_bytes(value))
        f.flush()
        os.fsync(f.fileno())
        tmp = Path(f.name)
    os.replace(tmp, path)
    sync_dir(path.parent)


def read_json(path):
    return json.loads(path.read_bytes())


def scope(book):
    return f"fictional/warehouse/{book}"


def source_db(root, book):
    return root / f"source-{book}.sqlite"


def frontier(root, book):
    return root / f"source-{book}-frontier.json"


def active(root, book):
    return root / f"active-{book}.json"


def assert_standalone(path):
    with path.open("rb") as handle:
        check(handle.read(20)[18:20] == b"\x01\x01", "expected DELETE journal image")
    check(not any(Path(str(path) + suffix).exists() for suffix in ("-wal", "-shm", "-journal")),
          "unexpected DB journal sidecar")


def record(root, token):
    book, operation = token.split("/")
    ids = {"original": ("r1", None), "correction": ("r2", "r1")}
    with closing(Memory(source_db(root, book)).db) as conn:
        mem = Memory(db=conn)
        check(conn.execute("PRAGMA synchronous").fetchone()[0] >= 2, "source sync must be FULL or stricter")
        kind = HEARTBEAT if operation == "heartbeat" else REV
        title = "heartbeat"
        if kind == REV:
            revision, previous = ids[operation]
            title = json_bytes({
                "key": "stored_count", "revision": revision, "previous": previous,
                "effective": list(EFFECTIVE),
            }).decode("utf-8")
        mem.add(token, TIME, kind, scope(book), title, WORDS[token])
        check(mem.verify(), "source log failed its own chain verification")
        seq, digest = conn.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()

    # Separate source producer acknowledgement, written *after* the Memory transaction.
    state = {"scope": scope(book), "through": seq, "head": digest}
    atomic_write(frontier(root, book), state)
    return state


def source_rows(root, book, target):
    raw_path = source_db(root, book)
    with closing(sqlite3.connect(raw_path.as_uri() + "?mode=ro", uri=True, isolation_level=None)) as conn:
        conn.execute("PRAGMA query_only=ON")
        conn.execute("BEGIN")
        mem = Memory(db=conn)
        check(mem.verify(), "invalid durable source chain")
        rows = conn.execute("SELECT n,id,kind,origin,title,body,hash FROM log WHERE n <= ? ORDER BY n",
                            (target["through"],)).fetchall()
    check(len(rows) == target["through"] and rows[-1][-1] == target["head"],
          "committed source does not match requested cut/head")
    check(target["scope"] == scope(book) and all(r[3] == target["scope"] for r in rows),
          "source scope must match enrollment")
    return rows


def project(root, book, pause):
    target = read_json(frontier(root, book))
    rows = source_rows(root, book, target)
    old_path = active(root, book)
    old = read_json(old_path) if old_path.exists() else None
    if old:
        check(old["scope"] == target["scope"] and 0 < old["through"] <= target["through"]
              and rows[old["through"]-1][-1] == old["source_head"], "published prefix no longer replays")
        check(sha((root / old["export"]).read_bytes()) == old["export_sha256"], "published image no longer matches")
    temp_fd, file = tempfile.mkstemp(prefix=f".unpublished-{book}-", suffix=".sqlite", dir=root)
    os.close(temp_fd)
    staged = Path(file)
    with closing(Memory(staged).db) as conn:
        mem = Memory(db=conn)
        revisions = []
        for seq, sid, kind, origin, title, text, _ in rows:
            if kind == HEARTBEAT:
                continue
            check(kind == REV, "unexpected source kind")
            claim = json.loads(title)
            raw = text.encode("utf-8")
            digest = sha(raw)
            start_day, end_day = claim["effective"]
            mem.add(sid, TIME, "memory-evidence-source-v1", origin, claim["key"], text)
            revisions.append({
                "key": claim["key"], "revision": claim["revision"], "previous": claim["previous"],
                "known_from": seq, "valid_from": start_day, "valid_until": end_day, "deps": [],
                "pointer": {"source_id": sid, "source_sha256": digest, "start": 0,
                            "end": len(raw), "span_sha256": digest},
            })
        body = json_bytes({
            "schema": CAT_SCHEMA, "scope": scope(book), "through_cut": target["through"],
            "revisions": revisions,
        })
        mem.add(CAT_ID, TIME, "memory-evidence-catalog-v1", scope(book), "catalog", body.decode("utf-8"))
        check(mem.verify(), "projected log did not verify")
    assert_standalone(staged)
    with staged.open("rb") as data:
        os.fsync(data.fileno())
        export_hash = sha(data.read())
    sync_dir(root)

    if pause:
        # The runner waits for this deterministic marker, observes the files, then kills this
        # projector. No background task can advance the active pointer after the marker.
        print(json.dumps({"checkpoint": "export_synced_before_publication", "staged": staged.name,
                          "through": target["through"], "sha256": export_hash}), flush=True)
        while True:
            signal.pause()

    final = root / f"export-{book}-{target['through']}-{export_hash[:16]}.sqlite"
    if final.exists():
        check(sha(final.read_bytes()) == export_hash, "existing immutable export digest differs")
        staged.unlink()
    else:
        os.rename(staged, final)
    sync_dir(root)
    result = {"scope": target["scope"], "through": target["through"], "source_head": target["head"],
              "export": final.name, "export_sha256": export_hash, "catalog_id": CAT_ID,
              "catalog_sha256": sha(body)}
    atomic_write(old_path, result)
    return result


def child_command(mode, root, field, *options):
    return [sys.executable, "-B", str(Path(__file__).resolve()), mode, str(root), field, *options]


def child_result(mode, root, field):
    return json.loads(subprocess.check_output(child_command(mode, root, field), text=True, timeout=12))


def cut_proof(cut, status, token=None):
    check(cut["status"] == status and cut["authorizes_action"] is False, f"unexpected cut {cut}")
    if token is None:
        check(cut["proofs"] == [], "failed read leaked partial proof")
        return
    raw = WORDS[token].encode("utf-8")
    proofs = cut["proofs"]
    check(len(proofs) == 1, "fixture must resolve exactly one source version")
    p = proofs[0]
    check((p["source_id"], p["start"], p["end"], p["quote"].encode("utf-8"))
          == (token, 0, len(raw), raw) and p["encoding"] == "UTF-8"
          and p["source_sha256"] == p["span_sha256"] == sha(raw), "wrong source/proof bytes")
    expected_rev = "r2" if token.endswith("/correction") else "r1"
    check(p["revision"] == expected_rev, "wrong revision")


async def query(repo, root, book, first, last):
    pin = read_json(active(root, book))  # one atomic host pointer, never chosen by the MCP caller
    settings = {
        "PYTHONPATH": str(repo / "python"), "ORDERGUARD_HOME": str(root / "paper-home"),
        "OG_LLM": "replay", "ORDERGUARD_RECEIVER_URL": "",
        ENV + "EXPORT": str(root / pin["export"]), ENV + "EXPORT_SHA256": pin["export_sha256"],
        ENV + "SCOPE": pin["scope"], ENV + "CATALOG_ID": pin["catalog_id"],
        ENV + "CATALOG_SHA256": pin["catalog_sha256"],
    }
    params = StdioServerParameters(command=sys.executable, args=["-B", "-m", "orderguard_mcp"],
                                  cwd=str(repo), env=settings)
    async with stdio_client(params) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            res = await client.call_tool(TOOL, {"claim_key": "stored_count", "valid_at": 12,
                                              "earlier_known_cut": first, "later_known_cut": last})
    check(not res.isError and res.structuredContent, "MCP tool did not return a structured result")
    check(res.structuredContent == json.loads(res.content[0].text), "MCP result differs from text")
    result = res.structuredContent
    check(result["authorizes_action"] is False, "unexpected authority")
    check(all(result[label]["scope"] == pin["scope"] and result[label]["valid_at"] == 12
              for label in ("earlier", "later")), "scope or effective tick shifted")
    check((result["earlier"]["known_cut"], result["later"]["known_cut"]) == (first, last),
          "knowledge cut silently changed")
    return result


async def run(repo):
    with tempfile.TemporaryDirectory(prefix="og-project-restart-") as tmp:
        root = Path(tmp)
        (root / "paper-home").mkdir()
        original_source = child_result("source", root, "north/original")
        child_result("source", root, "south/original")
        child_result("source", root, "south/heartbeat")
        old_north = child_result("project", root, "north")
        south = child_result("project", root, "south")
        pointer_before = active(root, "north").read_bytes()
        before = await query(repo, root, "north", 0, original_source["through"])
        cut_proof(before["earlier"], "NOT_YET_KNOWN")
        cut_proof(before["later"], "EVIDENCE_RESOLVED", "north/original")

        # Actual committed correction and independently persisted writer acknowledgement.
        corrected_source = child_result("source", root, "north/correction")
        check(corrected_source["through"] == 2 and corrected_source["head"] != original_source["head"],
              "source correction was not committed as a separate event")
        expect_file = active(root, "north")
        process = subprocess.Popen(child_command("project", root, "north", "--pause"), stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, text=True)
        try:
            readable, _, _ = select.select([process.stdout], [], [], 10)
            check(readable, "publisher did not reach the pre-publication checkpoint")
            line = process.stdout.readline()
            check(line, "publisher exited before it could be killed at the requested checkpoint")
            checkpoint = json.loads(line)
            check(checkpoint["checkpoint"] == "export_synced_before_publication" and checkpoint["through"] == 2,
                  "wrong publisher barrier")
            abandoned = root / checkpoint["staged"]
            check(sha(abandoned.read_bytes()) == checkpoint["sha256"], "staged export did not reach the barrier")
            check(expect_file.read_bytes() == pointer_before, "publisher advanced pointer before intended barrier")
            os.kill(process.pid, signal.SIGKILL)
            _, failure_log = process.communicate(timeout=5)
            check(process.returncode == -signal.SIGKILL and not failure_log, "expected actual SIGKILL")
        finally:
            if process.poll() is None:
                process.kill()
                process.communicate(timeout=5)

        check(expect_file.read_bytes() == pointer_before, "interrupted generation was published")
        rows = source_rows(root, "north", read_json(frontier(root, "north")))
        check([row[1] for row in rows] == ["north/original", "north/correction"],
              "actual writer journal lost or duplicated a committed source event")
        # Counterexample: changing the question to the stale publisher watermark returns real
        # historical proof. It must not satisfy a required source cut acknowledged by the writer.
        stale_pin_reply = await query(repo, root, "north", 0, old_north["through"])
        cut_proof(stale_pin_reply["later"], "EVIDENCE_RESOLVED", "north/original")
        matches_required_cut = stale_pin_reply["later"]["known_cut"] == corrected_source["through"]
        check(not matches_required_cut, "stale publisher watermark was treated as current source progress")

        pending = await query(repo, root, "north", original_source["through"], corrected_source["through"])
        check(pending["status"] == "COMPARISON_UNAVAILABLE" and pending["delta"] is None,
              "pending correction should leave later evidence unavailable")
        cut_proof(pending["earlier"], "EVIDENCE_RESOLVED", "north/original")
        cut_proof(pending["later"], "COVERAGE_GAP")
        unaffected = await query(repo, root, "south", 1, 2)
        check(unaffected["status"] == "UNCHANGED" and unaffected["delta"] == [], "unrelated scope was affected")
        for label in ("earlier", "later"):
            cut_proof(unaffected[label], "EVIDENCE_RESOLVED", "south/original")

        recovered = child_result("project", root, "north")
        check(recovered["source_head"] == corrected_source["head"] and recovered["through"] == 2,
              "new projector did not publish the acknowledged correction")
        check(recovered["export_sha256"] == checkpoint["sha256"],
              "replay did not independently rebuild the staged content")
        result = await query(repo, root, "north", original_source["through"], corrected_source["through"])
        check(result["status"] == "CHANGED" and result["delta"] == [
            {"key": "stored_count", "earlier_revision": "r1", "later_revision": "r2"},
        ], "corrected evidence was not exposed after replay")
        cut_proof(result["earlier"], "EVIDENCE_RESOLVED", "north/original")
        cut_proof(result["later"], "EVIDENCE_RESOLVED", "north/correction")
        check(before["later"]["proofs"] == pending["earlier"]["proofs"] == result["earlier"]["proofs"],
              "original historical proof was rewritten")
        check(south == read_json(active(root, "south")), "unrelated publication pointer changed")
        check(unaffected == await query(repo, root, "south", 1, 2), "unrelated result changed")
        check(sha((root / old_north["export"]).read_bytes()) == old_north["export_sha256"],
              "older published image bytes changed")
        return {"schema":"og.path1.synthetic_projection_crash_probe/v1", "status":"PASS",
                "repo_head":subprocess.check_output(["git","rev-parse","HEAD"], cwd=repo, text=True).strip(),
                "writer_frontiers":{"original":original_source,"durable_correction":corrected_source},
                "active_publications":{"old":old_north,"recovered":recovered,"south":south},
                "fault":{"actual_child_sigkill":True,"exit_status":process.returncode,
                         "committed_source_exists":True,"prior_pointer_unchanged":True,"staging_cut":checkpoint["through"],
                         "rebuilt_matches_staged":True},
                "stdio":{"before":before,"pending":pending,"recovered":result,"unaffected":unaffected},
                "stale_cut_counterexample":{"old_publisher_cut":old_north["through"],
                                            "required_source_cut":corrected_source["through"],
                                            "wrong_request_later":stale_pin_reply["later"]["status"],
                                            "matches_required_cut":matches_required_cut},
                "limits":"Single writer and single projector per book; independently committed scope files, fixed fixture. "
                         "No native writer->MCP service, writer crash test, automatic freshness, shared-stream projection, "
                         "multi-tenant authentication, compaction, model, throughput, or power-loss claims."}


def main():
    p = argparse.ArgumentParser(description=__doc__)
    cmds = p.add_subparsers(dest="mode", required=True)
    source = cmds.add_parser("source")
    source.add_argument("root", type=Path); source.add_argument("token", choices=WORDS)
    publish = cmds.add_parser("project")
    publish.add_argument("root", type=Path); publish.add_argument("book", choices=("north","south"))
    publish.add_argument("--pause", action="store_true")
    scenario = cmds.add_parser("scenario")
    scenario.add_argument("--repo", type=Path, required=True); scenario.add_argument("--report", type=Path, required=True)
    args = p.parse_args()
    if args.mode == "source":
        print(json.dumps(record(args.root, args.token)))
    elif args.mode == "project":
        print(json.dumps(project(args.root, args.book, args.pause)))
    else:
        result = asyncio.run(asyncio.wait_for(run(args.repo), timeout=45))
        args.report.write_bytes(json_bytes(result) + b"\n")
        print("PASS: killed uncommitted projector generation; preserved exact history and unrelated scope; replayed correction over MCP.")


if __name__ == "__main__":
    main()
