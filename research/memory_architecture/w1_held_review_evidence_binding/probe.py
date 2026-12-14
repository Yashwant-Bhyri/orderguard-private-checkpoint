"""Synthetic host-side binding of actual held-order triage and current Memory evidence."""

import argparse
import asyncio
from contextlib import closing
import hashlib
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from orderguard_memory import current_evidence as current
from orderguard_memory.evidence_bundle import CATALOG
from orderguard_memory.store import Memory


ROOT = Path(__file__).resolve().parents[3]
ENV = "ORDERGUARD_MEMORY_EVIDENCE_"
SCOPE = "fictional/held-review/north"
OTHER_SCOPE = "fictional/held-review/south"
STREAM = "fixture/held-review-notes/v1"
CAT = "fixture/review-catalog"
SOURCE = "memory-evidence-source-v1"
STAMP = "2042-01-01T00:00:00Z"
EFFECTIVE = 5
REVIEW = "review-north-01"
LOOKALIKE = "review-south-01"
IDENTITY = ("review_id", "order_id", "action_sha256", "scope")
TRIAGE_ARGS = {
    "held_order": {"ticker": "SYN", "side": "buy", "quantity": 10, "limit_price": 5},
    "risk": {"risk": 0.62, "action": "hold", "reasons": ["Fictional held-order review fixture."]},
}
FIRST = "审计：no attachment was available; ask a human to check it."
CORRECTED = "审计：attachment arrived late; leave the owner review open."
FOREIGN = "Unrelated south fixture evidence; never deliver in the north receipt."


def need(ok, note):
    if not ok:
        raise ValueError(note)


def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def sha(raw):
    return hashlib.sha256(raw).hexdigest()


def case(review_id, order_id, scope):
    action = {"scope": scope, "order_id": order_id, "order_form": TRIAGE_ARGS["held_order"]}
    return {"review_id":review_id, "order_id":order_id, "scope":scope,
            "action_sha256":sha(wire(action)), "triage_args":TRIAGE_ARGS, "fixture_disposition":"held",
            "economic_disposition":"NOT_EVALUATED"}


def binding(record):
    return {key: record[key] for key in IDENTITY}


def key_for(record):
    return "bound-review/" + sha(wire(binding(record)))


def fixture_inputs(root):
    main = case(REVIEW, "paper-north-intent-01", SCOPE)
    other = case(LOOKALIKE, "paper-south-intent-01", OTHER_SCOPE)
    queue = root / "synthetic-held-queue.json"
    queue.write_bytes(wire({REVIEW: main, LOOKALIKE: other}))
    enrollment = root / "operator-enrollment.json"
    enrollment.write_bytes(wire({REVIEW: {**binding(main), "claim_key":key_for(main)}}))
    return queue, enrollment, sha(enrollment.read_bytes()), main, other


def connect(path):
    return closing(Memory(path).db)


def init_writer(writer):
    with connect(writer) as conn:
        Memory(db=conn).add(current.HEADER_ID, STAMP, current.HEADER_KIND, SCOPE, "enrollment",
                            wire({"scope":SCOPE, "stream":STREAM}).decode("utf-8"))


def record(writer, route, *, revision, previous, note, evidence_identity=None):
    """Fixture author only: commit one immutable source body and explicit revision link."""
    key = key_for(route)
    body = wire({"schema":"og.synthetic.review-note/v1", "binding":evidence_identity or binding(route),
                 "note":note, "authorizes_action":False}).decode("utf-8")
    sid = "fixture/review-note/" + revision
    with connect(writer) as conn:
        mem = Memory(db=conn)
        mem.add(sid, STAMP, SOURCE, SCOPE, wire({"key":key, "revision":revision, "previous":previous}).decode(), body)
        n, digest = conn.execute("SELECT n,hash FROM log WHERE id=?", (sid,)).fetchone()
        return {"source_id":sid, "scope":SCOPE, "revision":revision, "sequence":n, "native_writer_head":digest,
                "source_sha256":sha(body.encode("utf-8")), "body":body}


def publish(writer, root, generation):
    """Trusted local fixture projector; never opens a receiver or writes economic state."""
    enrolled = current.Enrollment(writer, root / "active.json", SCOPE, STREAM)
    head = enrolled.sample_writer()
    with connect(writer) as conn:
        conn.execute("PRAGMA query_only=ON")
        conn.execute("BEGIN")
        mem = Memory(db=conn)
        need(mem.verify(), "source journal invalid")
        rows = conn.execute("SELECT n,id,origin,title,body FROM log WHERE kind=? AND n<=? ORDER BY n",
                            (SOURCE, head.seq)).fetchall()
        native = conn.execute("SELECT hash FROM log WHERE n=?", (head.seq,)).fetchone()
        need(native == (head.head,), "source head no longer matches the captured frontier")
    export = root / f"evidence_{generation}.sqlite"
    with connect(export) as conn:
        mem = Memory(db=conn)
        revisions = []
        for n, sid, scope, title, body in rows:
            typed = json.loads(title)
            need(scope == SCOPE, "foreign source in the scoped fixture log")
            raw = body.encode("utf-8")
            mem.add(sid, STAMP, SOURCE, scope, typed["key"], body)
            revisions.append({**typed,"known_from":n,"valid_from":EFFECTIVE,"valid_until":EFFECTIVE+1,
                              "deps":[],"pointer":{"source_id":sid,"source_sha256":sha(raw),"start":0,
                                                   "end":len(raw),"span_sha256":sha(raw)}})
        catalog = wire({"schema":CATALOG,"scope":SCOPE,"through_cut":head.seq,"revisions":revisions})
        mem.add(CAT, STAMP, "memory-evidence-catalog-v1", SCOPE, "catalog", catalog.decode("utf-8"))
        need(mem.verify(), "publication check failed")
    with export.open("rb") as file:
        os.fsync(file.fileno())
        digest = sha(file.read())
    manifest = {"schema":current.PUBLICATION_SCHEMA, "scope":SCOPE, "stream":STREAM, "through":head.seq,
                "source_head":head.head, "export":export.name, "export_sha256":digest,
                "catalog_id":CAT, "catalog_sha256":sha(catalog)}
    pending = root / ".active.next"
    with pending.open("wb") as f:
        f.write(wire(manifest))
        f.flush()
        os.fsync(f.fileno())
    pending.replace(root / "active.json")
    fd = os.open(root, os.O_RDONLY | os.O_DIRECTORY)
    try:
        os.fsync(fd)
    finally:
        os.close(fd)
    return manifest


async def call(client, name, arguments):
    reply = await client.call_tool(name, arguments)
    need(not reply.isError and len(reply.content) == 1 and reply.content[0].type == "text",
         "actual local stdio call failed")
    data = reply.structuredContent
    need(data == json.loads(reply.content[0].text), "stdio representations disagree")
    return data


def exact_note(payload, route):
    """Treat source body as data and independently check exact scoped held-action binding."""
    proofs = payload["proofs"]
    if (len(proofs) != 1 or payload["scope"] != route["scope"]
            or payload["valid_at"] != EFFECTIVE or payload["authorizes_action"] is not False):
        return None
    proof = proofs[0]
    raw = proof["quote"].encode("utf-8")
    try:
        text = json.loads(raw)
    except (ValueError, RecursionError):
        return None
    if (not isinstance(text, dict) or set(text) != {"schema", "binding", "note", "authorizes_action"}
            or not isinstance(text["note"], str) or proof["key"] != route["claim_key"] or proof["encoding"] != "UTF-8"
            or proof["source_field"] != "body" or proof["start"] != 0 or proof["end"] != len(raw)
            or sha(raw) != proof["span_sha256"] or sha(raw) != proof["source_sha256"]
            or wire(text) != raw or text["schema"] != "og.synthetic.review-note/v1"
            or text["binding"] != binding(route) or text["authorizes_action"] is not False):
        return None
    return proof


class Desk:
    """Research composition, not a native review queue or a new MCP endpoint."""

    def __init__(self, queue, enrollment, pin):
        self.queue = queue
        raw = enrollment.read_bytes()
        need(sha(raw) == pin, "operator enrollment pin mismatch")
        self.enrolled = json.loads(raw)
        self.current_reads = []

    def host_review(self, review_id):
        held = json.loads(self.queue.read_bytes())[review_id]
        expected = case(held["review_id"], held["order_id"], held["scope"])
        need(held == expected and held["review_id"] == review_id
             and held["fixture_disposition"] == "held", "held fixture record changed")
        return held

    async def receipt(self, client, review_id):
        held = self.host_review(review_id)
        triage = await call(client, "review_held_order", held["triage_args"])
        need(triage["ok"] is True and triage["advice"]["authority"] == "advice_only"
             and triage["advice"]["available"] is False and triage["advice"]["error"] == "replay_miss",
             "the constrained offline triage fallback was not observed")
        result = {"schema":"og.synthetic.review-evidence-receipt/v1","binding":binding(held),
                  "triage_input_sha256":sha(wire(held["triage_args"])),"triage":triage,
                  "fixture_disposition":held["fixture_disposition"],"economic_disposition":held["economic_disposition"],
                  "authorizes_action":False,
                  "evidence":None,"memory_frontier":None}
        route = self.enrolled.get(review_id)
        if route is None:
            return {**result, "evidence_status":"UNBOUND_REVIEW"}
        if route != {**binding(held), "claim_key":key_for(held)}:
            return {**result, "evidence_status":"ENROLLMENT_MISMATCH"}
        self.current_reads.append(review_id)
        data = await call(client, "read_current_memory_evidence", {"claim_key":route["claim_key"],"valid_at":EFFECTIVE})
        need(data["authorizes_action"] is False and data["scope"] == route["scope"]
             and data["stream"] == STREAM, "foreign Memory enrollment")
        result["memory_frontier"] = data["sampled_writer_frontier"]
        if data["status"] != "EVIDENCE_RESOLVED":
            need(data["evidence"] is None, "unsuccessful Memory read returned a proof")
            return {**result,"evidence_status":data["status"]}
        need(data["evidence"]["known_cut"] == data["sampled_writer_frontier"]["sequence"],
             "current proof does not belong to the sampled frontier")
        proof = exact_note(data["evidence"], route)
        if proof is None:
            return {**result,"evidence_status":"SOURCE_BINDING_MISMATCH"}
        return {**result,"evidence_status":"BOUND_CURRENT_EVIDENCE","evidence":proof}


def check_receipt(result, status, source=None):
    need(result["evidence_status"] == status and result["fixture_disposition"] == "held"
         and result["economic_disposition"] == "NOT_EVALUATED"
         and result["authorizes_action"] is False, "unexpected advice receipt disposition")
    if source is None:
        need(result["evidence"] is None, "a gap leaked proof or fell back to history")
    else:
        proof = result["evidence"]
        need((proof["source_id"],proof["revision"],proof["known_from"],proof["quote"],proof["source_sha256"]) ==
             (source["source_id"],source["revision"],source["sequence"],source["body"],source["source_sha256"]),
             "unexpected admitted source bytes or revision")


async def observe(repo):
    with tempfile.TemporaryDirectory(prefix="og-held-review-evidence-") as tmp:
        root = Path(tmp)
        queue, enrollment, pin, main, other = fixture_inputs(root)
        queue_bytes = queue.read_bytes()
        desk = Desk(queue, enrollment, pin)
        writer, home = root / "writer.sqlite", root / "paper-home"
        home.mkdir()
        init_writer(writer)
        first = record(writer, main, revision="r1", previous=None, note=FIRST)
        old = publish(writer, root, 1)
        settings = {"PYTHONPATH":str(repo / "python"), "HOME":str(home), "ORDERGUARD_HOME":str(home),
                    "OG_LLM":"replay", "ORDERGUARD_RECEIVER_URL":"",
                    ENV+"SCOPE":SCOPE, ENV+"WRITER_STREAM":STREAM, ENV+"WRITER_DB":str(writer),
                    ENV+"PUBLICATION":str(root/"active.json"), ENV+"EXPORT":str(root / old["export"]),
                    ENV+"EXPORT_SHA256":old["export_sha256"], ENV+"CATALOG_ID":CAT,
                    ENV+"CATALOG_SHA256":old["catalog_sha256"]}
        params = StdioServerParameters(command=sys.executable, args=["-B","-m","orderguard_mcp"],
                                      cwd=str(root), env=settings)
        async with stdio_client(params) as streams:
            async with ClientSession(*streams) as client:
                await client.initialize()
                tools = {tool.name:tool for tool in (await client.list_tools()).tools}
                native = tools["review_held_order"]
                need(set(native.inputSchema["properties"]) == {"held_order","context","risk"}
                     and native.annotations.readOnlyHint and tools["read_current_memory_evidence"].annotations.readOnlyHint,
                     "native review contract unexpectedly changed")
                injection = await client.call_tool("review_held_order", {**TRIAGE_ARGS,"review_id":REVIEW})
                need(injection.isError, "native review accepted a client-supplied review identity")

                before = await desk.receipt(client, REVIEW)
                check_receipt(before, "BOUND_CURRENT_EVIDENCE", first)
                lookalike = await desk.receipt(client, LOOKALIKE)
                check_receipt(lookalike, "UNBOUND_REVIEW")
                need(lookalike["triage_input_sha256"] == before["triage_input_sha256"] and
                     lookalike["binding"] != before["binding"], "fixture look-alike not equivalent/distinct")

                queued = record(writer, main, revision="r2", previous="r1", note=CORRECTED)
                need(queued["sequence"] == first["sequence"] + 1 and
                     json.loads((root/"active.json").read_bytes()) == old, "fixture did not create publication lag")
                lag = await desk.receipt(client, REVIEW)
                check_receipt(lag, "PUBLICATION_LAG")
                need(lag["memory_frontier"]["sequence"] == queued["sequence"], "actual writer advance was not observed")
                need(await desk.receipt(client, LOOKALIKE) == lookalike, "look-alike receipt changed during lag")
                archive = await call(client, "compare_memory_evidence", {"claim_key":key_for(main),"valid_at":EFFECTIVE,
                                      "earlier_known_cut":1,"later_known_cut":first["sequence"]})
                past = exact_note(archive["later"], desk.enrolled[REVIEW])
                need(past == before["evidence"], "independent static historical proof changed")

                current_pub = publish(writer, root, 2)
                resumed = await desk.receipt(client, REVIEW)
                check_receipt(resumed, "BOUND_CURRENT_EVIDENCE", queued)
                need(await desk.receipt(client, LOOKALIKE) == lookalike, "look-alike receipt changed after replay")

                # Same metadata claim key with a foreign body is a valid Memory byte proof,
                # but must not become an attached review fact. Exercise the real route.
                wrong = record(writer, main, revision="r3-foreign", previous="r2", note=FOREIGN,
                               evidence_identity=binding(other))
                publish(writer, root, 3)
                offered = await call(client,"read_current_memory_evidence",{"claim_key":key_for(main),"valid_at":EFFECTIVE})
                need(offered["status"] == "EVIDENCE_RESOLVED" and
                     offered["evidence"]["proofs"][0]["quote"] == wrong["body"], "foreign control did not reach real MCP")
                rejected = await desk.receipt(client, REVIEW)
                check_receipt(rejected, "SOURCE_BINDING_MISMATCH")
        need(before["triage"] == lag["triage"] == resumed["triage"] == rejected["triage"] == lookalike["triage"],
             "evidence altered the native triage output")
        need(desk.current_reads == [REVIEW] * 4, "unenrolled look-alike queried Memory")
        need(queue.read_bytes() == queue_bytes and enrollment.read_bytes() == wire(desk.enrolled) and
             not list(home.iterdir()) and sha((root / old["export"]).read_bytes()) == old["export_sha256"],
             "review fixtures, historical evidence, or runtime home were modified")
        return {"schema":"og.synthetic.held-review-evidence-probe/v1","status":"PASS",
                "product_head":subprocess.check_output(["git","rev-parse","HEAD"],cwd=repo,text=True).strip(),
                "controls":{"queue_sha256_before_and_after":sha(queue_bytes),"enrollment_sha256":pin,
                            "native_authoritative_writes":0,"synthetic_held_queue_changed":False,
                            "current_queries_for_unbound":0,"raw_foreign_bytes_attached":False},
                "native_surface":{"properties":sorted(native.inputSchema["properties"]), "accepts_persisted_review_id":False},
                "publications":{"historical":old,"corrected":current_pub},
                "receipts":{"before":before,"lag":lag,"corrected":resumed,"unbound":lookalike,"foreign_refused":rejected},
                "archive":{"historical_only":True,"known_cut":archive["later"]["known_cut"],"proof":past},
                "limits":"Host-enrolled synthetic composition, not persisted native review identity, economics, "
                         "receiver facts, automatic approval, production integration or model judgment."}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--repo", type=Path, default=ROOT)
    parser.add_argument("--report", type=Path)
    args = parser.parse_args()
    report = wire(asyncio.run(asyncio.wait_for(observe(args.repo.resolve()), timeout=30))) + b"\n"
    if args.report:
        args.report.write_bytes(report)
    else:
        sys.stdout.buffer.write(report)


if __name__ == "__main__":
    main()
