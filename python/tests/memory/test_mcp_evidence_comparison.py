"""Exercise the normal MCP subprocess with a fresh fictional pinned Memory export."""

import asyncio
import hashlib
import json
import os
from pathlib import Path
import sys
import tempfile
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from orderguard_memory.evidence_bundle import CATALOG
from orderguard_memory.evidence_comparison import ENV
from orderguard_memory.store import Memory

ROOT = Path(__file__).resolve().parents[3]
TOOL = "compare_memory_evidence"
SCOPE = "fictional/sunny-archive/book-a"
CATALOG_ID = "local-catalog"
QUERY = {"claim_key": "review", "valid_at": 50, "earlier_known_cut": 14, "later_known_cut": 20}


def sha(body):
    return hashlib.sha256(body).hexdigest()


def enroll_fixture(path):
    mem = Memory(path)
    source_bytes = {}

    def revision(key, rev, cut, text, quote, *, previous=None, deps=(), absent=False):
        sid = key + "/" + rev
        raw, span = text.encode("utf-8"), quote.encode("utf-8")
        start = raw.rindex(span)  # The data deliberately includes an earlier identical occurrence.
        if not absent:
            source_bytes[sid] = raw
            mem.add(sid, "2026-01-01T00:00:00Z", "memory-evidence-source-v1", SCOPE, key, text)
        return {
            "key": key, "revision": rev, "previous": previous, "known_from": cut,
            "valid_from": 40, "valid_until": 60,
            "deps": [{"key": k, "revision": v} for k, v in deps],
            "pointer": {"source_id": sid, "source_sha256": sha(raw), "start": start,
                        "end": start + len(span), "span_sha256": sha(span)},
        }

    versions = [
        revision("expected", "e1", 5, "Expected count: 40.", "40"),
        revision("receiver", "r1", 10, "39 of something else. 校验: received 39 units.", "39"),
        revision("receiver", "r2", 15, "38 of something else. 校验: received 38 units.", "38", previous="r1"),
        revision("review", "b1", 10, "Original review: 1 outstanding.", "1 outstanding",
                 deps=(("expected", "e1"), ("receiver", "r1"))),
        revision("review", "b2", 20, "Corrected review: 2 outstanding.", "2 outstanding", previous="b1",
                 deps=(("expected", "e1"), ("receiver", "r2"))),
        revision("independent", "i1", 6, "Independent fictional count: 12.", "12"),
        revision("repeat", "s1", 7, "First bulletin cites 34.", "34"),
        revision("repeat", "s2", 18, "Reissued bulletin still cites 34.", "34", previous="s1"),
        revision("pending", "p1", 6, "Another review needs the receipt.", "needs the receipt",
                 deps=(("expected", "e1"), ("absent", "a1"))),
        revision("absent", "a1", 6, "This source was not preserved.", "not preserved", absent=True),
    ]
    body = json.dumps({"schema": CATALOG, "scope": SCOPE, "through_cut": 20, "revisions": versions})
    mem.add(CATALOG_ID, "2026-01-01T00:00:00Z", "memory-evidence-catalog-v1", SCOPE, "Catalog", body)
    assert mem.verify()
    mem.db.close()
    image = path.read_bytes()
    return image, source_bytes, {
        ENV + "EXPORT": str(path),
        ENV + "SCOPE": SCOPE,
        ENV + "EXPORT_SHA256": sha(image),
        ENV + "CATALOG_ID": CATALOG_ID,
        ENV + "CATALOG_SHA256": sha(body.encode()),
    }


def params(home, enrollment):
    env = {key: os.environ[key] for key in ("PATH", "HOME") if key in os.environ}
    env.update({"PYTHONPATH": str(ROOT / "python"), "ORDERGUARD_HOME": str(home),
                "OG_LLM": "replay", "ORDERGUARD_RECEIVER_URL": "", **enrollment})
    return StdioServerParameters(command=sys.executable, args=["-B", "-m", "orderguard_mcp"],
                                 cwd=str(ROOT), env=env)


async def tool_result(client, **changes):
    result = await client.call_tool(TOOL, {**QUERY, **changes})
    assert not result.isError
    # Inspect the result payload actually returned over stdio, not an imagined model effect.
    text_blocks = [item.text for item in result.content if item.type == "text"]
    assert len(text_blocks) == 1
    payload = json.loads(text_blocks[0])
    assert result.structuredContent == payload
    assert payload["authorizes_action"] is False
    return payload


class EvidenceComparisonMCP(unittest.TestCase):
    def test_real_tool_proves_correction_without_rewriting_history(self):
        async def scenario():
            with tempfile.TemporaryDirectory() as tmp:
                path = Path(tmp) / "scope.sqlite"
                image, raw, config = enroll_fixture(path)
                async with stdio_client(params(Path(tmp), config)) as streams:
                    async with ClientSession(*streams) as client:
                        await client.initialize()
                        tool = next(t for t in (await client.list_tools()).tools if t.name == TOOL)
                        self.assertTrue(tool.annotations.readOnlyHint)
                        self.assertEqual(set(tool.inputSchema["properties"]), set(QUERY))
                        rejected = await client.call_tool(TOOL, {**QUERY, "scope": "other-book"})
                        self.assertTrue(rejected.isError)

                        corrected = await tool_result(client)
                        self.assertEqual(corrected["status"], "CHANGED")
                        self.assertEqual(corrected["delta"], [
                            {"key": "receiver", "earlier_revision": "r1", "later_revision": "r2"},
                            {"key": "review", "earlier_revision": "b1", "later_revision": "b2"},
                        ])
                        self.assertEqual([p["quote"] for p in corrected["earlier"]["proofs"]],
                                         ["40", "39", "1 outstanding"])
                        self.assertEqual([p["quote"] for p in corrected["later"]["proofs"]],
                                         ["40", "38", "2 outstanding"])
                        for cut in ("earlier", "later"):
                            self.assertEqual(corrected[cut]["valid_at"], 50)
                            self.assertEqual(corrected[cut]["scope"], SCOPE)
                            self.assertFalse(corrected[cut]["authorizes_action"])
                            for proof in corrected[cut]["proofs"]:
                                source = raw[proof["source_id"]]
                                peek = source[proof["start"]:proof["end"]]
                                self.assertEqual(peek.decode("utf-8"), proof["quote"])
                                self.assertEqual((sha(source), sha(peek)),
                                                 (proof["source_sha256"], proof["span_sha256"]))
                                if proof["key"] == "receiver":
                                    self.assertGreater(proof["start"], source.index(peek))

                        unchanged = await tool_result(client, claim_key="independent")
                        self.assertEqual((unchanged["status"], unchanged["delta"]), ("UNCHANGED", []))
                        self.assertEqual(unchanged["earlier"]["proofs"], unchanged["later"]["proofs"])

                        republished = await tool_result(client, claim_key="repeat")
                        self.assertEqual(republished["status"], "CHANGED")
                        self.assertEqual(republished["delta"], [
                            {"key": "repeat", "earlier_revision": "s1", "later_revision": "s2"},
                        ])
                        self.assertEqual(republished["earlier"]["proofs"][0]["quote"],
                                         republished["later"]["proofs"][0]["quote"])

                        missing = await tool_result(client, claim_key="pending")
                        self.assertEqual((missing["status"], missing["delta"]), ("COMPARISON_UNAVAILABLE", None))
                        for cut in ("earlier", "later"):
                            self.assertEqual(missing[cut]["status"], "MISSING_EVIDENCE")
                            self.assertEqual(missing[cut]["unresolved_key"], "absent")
                            self.assertEqual(missing[cut]["proofs"], [])

                        stale = await tool_result(client, later_known_cut=15)
                        self.assertEqual(stale["status"], "COMPARISON_UNAVAILABLE")
                        self.assertEqual(stale["later"]["status"], "SUPERSEDED")
                        self.assertEqual(stale["later"]["proofs"], [])
                        self.assertEqual(stale["earlier"], corrected["earlier"])

                        beyond_pin = await tool_result(client, later_known_cut=21)
                        self.assertEqual(beyond_pin["later"]["status"], "COVERAGE_GAP")
                        self.assertEqual(beyond_pin["later"]["proofs"], [])
                        reversed_cuts = await tool_result(client, earlier_known_cut=20, later_known_cut=14)
                        self.assertEqual(reversed_cuts["status"], "INVALID_KNOWLEDGE_CUTS")
                self.assertEqual(path.read_bytes(), image)
        asyncio.run(asyncio.wait_for(scenario(), timeout=20))

    def test_opt_in_and_pins_cannot_be_relaxed_by_the_client(self):
        async def scenario():
            with tempfile.TemporaryDirectory() as tmp:
                async with stdio_client(params(Path(tmp), {})) as streams:
                    async with ClientSession(*streams) as client:
                        await client.initialize()
                        self.assertNotIn(TOOL, [t.name for t in (await client.list_tools()).tools])

                path = Path(tmp) / "scope.sqlite"
                _, _, config = enroll_fixture(path)
                config[ENV + "EXPORT_SHA256"] = "0" * 64
                async with stdio_client(params(Path(tmp), config)) as streams:
                    async with ClientSession(*streams) as client:
                        await client.initialize()
                        result = await tool_result(client)
                        self.assertEqual(result["status"], "COMPARISON_UNAVAILABLE")
                        for cut in ("earlier", "later"):
                            self.assertEqual(result[cut]["status"], "SNAPSHOT_DIGEST_MISMATCH")
                            self.assertEqual(result[cut]["proofs"], [])
        asyncio.run(asyncio.wait_for(scenario(), timeout=20))


if __name__ == "__main__":
    unittest.main()
