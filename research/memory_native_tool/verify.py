"""Exercise one live MCP stdio process against a changing disposable SQLite source."""
import asyncio
from dataclasses import asdict
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client
from ..memory_source_intake.intake import Enrollment, Event, Intake, routes
from ..memory_source_intake.verify import selected
from .server import ENROLLMENT_SCHEMA, PUBLICATION_SCHEMA, READ_SCHEMA, TOOL_NAME


def need(test, reason):
    if not test:
        raise RuntimeError(reason)


def digest(data):
    return hashlib.sha256(data).hexdigest()


def write_snapshot(path, value):
    sibling = path.with_suffix(".next")
    sibling.write_bytes(routes.raw_json(value))
    sibling.replace(path)


async def run(work: Path) -> dict:
    scope = routes.Scope("fictional-native", "north", "g1")
    producer = "trusted-fixture-publisher"
    owner = Enrollment(scope, producer)

    def e(arrival, claim, kind, body, literal=None, target=None, requires=()):
        return Event(scope, producer, arrival, claim, kind, body, selected(body, literal or body),
                     target_arrival_id=target, requires=requires)

    stages = (
        (e("a", "cap", "source", "Référence 25 g; autorisée: 25 g.", "25 g."),
         e("b", "review", "decision", "Synthetic review one.", requires=("a",))),
        (e("c", "cap", "revision", "Amended: 15 g.", "15 g.", target="a"),
         e("d", "review", "decision", "Synthetic review two.", target="b", requires=("c",))),
        (e("e", "cap", "withdrawal", "The publisher withdrew the cap.", target="c"),),
    )

    def append(writer, entries):
        for event in entries:
            need(writer.ingest(event).status == "APPLIED", "producer append failed")
        cut = writer.store.capture(scope, 4)
        return {"committed_seq": cut.committed_seq, "head_sha256": cut.head_sha256}

    # Enroll the allowed frontier set before the tested tool process exists.
    with Intake(work / "expected.sqlite", owner) as preflight:
        expected = [append(preflight, entries) for entries in stages]
    cfg, publication, db = (work / n for n in ("enrollment.json", "publication.json", "writer.sqlite"))
    request = {"schema": ENROLLMENT_SCHEMA, "scope": asdict(scope), "producer": producer,
               "effective_tick": 4, "roots": ["review"], "query": "", "byte_budget": 16384,
               "optional_limit": 0, "publications": expected}
    write_snapshot(cfg, request)
    pin = digest(cfg.read_bytes())

    def publish(frontier):
        write_snapshot(publication, {"schema": PUBLICATION_SCHEMA, "enrollment_sha256": pin, **frontier})

    publish(expected[0])

    # Actual process, no external network; fixture writes allowed only to this
    # parent, never to the tool process or any of its future subprocesses.
    need(sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(), "macOS sandbox required")
    profile = f'(version 1) (allow default) (deny network*) (deny file-write* (subpath {json.dumps(str(work))}))'
    repo = Path(__file__).resolve().parents[2]
    params = StdioServerParameters(command="/usr/bin/sandbox-exec", cwd=repo, args=[
        "-p", profile, sys.executable, "-B", "-m", "research.memory_native_tool.server",
        "--db", str(db), "--enrollment", str(cfg), "--enrollment-sha256", pin,
        "--publication", str(publication),
    ])

    observations = []
    with Intake(db, owner) as writer:
        need(append(writer, stages[0]) == expected[0], "preflight and writer disagree")
        with open(work / "sandbox-probe.log", "wb") as log:
            probe = subprocess.run([params.command, "-p", profile, sys.executable, "-B", "-c",
                                    "import os,sys; f=os.open(sys.argv[1],os.O_WRONLY); os.close(f)", str(db)],
                                   stdout=log, stderr=log)
        need(probe.returncode != 0 and b"Permission" in (work / "sandbox-probe.log").read_bytes(),
             "sandbox did not deny writer-file access")

        def tree():
            return {p.name: digest(p.read_bytes()) for p in work.iterdir() if p.name.startswith("writer.sqlite")}

        async with stdio_client(params) as streams, ClientSession(*streams) as session:
            await session.initialize()
            listing = await session.list_tools()
            need(len(listing.tools) == 1 and listing.tools[0].name == TOOL_NAME
                 and listing.tools[0].inputSchema.get("properties") == {}
                 and listing.tools[0].annotations.readOnlyHint is True
                 and not (await session.list_resources()).resources, "MCP product surface widened")

            async def observe(name, status, labels=None, reason=None):
                before = tree()
                got = await session.call_tool(TOOL_NAME, {})
                need(not got.isError and len(got.content) == 1 and got.content[0].type == "text"
                     and got.structuredContent is None, "not one canonical tool text item")
                raw = got.content[0].text.encode("utf-8")
                value = json.loads(raw)
                need(raw == routes.raw_json(value) and value["schema"] == READ_SCHEMA
                     and value["authorizes_action"] is False and value["status"] == status, f"wrong {name} envelope")
                observed = value["packet"]
                observation = {"stage": name, "status": status, "text_bytes": len(raw),
                               "text_sha256": digest(raw)}
                if labels is None:
                    need(observed is None, f"{name} exposed packet")
                else:
                    reference = writer.read_current(4, ("review",), optional_limit=0)
                    need(routes.raw_json(observed) == routes.raw_json(reference)
                         and [row["quote"] for row in observed["required"]] == labels
                         and observed.get("reason") == reason and observed["authorizes_action"] is False,
                         f"{name} differs from reference")
                    if name == "prior":
                        need(observed["required"][0]["start"] == stages[0][0].span.start,
                             "first matching literal substituted for the enrolled second occurrence")
                    observation["cut"] = observed["cut"]["committed_seq"]
                    observation["spans"] = len(observed["required"])
                    if reason is not None:
                        observation["reason"] = reason
                need(before == tree(), f"{name} wrote to the source")
                observations.append(observation)

            await observe("prior", "RESOLVED", ["25 g.", "Synthetic review one."])
            forged_call = await session.call_tool(TOOL_NAME, {"committed_seq": 2, "producer": producer})
            need(forged_call.isError, "caller got to set authority")
            publish(expected[1])  # authorized by enrollment, but not in the writer yet
            await observe("ahead", "PUBLICATION_MISMATCH")
            publish(expected[0])
            need(append(writer, stages[1]) == expected[1], "corrected writer head differs from enrollment")
            await observe("lag", "PUBLICATION_LAG")
            publish({**expected[1], "head_sha256": "8" * 64})
            await observe("unenrolled", "PUBLICATION_UNAVAILABLE")
            publish(expected[1])
            await observe("corrected", "RESOLVED", ["15 g.", "Synthetic review two."])
            need(append(writer, stages[2]) == expected[2], "withdrawn writer head differs from enrollment")
            publish(expected[2])
            await observe("withdrawn", "REQUIRED_UNAVAILABLE", [], "WITHDRAWN_REQUIRED_CLAIM")
            await observe("withdrawn_repeat", "REQUIRED_UNAVAILABLE", [], "WITHDRAWN_REQUIRED_CLAIM")
            need(observations[-1]["text_sha256"] == observations[-2]["text_sha256"],
                 "exact unchanged view did not return identical bytes")

    return {"schema": "og.memory-native-tool.dev-observation/v1", "mcp_processes": 1, "tool_count": 1,
            "model_argument_override_refused": True, "network_denied_by_profile": True,
            "writer_write_probe_refused": True, "writer_bytes_unchanged_during_reads": True,
            "no_runtime_defaults_changed": True, "observations": observations}


def main():
    with tempfile.TemporaryDirectory(prefix="og-native-mcp-") as tmp:
        print(json.dumps(asyncio.run(run(Path(tmp).resolve())), indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
