"""Project a frozen synthetic story and run its independent oracle over actual MCP stdio."""

import argparse
import asyncio
import hashlib
from importlib.metadata import version
import json
import os
from pathlib import Path
import sqlite3
import subprocess
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

TOOL = "compare_memory_evidence"
ENV = "ORDERGUARD_MEMORY_EVIDENCE_"
CATALOG_SCHEMA = "orderguard.memory.pinned-catalog/v1"
SIDECARS = ("-wal", "-shm", "-journal")
NOTICE = (
    "Closed pre-scoped exports, frozen synthetic oracle, one MCP transport tool, and a clean "
    "process restart only. Not a source publisher, real write/replay/compaction, historical model "
    "delivery, real tenant access control, semantic, throughput, RMS, or live-readiness result."
)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def expect(condition, note):
    if not condition:
        raise RuntimeError(note)


def make_enrollments(story, directory):
    # Fixture projection uses the story only. The oracle is consulted only after execution.
    from orderguard_memory.store import Memory
    rows = story["revisions"]
    enrollment = {}
    original = {}
    occurrence = {}
    for book in sorted({r["book"] for r in rows}):
        scope = f"fictional/carton-archive/{book}"
        db = directory / f"enrolled-{book}.sqlite"
        mem = Memory(db)
        versions = []
        for row in rows:
            if row["book"] != book:
                continue
            key, rev = row["key"], row["rev"]
            sid = f"{book}/{key}/{rev}"
            text = row["text"]
            # Null points to a syntactically valid, deliberately nonexistent occurrence.
            raw = b"\x00" if text is None else text.encode("utf-8")
            if text is not None:
                mem.add(sid, "2027-01-01T00:00:00Z", "memory-evidence-source-v1", scope, key, text)
                occurrence[book, key, rev] = (sid, raw)
            deps = [part.split(":", 1) for part in row.get("requires", [])]
            versions.append({
                "key": key, "revision": rev, "known_from": row["known"], "valid_from": row["from"],
                "valid_until": row["until"], "previous": row["prev"],
                "deps": [{"key": dep_key, "revision": dep_rev} for dep_key, dep_rev in deps],
                "pointer": {
                    "source_id": sid, "source_sha256": sha(raw), "start": 0,
                    "end": len(raw), "span_sha256": sha(raw),
                },
            })
        catalog_id = f"{book}/catalog"
        body = json.dumps({"schema": CATALOG_SCHEMA, "scope": scope, "revisions": versions,
                           "through_cut": story["window"]["last_day"]},
                          ensure_ascii=False, sort_keys=True, separators=(",", ":"))
        mem.add(catalog_id, "2027-01-01T00:00:00Z", "memory-evidence-catalog-v1", scope, "catalog", body)
        expect(mem.verify(), f"{book} enrollment did not verify")
        mem.db.close()
        digest = sha(db.read_bytes())
        original[book] = (db, digest)
        enrollment[book] = {
            ENV + "EXPORT": str(db), ENV + "SCOPE": scope,
            ENV + "EXPORT_SHA256": digest, ENV + "CATALOG_ID": catalog_id,
            ENV + "CATALOG_SHA256": sha(body.encode("utf-8")),
        }
    return enrollment, original, occurrence


def transport(repo, directory, enrollment):
    home = directory / "paper-home"
    home.mkdir(exist_ok=True)
    env = {"PATH": os.environ.get("PATH", os.defpath), "HOME": str(home)}
    env.update(PYTHONPATH=str(repo / "python"), ORDERGUARD_HOME=str(home),
               OG_LLM="replay", ORDERGUARD_RECEIVER_URL="")
    env.update(enrollment)
    return StdioServerParameters(command=sys.executable, args=["-B", "-m", "orderguard_mcp"],
                                 cwd=str(repo), env=env)


def application_args(row):
    book, key, effective, known, *_ = row
    expect(known >= 1, "the pair adapter needs an earlier nonnegative cut")
    return {"claim_key": key, "valid_at": effective, "earlier_known_cut": known - 1,
            "later_known_cut": known}


async def inspect(client, arguments):
    result = await client.call_tool(TOOL, arguments)
    expect(not result.isError, f"MCP error for {arguments}: {result.content}")
    blocks = [block.text for block in result.content if block.type == "text"]
    expect(len(blocks) == 1, "unexpected text block count")
    payload = json.loads(blocks[0])
    expect(payload == result.structuredContent, "structured and text MCP replies differ")
    expect(payload["authorizes_action"] is False, "comparison cannot authorize an action")
    expect(all(payload[cut]["authorizes_action"] is False for cut in ("earlier", "later")),
           "a nested evidence cut cannot authorize an action")
    return payload


async def run_session(repo, directory, enrollment, batch, extra_scope=None):
    observations = []
    controls = {}
    async with stdio_client(transport(repo, directory, enrollment)) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            tools = (await client.list_tools()).tools
            selected = next((tool for tool in tools if tool.name == TOOL), None)
            expect(selected is not None and selected.annotations.readOnlyHint, "missing read-only MCP tool")
            for row in batch:
                observations.append(await inspect(client, application_args(row)))
            if extra_scope is not None:
                result = await client.call_tool(TOOL, {**application_args(batch[0]), "scope": extra_scope})
                controls["scope_override_rejected"] = bool(result.isError)
                expect(controls["scope_override_rejected"], "scope override must be rejected")
                payload = await inspect(client, {"claim_key": "review", "valid_at": 30,
                                                 "earlier_known_cut": 180, "later_known_cut": 181})
                controls["other_scope_only_claim"] = payload["later"]["status"]
                expect(payload["later"]["status"] == "MISSING_EVIDENCE" and not payload["later"]["proofs"],
                       "south must not be able to query a north-only claim")
    return observations, controls


async def bad_export_pin(repo, directory, enrollment, row):
    async with stdio_client(transport(repo, directory, enrollment)) as streams:
        async with ClientSession(*streams) as client:
            await client.initialize()
            got = await inspect(client, application_args(row))
            expected = "SNAPSHOT_DIGEST_MISMATCH"
            expect(got["status"] == "COMPARISON_UNAVAILABLE", "wrong pin was accepted as a comparison")
            for cut in ("earlier", "later"):
                expect(got[cut]["status"] == expected and not got[cut]["proofs"],
                       "wrong pin disclosed or substituted evidence")
    return expected


def verify_oracle(rows, observations, enrollment, occurrence):
    for row, pair in zip(rows, observations, strict=True):
        book, key, effective, known, status, revisions = row
        got = pair["later"]  # query known=K via the comparison's (K-1, K).
        expect(got["status"] == status, f"{row}: got {got['status']}")
        expect(got["scope"] == enrollment[book][ENV + "SCOPE"] and got["valid_at"] == effective
               and got["known_cut"] == known, f"wrong scope or cut: {row}")
        expect(got["preview_evidence_ready"] is (status == "EVIDENCE_RESOLVED"), f"readiness: {row}")
        expect([p["revision"] for p in got["proofs"]] == revisions, f"proof closure: {row}")
        for p in got["proofs"]:
            sid, raw = occurrence[book, p["key"], p["revision"]]
            expect(p["source_id"] == sid and p["encoding"] == "UTF-8" and p["source_field"] == "body",
                   f"wrong proof origin: {row}")
            expect((p["start"],p["end"]) == (0,len(raw)) and p["quote"].encode("utf-8") == raw,
                   f"wrong proof bytes: {row}")
            expect(p["source_sha256"] == p["span_sha256"] == sha(raw), f"wrong proof digests: {row}")


def verify_files(original):
    for book, (db, digest) in original.items():
        expect(sha(db.read_bytes()) == digest, f"{book} export bytes changed")
        expect(not any(Path(str(db) + suffix).exists() for suffix in SIDECARS), f"{book} created sidecars")


async def run(args):
    code_paths = ("python/orderguard_mcp", "python/orderguard_memory")
    repo_head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=args.repo, text=True).strip()
    subtree_hashes = {path: subprocess.check_output(["git", "rev-parse", f"{repo_head}:{path}"],
                                                    cwd=args.repo, text=True).strip()
                      for path in code_paths}
    expect(subprocess.run(["git", "diff", "--quiet", repo_head, "--", *code_paths], cwd=args.repo).returncode == 0,
           "candidate product code differs from the checked-out commit")
    story_bytes = (args.fixture / "story.json").read_bytes()
    expected_bytes = (args.fixture / "expected.json").read_bytes()
    story = json.loads(story_bytes)
    expected = json.loads(expected_bytes)
    with tempfile.TemporaryDirectory(prefix="og-181-enrollment-") as tmp:
        directory = Path(tmp)
        enrollment, original, occurrence = make_enrollments(story, directory)
        verify_files(original)
        pairs = {}
        controls = {}
        for book in enrollment:
            rows = [row for row in expected if row[0] == book]
            pairs[book], obs = await run_session(args.repo, directory, enrollment[book], rows,
                                                 extra_scope="fictional/carton-archive/north" if book == "south" else None)
            controls.update(obs)
            verify_oracle(rows, pairs[book], enrollment, occurrence)
        verify_files(original)
        # New subprocesses, reverse both the book order and the within-book query order.
        for book in reversed(enrollment):
            rows = [row for row in reversed(expected) if row[0] == book]
            actual, _ = await run_session(args.repo, directory, enrollment[book], rows)
            verify_oracle(rows, actual, enrollment, occurrence)
            expect(actual == list(reversed(pairs[book])), f"full MCP result changed after {book} restart")
        verify_files(original)
        for book in enrollment:
            row = next(row for row in expected if row[0] == book and row[5])
            bad = dict(enrollment[book])
            bad[ENV + "EXPORT_SHA256"] = "0" * 64
            controls[f"{book}_bad_export_pin"] = await bad_export_pin(args.repo, directory, bad, row)
        verify_files(original)
        expect((args.fixture / "story.json").read_bytes() == story_bytes
               and (args.fixture / "expected.json").read_bytes() == expected_bytes, "fixture/oracle changed")
        return {
            "evidence_level": "actual_python_mcp_stdio_read_only_closed_fixture",
            "result": "PASS", "repo_head": repo_head, "tested_product_tree_objects": subtree_hashes,
            "versions": {"python": sys.version.split()[0], "sqlite": sqlite3.sqlite_version, "mcp": version("mcp")},
            "fixture_sha256": {"story.json": sha(story_bytes), "expected.json": sha(expected_bytes)},
            "oracle_rows": len(expected), "matching_after_clean_restart": len(expected),
            "scopes": list(enrollment), "unchanged_export_sha256": {k: v[1] for k, v in original.items()},
            "sidecars": False, "verification": controls,
            "method": "Read requested knowledge K from later side of actual paired MCP call (K-1, K).",
            "limits": NOTICE, "initial_payloads_by_scope": pairs,
        }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, required=True)
    parser.add_argument("--fixture", type=Path, required=True)
    parser.add_argument("--report", type=Path, required=True)
    args = parser.parse_args()
    result = asyncio.run(asyncio.wait_for(run(args), timeout=45))
    args.report.write_text(json.dumps(result, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{result['result']}: {result['oracle_rows']} oracle rows plus "
          f"{result['matching_after_clean_restart']} identical reads after restart across two isolated enrollments.")


if __name__ == "__main__":
    main()
