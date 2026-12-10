"""Exact paired historical inspection through the genuine local MCP stdio entry point."""

import asyncio
from contextlib import closing
import hashlib
import json
from pathlib import Path
import sys
import tempfile
import unittest

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from orderguard_memory import current_evidence as current
from orderguard_memory.evidence_bundle import CATALOG
from orderguard_memory.evidence_comparison import ENV
from orderguard_memory.store import Memory

ROOT = Path(__file__).resolve().parents[3]
SCOPE, STREAM = "fictional/archive/conflict-north", "fictional/writer/north"
T = "2042-01-01T00:00:00Z"
TOOL = "inspect_historical_memory_conflict"
KEY = "stored_count"
REQ = {"claim_key": KEY, "valid_at": 19, "known_cut": 4}
CAT = "historical-catalog"


def sha(data):
    return hashlib.sha256(data).hexdigest()


class Fixture:
    def __init__(self, root, fault=None):
        self.root = root
        self.export = root / "closed.sqlite"
        self.raw = {}
        self.fault = fault
        mem = Memory(self.export)
        with closing(mem.db):
            def revision(key, name, known, quote, *, previous=None, interval=(5, 20), deps=()):
                sid = key + "/" + name
                text = f"{quote}\n候选：{quote}\n"
                raw = text.encode("utf-8")
                start = raw.rindex(quote.encode("utf-8"))
                end = start + len(quote.encode("utf-8"))
                if name == "a_revised" and fault == "bad_span":
                    start = raw.index("候".encode("utf-8")) + 1
                scope = "fictional/other-book" if name == "a_revised" and fault == "foreign_source" else SCOPE
                if not (name == "a_revised" and fault == "missing_source"):
                    mem.add(sid,T,"memory-evidence-source-v1",scope,key,text)
                self.raw[sid] = raw
                return {"key":key,"revision":name,"known_from":known,"previous":previous,
                        "valid_from":interval[0],"valid_until":interval[1],
                        "deps":[{"key":k,"revision":v} for k,v in deps],
                        "pointer":{"source_id":sid,"source_sha256":sha(raw),"start":start,"end":end,
                                   "span_sha256":sha(raw[start:end])}}
            proof_deps = [("admissible_context","d1")]
            context_deps = []
            if fault == "missing_dep":
                proof_deps.append(("not_in_export","no"))
            if fault == "cycle":
                context_deps.append((KEY,"a_revised"))
            rivals = [
                revision(KEY,"older",1,"原值 9"),
                revision(KEY,"z_regular",2,"旧值 8",previous="older"),
                revision("admissible_context","d1",2,"背景材料: not for display",deps=context_deps),
            ]
            if fault == "budget":
                for n in range(8):
                    dep = f"payload-{n}"
                    proof_deps.append((dep,"v1"))
                    rivals.append(revision(dep,"v1",3,"x"*4096))
            rivals += [
                revision(KEY,"a_revised",4,"更正 7",previous="z_regular" if fault == "nonconflict" else "older",
                         deps=proof_deps),
                revision("unrelated","another_book_style",7,"无关 11"),
                revision(KEY,"future_interval",9,"预定 6",interval=(30,40)),
            ]
            if fault == "many":
                rivals.append(revision(KEY,"third_eligible",4,"又一个候选 6",previous="older"))
            if fault == "bad_lineage":
                rivals[0]["previous"] = "a_revised"
            if fault == "malformed":
                rivals[-3]["deps"] = {"not": "a list"}
            doc = json.dumps({"schema":CATALOG,"scope":SCOPE,"through_cut":12,"revisions":rivals},ensure_ascii=False)
            mem.add(CAT,T,"memory-evidence-catalog-v1",SCOPE,"enrollment",doc)
            assert mem.verify()
        self.image = self.export.read_bytes()
        self.scope = SCOPE if fault != "wrong_scope" else "fictional/wrong-enrollment"
        self.catalog_hash = sha(doc.encode())

    def config(self, *, opt=True, with_current=False):
        env = {"PYTHONPATH":str(ROOT/"python"),"HOME":str(self.root),"ORDERGUARD_HOME":str(self.root),
               "OG_LLM":"replay","ORDERGUARD_RECEIVER_URL":"",
               ENV+"SCOPE":self.scope,ENV+"EXPORT":str(self.export),ENV+"CATALOG_ID":CAT,
               ENV+"EXPORT_SHA256": "0"*64 if self.fault == "snapshot_pin" else sha(self.image),
               ENV+"CATALOG_SHA256":"0"*64 if self.fault == "catalog_pin" else self.catalog_hash}
        if opt:
            env[ENV+"CONFLICT_INSPECTION"] = "1"
        if with_current:
            writer = self.root / "writer.sqlite"
            mem = Memory(writer)
            with closing(mem.db):
                mem.add(current.HEADER_ID,T,current.HEADER_KIND,SCOPE,"enrollment",
                        json.dumps({"scope":SCOPE,"stream":STREAM}))
                for n in range(2,13):
                    mem.add(f"writer-tick/{n}",T,"synthetic-source-tick",SCOPE,"fixture",str(n))
                n, head = mem.db.execute("SELECT n,hash FROM log ORDER BY n DESC LIMIT 1").fetchone()
            publish = self.root / "active.json"
            publish.write_text(json.dumps({"schema":current.PUBLICATION_SCHEMA,"scope":SCOPE,"stream":STREAM,
                              "through":n,"source_head":head,"export":self.export.name,
                              "export_sha256":sha(self.image),"catalog_id":CAT,"catalog_sha256":self.catalog_hash}))
            env.update({ENV+"WRITER_DB":str(writer),ENV+"WRITER_STREAM":STREAM,ENV+"PUBLICATION":str(publish)})
        return env

    def unchanged(self):
        return self.export.read_bytes() == self.image and not any(
            Path(str(self.export)+suffix).exists() for suffix in ("-wal","-shm","-journal"))


def params(env):
    return StdioServerParameters(command=sys.executable,args=["-B","-m","orderguard_mcp"],cwd=str(ROOT),env=env)


async def call(client, tool, args):
    reply = await client.call_tool(tool,args)
    assert not reply.isError
    body = reply.structuredContent
    assert body == json.loads(reply.content[0].text)
    return body


class HistoricalConflictMCP(unittest.TestCase):
    def check_gap(self, result, status):
        self.assertEqual(result["status"],status)
        self.assertEqual(result["candidate_spans"],[])
        self.assertEqual(set(result),{"schema","status","candidate_spans","winner","authorizes_action",
                                     "operative_evidence","currentness_established","dependency_closure_delivered",
                                     "data_notice","scope","claim_key","valid_at","known_cut"})
        self.assertIs(result["winner"],None)
        for k in ("authorizes_action","operative_evidence","currentness_established","dependency_closure_delivered"):
            self.assertIs(result[k],False)

    def test_exact_two_spans_historical_only_and_normal_reads_unchanged(self):
        async def scenario():
            with tempfile.TemporaryDirectory() as tmp:
                f = Fixture(Path(tmp))
                async with stdio_client(params(f.config(with_current=True))) as streams:
                    async with ClientSession(*streams) as client:
                        await client.initialize()
                        selected = next(t for t in (await client.list_tools()).tools if t.name == TOOL)
                        self.assertTrue(selected.annotations.readOnlyHint)
                        self.assertEqual(set(selected.inputSchema["properties"]),set(REQ))
                        denied = await client.call_tool(TOOL,{**REQ,"scope":"fictional/other-book"})
                        self.assertTrue(denied.isError)
                        resolved = await call(client,TOOL,REQ)
                        self.assertEqual(resolved["status"],"HISTORICAL_CONFLICT_INSPECTED")
                        self.assertIsNone(resolved["winner"])
                        for k in ("authorizes_action","operative_evidence","currentness_established","dependency_closure_delivered"):
                            self.assertIs(resolved[k],False)
                        self.assertEqual(resolved["snapshot_sha256"],sha(f.image))
                        self.assertEqual(resolved["catalog_sha256"],f.catalog_hash)
                        self.assertEqual([p["revision"] for p in resolved["candidate_spans"]],["a_revised","z_regular"])
                        for candidate, quote in zip(resolved["candidate_spans"],("更正 7","旧值 8"),strict=True):
                            raw = f.raw[candidate["source_id"]]
                            span = quote.encode("utf-8")
                            self.assertEqual(candidate["quote"],quote)
                            self.assertEqual((candidate["start"],candidate["end"]),
                                             (raw.rindex(span),len(raw)-1))
                            self.assertGreater(candidate["start"],raw.find(span))
                            self.assertEqual(raw[candidate["start"]:candidate["end"]],span)
                            self.assertEqual((candidate["source_sha256"],candidate["span_sha256"]),(sha(raw),sha(span)))
                            self.assertNotIn("dependencies",candidate)
                        self.assertNotIn("背景材料",json.dumps(resolved,ensure_ascii=False))
                        for changes,state in [
                            ({"known_cut":0},"NOT_YET_KNOWN"),({"known_cut":2},"NO_CONFLICT_AT_CUT"),
                            ({"known_cut":13},"COVERAGE_GAP"),({"valid_at":20},"OUTSIDE_VALIDITY"),
                            ({"valid_at":4},"OUTSIDE_VALIDITY"),({"claim_key":"absent"},"MISSING_EVIDENCE"),
                            ({"claim_key":"unrelated","known_cut":7},"NO_CONFLICT_AT_CUT"),
                        ]:
                            self.check_gap(await call(client,TOOL,{**REQ,**changes}),state)
                        later = await call(client,TOOL,{**REQ,"known_cut":7})
                        self.assertEqual(later,{**resolved,"known_cut":7})
                        historical = await call(client,"compare_memory_evidence",
                                                {"claim_key":KEY,"valid_at":19,"earlier_known_cut":2,"later_known_cut":4})
                        self.assertEqual(historical["earlier"]["proofs"][0]["revision"],"z_regular")
                        self.assertEqual(historical["later"]["status"],"AMBIGUOUS_EVIDENCE")
                        self.assertEqual(historical["later"]["proofs"],[])
                        fresh = await call(client,"read_current_memory_evidence",{"claim_key":KEY,"valid_at":19})
                        self.assertEqual(fresh["status"],"AMBIGUOUS_EVIDENCE")
                        self.assertIsNone(fresh["evidence"])
                self.assertTrue(f.unchanged())
        asyncio.run(asyncio.wait_for(scenario(),timeout=20))

    def test_no_quotes_on_dependency_pin_scope_lineage_budget_or_pair_failure(self):
        async def scenario():
            for fault, expected in [
                ("missing_source","MISSING_EVIDENCE"),("missing_dep","MISSING_EVIDENCE"),
                ("foreign_source","SOURCE_BINDING_MISMATCH"),("wrong_scope","SOURCE_BINDING_MISMATCH"),
                ("snapshot_pin","SNAPSHOT_DIGEST_MISMATCH"),("catalog_pin","CATALOG_DIGEST_MISMATCH"),
                ("bad_span","PROOF_MISMATCH"),("bad_lineage","INVALID_CORRECTION_LINK"),
                ("cycle","DEPENDENCY_CYCLE"),("malformed","RESOURCE_LIMIT"),("budget","RESOURCE_LIMIT"),
                ("many","MORE_THAN_TWO_ACTIVE_HEADS"),("nonconflict","NO_CONFLICT_AT_CUT"),
            ]:
                with self.subTest(fault=fault), tempfile.TemporaryDirectory() as tmp:
                    fixture = Fixture(Path(tmp),fault)
                    async with stdio_client(params(fixture.config())) as streams:
                        async with ClientSession(*streams) as client:
                            await client.initialize()
                            self.check_gap(await call(client,TOOL,REQ),expected)
                    self.assertTrue(fixture.unchanged())
        asyncio.run(asyncio.wait_for(scenario(),timeout=35))

    def test_opt_in_required(self):
        async def scenario():
            with tempfile.TemporaryDirectory() as tmp:
                f = Fixture(Path(tmp))
                async with stdio_client(params(f.config(opt=False))) as streams:
                    async with ClientSession(*streams) as client:
                        await client.initialize()
                        self.assertNotIn(TOOL,[t.name for t in (await client.list_tools()).tools])
                self.assertTrue(f.unchanged())
        asyncio.run(asyncio.wait_for(scenario(),timeout=10))


if __name__ == "__main__":
    unittest.main()
