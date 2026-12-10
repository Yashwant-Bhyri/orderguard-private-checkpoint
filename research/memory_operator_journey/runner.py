"""One disposable operator journey through the actual local Memory commands."""

import argparse
import asyncio
from contextlib import AsyncExitStack, asynccontextmanager
from dataclasses import asdict
import json
from pathlib import Path
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from ..memory_native_tool.server import ENROLLMENT_SCHEMA
from ..memory_publication_race import runner as race

MAIN, PEER = race.MAIN, race.PEER
EFFECTIVE, ROOT, PRODUCER = race.EFFECTIVE, race.ROOT, race.PRODUCER
need, wire, sha = race.need, race.CANONICAL, race.SHA
CLI = "research.memory_operator.cli"


def fixture(work):
    # Expected writer versions are predeclared by a throwaway authoring copy.
    planned = work / "planned.sqlite"
    old_a = race.bootstrap(planned, MAIN, 25, 12)
    old_b = race.bootstrap(planned, PEER, 90, 8)
    with race.writer(planned, MAIN) as w:
        race.revise(w)
        amended = race.frontier(w, MAIN)
        race.rebind(w)
        rebound = race.frontier(w, MAIN)
    bounds = {MAIN: (old_a, amended, rebound), PEER: (old_b,)}

    root = work / "operator"
    root.mkdir()
    ids = {MAIN: "east-route", PEER: "west-route"}
    book_args, paths = [], {}
    for scope, (quantity, count) in {MAIN: (25, 12), PEER: (90, 8)}.items():
        folder = root / scope.book
        folder.mkdir()
        db = folder / "writer.sqlite"
        need(race.bootstrap(db, scope, quantity, count) == bounds[scope][0], "writer differs from planned frontier")
        config = folder / "enrollment.json"
        config.write_bytes(wire({"schema": ENROLLMENT_SCHEMA, "scope": asdict(scope), "producer": PRODUCER,
                                 "effective_tick": EFFECTIVE, "roots": [ROOT], "query": "", "byte_budget": 2048,
                                 "optional_limit": 0, "publications": list(bounds[scope])}))
        book_args += ["--book", f"{ids[scope]}:{scope.book}:{sha(config.read_bytes())}"]
        paths[scope] = (db, folder / "publication.json")
        need(not (folder / "publication.json.lock").exists(), "lock must be created at operator setup")
    return root / "layout.json", ids, bounds, book_args, paths


def invocation(work, command, params, write=False):
    profile, env = race.props(work, "writer" if write else "reader")
    return ["/usr/bin/sandbox-exec", "-p", profile, sys.executable, "-B", "-m", CLI, command, *params], env


async def command(work, subcommand, params, write=False):
    args, env = invocation(work, subcommand, params, write)
    proc = await asyncio.create_subprocess_exec(*args, cwd=race.REPO, env=env,
        stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    try:
        out, err = await asyncio.wait_for(proc.communicate(), 12)
        return proc.returncode, out, err
    finally:
        if proc.returncode is None:
            proc.kill()
            await proc.wait()


async def ok(work, name, params, status, write=False):
    rc, result, _ = await command(work, name, params, write)
    if rc != 0:
        raise RuntimeError(f"operator {name} returned {rc}")
    value = json.loads(result)
    need(value["status"] == status, f"operator {name} returned wrong status: {value['status']}")
    return value


@asynccontextmanager
async def start_books(work, selected):
    sessions = {}
    async with AsyncExitStack() as stack:
        for scope, params in selected.items():
            args, env = invocation(work, "mcp", params)
            sdk = StdioServerParameters(command=args[0], args=args[1:], cwd=race.REPO, env=env)
            streams = await stack.enter_async_context(stdio_client(sdk))
            session = await stack.enter_async_context(ClientSession(*streams))
            await asyncio.wait_for(session.initialize(), 10)
            sessions[scope] = session
        yield sessions


def remember(db, scope):
    with race.writer(db, scope) as service:
        return race.route(service, archive=True)


async def run(work):
    need(sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(), "macOS sandbox required")
    (work / "home").mkdir()
    manifest, ids, bounds, book_args, paths = fixture(work)
    allowed = ["--layout", str(manifest)]
    setup_writer_bytes = {p: sha(p.read_bytes()) for db, _ in paths.values()
                          for p in (db, db.parent / "enrollment.json")}
    prep = await ok(work, "prepare", allowed + book_args, "PREPARED", write=True)
    pin = prep["layout_sha256"]
    need(pin == sha(manifest.read_bytes()), "operator prepare did not report the actual manifest pin")
    for db, pub in paths.values():
        need((db.parent / "publication.json.lock").is_file() and not pub.exists(),
             "prepare did not create only the required stable lock")
    need(all(sha(path.read_bytes()) == digest for path, digest in setup_writer_bytes.items()),
         "operator preparation wrote to an existing source or enrollment")
    okay = allowed + ["--layout-sha256", pin]
    selected = {scope: okay + ["--shard", route_id] for scope, route_id in ids.items()}
    verified = await ok(work, "verify", okay, "VERIFIED")

    # Actually launch the supported command with a wrong independent pin.
    # With stdin closed a buggy server might exit normally; that still fails here.
    invalid = allowed + ["--layout-sha256", "0" * 64, "--shard", ids[MAIN]]
    unavailable_rc, unavailable_stdout, _ = await command(work, "mcp", invalid)
    need(unavailable_rc == 2 and not unavailable_stdout, "wrong layout pin did not refuse MCP startup")

    health_observations = {}

    async def health(label, scope, status, committed, published):
        rc, raw, err = await command(work, "health", selected[scope])
        need(raw, "operator health is not machine-readable")
        value = json.loads(raw)
        need(value["status"] == status and value["committed_seq"] == committed
             and value["published_seq"] == published and rc == (0 if status == "PUBLICATION_ALIGNED" else 3),
             f"wrong health for {label}")
        need("packet" not in value and b"ceiling" not in raw and b"load review" not in raw,
             "metadata-only health exposed source evidence")
        health_observations[label] = {"status": status, "committed_seq": committed,
                                      "published_seq": published, "exit": rc,
                                      "diagnostic_stderr": bool(err)}

    async def publish(scope, target, previous=None):
        flags = ["--sequence", str(target["committed_seq"]), "--head-sha256", target["head_sha256"]]
        flags += ["--initialize"] if previous is None else ["--previous-sha256", previous]
        result = await ok(work, "publish", selected[scope] + flags, "PUBLISHED", write=True)
        live = sha(paths[scope][1].read_bytes())
        need(result["publication_sha256"] == live, "operator publish acknowledgement did not bind disk bytes")
        return live

    original_a, amended_a, rebound_a = bounds[MAIN]
    original_b = bounds[PEER][0]
    await health("configured_no_publication", MAIN, "PUBLICATION_UNAVAILABLE", original_a["committed_seq"], None)
    async with asyncio.TaskGroup() as tg:
        first_a = tg.create_task(publish(MAIN, original_a))
        first_b = tg.create_task(publish(PEER, original_b))
    await health("initial_aligned", MAIN, "PUBLICATION_ALIGNED",
                 original_a["committed_seq"], original_a["committed_seq"])
    db_a, db_b = paths[MAIN][0], paths[PEER][0]
    earlier = {MAIN: remember(db_a, MAIN), PEER: remember(db_b, PEER)}
    a_prior = ("RESOLVED", ["Café dispatch: ceiling 25 loads.", "Initial load review."], None, earlier[MAIN])
    lag = ("PUBLICATION_LAG", None, None, None)
    stale = ("REQUIRED_UNAVAILABLE", [], "SUPERSEDED_REQUIRED_DEPENDENCY", None)
    observations = {}
    b_wire = None

    async def read(stage, sessions, a_expect):
        nonlocal b_wire
        both = await asyncio.gather(race.read(sessions[MAIN]), race.read(sessions[PEER]))
        b_prior = ("RESOLVED", ["Café dispatch: ceiling 90 loads.", "Initial load review."], None, earlier[PEER])
        for scope, (raw, outer, _spent), (status, expected_quotes, reason, expected_packet) in zip(
                 (MAIN, PEER), both, (a_expect, b_prior)):
            need(outer["status"] == status, f"{stage}/{scope.book}: wrong actual MCP result")
            packet = outer["packet"]
            if expected_quotes is None:
                need(packet is None, "unpublished book exposed a packet")
            else:
                need(packet["cut"]["scope"] == asdict(scope) and packet["optional"] == []
                     and packet["authorizes_action"] is False and packet.get("reason") == reason
                     and [x["quote"] for x in packet["required"]] == expected_quotes,
                     f"{stage}/{scope.book}: incorrect source proof")
            if expected_packet is not None:
                need(packet == expected_packet, "actual MCP packet does not match retained source")
            if scope == PEER:
                if b_wire is None:
                    b_wire = raw
                need(raw == b_wire and sha(paths[PEER][1].read_bytes()) == first_b.result(),
                     "unrelated book changed during A operator workflow")
            observations.setdefault(stage, {})[scope.book] = {
                "status": status, "excerpts": expected_quotes, "wire_sha256": sha(raw), "reason": reason}
            if packet is not None:
                observations[stage][scope.book]["committed_seq"] = packet["cut"]["committed_seq"]

    async with start_books(work, selected) as first:
        await read("initial_started", first, a_prior)
        with race.writer(db_a, MAIN) as w:
            race.revise(w)
            need(race.frontier(w, MAIN) == amended_a, "actual correction did not match preapproved frontier")
        await health("target_committed_not_published", MAIN, "PUBLICATION_LAG",
                     amended_a["committed_seq"], original_a["committed_seq"])
        await read("lag_before_restart", first, lag)

    async with start_books(work, selected) as second:
        await read("lag_after_real_reader_restart", second, lag)
        second_pin = await publish(MAIN, amended_a, first_a.result())
        await health("aligned_but_decision_stale", MAIN, "PUBLICATION_ALIGNED",
                     amended_a["committed_seq"], amended_a["committed_seq"])
        await read("aligned_but_no_evidence", second, stale)
        with race.writer(db_a, MAIN) as w:
            race.rebind(w)
            need(race.frontier(w, MAIN) == rebound_a, "rebound writer did not match preapproved frontier")
        await publish(MAIN, rebound_a, second_pin)
        await health("rebound_aligned", MAIN, "PUBLICATION_ALIGNED",
                     rebound_a["committed_seq"], rebound_a["committed_seq"])
        latest = remember(db_a, MAIN)
        corrected = ("RESOLVED", ["Café dispatch: ceiling 15 loads.", "Revised load review."], None, latest)
        await read("corrected_after_operator_repair", second, corrected)

    with race.writer(db_a, MAIN) as w:
        need(wire(w.store.reopen(MAIN, earlier[MAIN]["receipt_sha256"])) == wire(earlier[MAIN])
             and wire(w.store.reopen(MAIN, latest["receipt_sha256"])) == wire(latest)
             and w.store.reopen(MAIN, earlier[PEER]["receipt_sha256"]) is None,
             "original/current local archives changed or crossed book")
    return {"schema": "og.memory-operator-journey/v1", "synthetic_only": True, "authorizes_action": False,
            "prepare_reported_exact_pin_without_publication": True,
            "verify_status": verified["status"], "wrong_layout_pin_refused_stdio_startup_exit": unavailable_rc,
            "actual_operator_mcp_processes": 4, "actual_operator_mcp_calls": len(observations) * 2,
            "two_independent_books": True, "unrelated_wire_bytes_unchanged": True,
            "original_archive_exact_after_repair": True, "health": health_observations,
            "mcp_stage_order": list(observations), "observations": observations}


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.parse_args()
    with tempfile.TemporaryDirectory(prefix="og-memory-operator-use-") as d:
        print(json.dumps(asyncio.run(run(Path(d).resolve())), sort_keys=True, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
