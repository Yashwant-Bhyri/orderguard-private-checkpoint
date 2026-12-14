"""Functional stdio checks for the opted-in local Memory frontier reader."""

import asyncio
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from orderguard_memory import current_evidence as current
from orderguard_memory.evidence_bundle import CATALOG
from orderguard_memory.evidence_comparison import ENV
from orderguard_memory.store import Memory

ROOT = Path(__file__).resolve().parents[3]
SCOPE, STREAM = "fictional/archive/north", "writer/north"
STAMP = "2027-01-01T00:00:00Z"
KEY, TOOL = "stored_count", "read_current_memory_evidence"
OLD, NEW = "北 archive counted 8 cartons.", "北 archive corrected the count to 7 cartons."
ARGS = {"claim_key": KEY, "valid_at": 12}


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Fixture:
    def __init__(self, root: Path):
        self.root = root
        self.writer_path = root / "writer.sqlite"
        self.pointer = root / "active.json"
        self.writer = Memory(self.writer_path)
        self.writer.add(current.HEADER_ID, STAMP, current.HEADER_KIND, SCOPE, "enrollment",
                         json.dumps({"scope": SCOPE, "stream": STREAM}))
        self.writer.add("r1", STAMP, "synthetic-claim", SCOPE, KEY, OLD)
        self.initial = self.publish("initial")

    def advance_writer(self):
        self.writer.add("r2", STAMP, "synthetic-claim", SCOPE, KEY, NEW)

    def set_manifest(self, payload):
        temporary = self.pointer.with_suffix(".next")
        temporary.write_text(json.dumps(payload), encoding="utf-8")
        temporary.replace(self.pointer)

    def publish(self, name, *, extra_cut=0):
        check = self.writer.verify()
        if not check:
            raise ValueError("corrupt source fixture")
        claims = self.writer.db.execute(
            "SELECT n,id,body FROM log WHERE kind='synthetic-claim' ORDER BY n").fetchall()
        through, head = self.writer.db.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()
        dest = self.root / (name + ".sqlite")
        revisions = []
        with closing(Memory(dest).db) as connection:
            export = Memory(db=connection)
            for known, sid, text in claims:
                raw = text.encode("utf-8")
                export.add(sid, STAMP, "memory-evidence-source-v1", SCOPE, KEY, text)
                revisions.append({
                    "key": KEY, "revision": sid, "previous": "r1" if sid == "r2" else None,
                    "known_from": known, "valid_from": 1, "valid_until": 30, "deps": [],
                    "pointer": {"source_id": sid, "source_sha256": sha(raw), "start": 0,
                                "end": len(raw), "span_sha256": sha(raw)},
                })
            body = json.dumps({"schema": CATALOG, "scope": SCOPE, "through_cut": through + extra_cut,
                               "revisions": revisions})
            export.add("catalog", STAMP, "memory-evidence-catalog-v1", SCOPE, "catalog", body)
        manifest = {"schema": current.PUBLICATION_SCHEMA, "scope": SCOPE, "stream": STREAM,
                    "through": through, "source_head": head, "export": dest.name,
                    "export_sha256": sha(dest.read_bytes()), "catalog_id": "catalog",
                    "catalog_sha256": sha(body.encode("utf-8"))}
        self.set_manifest(manifest)
        return manifest

    def environment(self):
        return {
            "PYTHONPATH": str(ROOT / "python"), "ORDERGUARD_HOME": str(self.root / "paper-home"),
            "OG_LLM": "replay", "ORDERGUARD_RECEIVER_URL": "",
            ENV + "SCOPE": SCOPE, ENV + "WRITER_STREAM": STREAM, ENV + "WRITER_DB": str(self.writer_path),
            ENV + "PUBLICATION": str(self.pointer),
            ENV + "EXPORT": str(self.root / self.initial["export"]),
            ENV + "EXPORT_SHA256": self.initial["export_sha256"],
            ENV + "CATALOG_ID": self.initial["catalog_id"], ENV + "CATALOG_SHA256": self.initial["catalog_sha256"],
        }


def tool_transport(env):
    return StdioServerParameters(command=os.sys.executable, args=["-B", "-m", "orderguard_mcp"],
                                 cwd=str(ROOT), env=env)


async def payload(client, tool=TOOL, args=ARGS):
    result = await client.call_tool(tool, args)
    assert not result.isError
    body = result.structuredContent
    assert body == json.loads(result.content[0].text)
    assert body["authorizes_action"] is False
    return body


class CurrentMemoryEvidenceTest(unittest.TestCase):
    def assert_gap(self, response, status):
        self.assertEqual(response["status"], status)
        self.assertIsNone(response["evidence"])
        self.assertIs(response["authorizes_action"], False)

    def assert_exact(self, response, text, rev, cut):
        self.assertEqual(response["status"], "EVIDENCE_RESOLVED")
        self.assertEqual(response["sampled_writer_frontier"]["sequence"], cut)
        self.assertEqual(response["evidence"]["known_cut"], cut)
        self.assertIs(response["authorizes_action"], False)
        self.assertIs(response["evidence"]["authorizes_action"], False)
        proof, = response["evidence"]["proofs"]
        raw = text.encode("utf-8")
        self.assertEqual((proof["quote"], proof["revision"], proof["start"], proof["end"]), (text, rev, 0, len(raw)))
        self.assertEqual(proof["span_sha256"], sha(raw))

    def test_current_reads_real_writer_without_an_ack_and_historical_is_separate(self):
        async def scenario():
            with tempfile.TemporaryDirectory() as tmp:
                fixture = Fixture(Path(tmp))
                with closing(fixture.writer.db):
                    # Keep the writer open with an uncheckpointed WAL after changing modes.
                    self.assertEqual(fixture.writer.db.execute("PRAGMA journal_mode=WAL").fetchone(), ("wal",))
                    async with stdio_client(tool_transport(fixture.environment())) as streams:
                        async with ClientSession(*streams) as client:
                            await client.initialize()
                            tool = next(t for t in (await client.list_tools()).tools if t.name == TOOL)
                            self.assertTrue(tool.annotations.readOnlyHint)
                            self.assertEqual(set(tool.inputSchema["properties"]), set(ARGS))
                            wrong = await client.call_tool(TOOL, {**ARGS, "known_cut": 2})
                            self.assertTrue(wrong.isError)

                            self.assert_exact(await payload(client), OLD, "r1", 2)
                            fixture.advance_writer()  # No external frontier receipt exists.
                            self.assertTrue(fixture.writer_path.with_name("writer.sqlite-wal").exists())
                            gap = await payload(client)
                            self.assert_gap(gap, "PUBLICATION_LAG")
                            self.assertEqual(gap["sampled_writer_frontier"]["sequence"], 3)

                            history = await payload(client, "compare_memory_evidence", {
                                **ARGS, "earlier_known_cut": 1, "later_known_cut": 2,
                            })
                            self.assertEqual(history["later"]["proofs"][0]["quote"], OLD)
                            self.assertEqual(history["later"]["known_cut"], 2)

                            first = fixture.initial
                            fixture.set_manifest({**first, "through": 99})
                            self.assert_gap(await payload(client), "PUBLICATION_AHEAD")
                            fixture.set_manifest({**first, "stream": "writer/other"})
                            self.assert_gap(await payload(client), "PUBLICATION_BINDING_MISMATCH")
                            fixture.set_manifest({**first, "export": "../untrusted.sqlite"})
                            self.assert_gap(await payload(client), "PUBLICATION_INVALID")
                            fixture.pointer.unlink()
                            self.assert_gap(await payload(client), "PUBLICATION_UNAVAILABLE")

                            correct = fixture.publish("corrected")
                            fixture.set_manifest({**correct, "source_head": "0" * 64})
                            self.assert_gap(await payload(client), "FRONTIER_HASH_MISMATCH")
                            fixture.publish("incorrect_coverage", extra_cut=1)
                            self.assert_gap(await payload(client), "CATALOG_FRONTIER_MISMATCH")
                            fixture.set_manifest(correct)
                            self.assert_exact(await payload(client), NEW, "r2", 3)
        asyncio.run(asyncio.wait_for(scenario(), timeout=20))

    def test_source_or_publication_moving_during_resolution_withholds_buffered_proof(self):
        for moved in ("writer", "publication"):
            with self.subTest(moved=moved), tempfile.TemporaryDirectory() as tmp:
                fixture = Fixture(Path(tmp))
                with closing(fixture.writer.db):
                    enrolled = current.Enrollment.from_environment(fixture.environment())
                    original = current.read_evidence_bundle

                    def evidence_then_move(*args, **kwargs):
                        verified = original(*args, **kwargs)
                        self.assertTrue(verified["preview_evidence_ready"])
                        if moved == "writer":
                            fixture.advance_writer()
                        else:
                            fixture.publish("alternate_same_cut")
                        return verified

                    with patch.object(current, "read_evidence_bundle", side_effect=evidence_then_move):
                        self.assert_gap(enrolled.read(KEY, 12), "FRONTIER_CHANGED_DURING_READ")

    def test_writer_missing_or_wrong_enrollment_and_opt_in(self):
        async def scenario():
            with tempfile.TemporaryDirectory() as tmp:
                fixture = Fixture(Path(tmp))
                with closing(fixture.writer.db):
                    env = fixture.environment()
                    env[ENV + "WRITER_STREAM"] = "writer/other"
                    async with stdio_client(tool_transport(env)) as streams:
                        async with ClientSession(*streams) as client:
                            await client.initialize()
                            self.assert_gap(await payload(client), "WRITER_BINDING_MISMATCH")

                    env[ENV + "WRITER_STREAM"] = STREAM
                    env[ENV + "WRITER_DB"] = str(Path(tmp) / "missing.sqlite")
                    async with stdio_client(tool_transport(env)) as streams:
                        async with ClientSession(*streams) as client:
                            await client.initialize()
                            self.assert_gap(await payload(client), "WRITER_UNAVAILABLE")
                    self.assertFalse(Path(env[ENV + "WRITER_DB"]).exists())

                    config = {"PYTHONPATH": str(ROOT / "python")}
                    async with stdio_client(tool_transport(config)) as streams:
                        async with ClientSession(*streams) as client:
                            await client.initialize()
                            self.assertNotIn(TOOL, [t.name for t in (await client.list_tools()).tools])
        asyncio.run(asyncio.wait_for(scenario(), timeout=20))


if __name__ == "__main__":
    unittest.main()
