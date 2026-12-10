"""One barrier-ordered source-backed Memory workflow across two physical book shards."""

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

from ..memory_book_shards.registry import load_layout, make_layout, resolve
from ..memory_native_tool.server import ENROLLMENT_SCHEMA
from ..memory_publication_race import runner as race
from .process import change_and_rebind

MAIN, PEER = race.MAIN, race.PEER
ROOT, PRODUCER, EFFECTIVE = race.ROOT, race.PRODUCER, race.EFFECTIVE
need, wire, sha = race.need, race.CANONICAL, race.SHA
writer, route, frontier = race.writer, race.route, race.frontier


def fixture(work):
    preflight = work / "planned.sqlite"
    old_a = race.bootstrap(preflight, MAIN, 25, 32)
    old_b = race.bootstrap(preflight, PEER, 90, 24)
    with writer(preflight, MAIN) as svc:
        race.revise(svc)
        amended_a = frontier(svc, MAIN)
        race.rebind(svc)
        rebound_a = frontier(svc, MAIN)
    with writer(preflight, PEER) as svc:
        change_and_rebind(svc, PEER, 70)
        new_b = frontier(svc, PEER)
    approved = {MAIN: (old_a, amended_a, rebound_a), PEER: (old_b, new_b)}
    directory = work / "books"
    directory.mkdir()
    ids = {MAIN: "book-A", PEER: "book-B"}
    specs = {}
    for scope, (quantity, n) in {MAIN: (25, 32), PEER: (90, 24)}.items():
        shard = directory / scope.book
        shard.mkdir()
        db = shard / "writer.sqlite"
        need(race.bootstrap(db, scope, quantity, n) == approved[scope][0],
             "independent pre-enrollment did not match the actual book")
        request = {"schema": ENROLLMENT_SCHEMA, "scope": asdict(scope), "producer": PRODUCER,
                   "effective_tick": EFFECTIVE, "roots": [ROOT], "query": "", "byte_budget": 2048,
                   "optional_limit": 0, "publications": list(approved[scope])}
        config = shard / "enrollment.json"
        config.write_bytes(wire(request))
        (shard / "publication.json.lock").touch(exist_ok=False)
        specs[ids[scope]] = scope.book, sha(config.read_bytes())
    manifest = directory / "layout.json"
    manifest.write_bytes(wire(make_layout(directory, specs)))
    pin = sha(manifest.read_bytes())
    registry = load_layout(manifest, pin)
    bindings = {scope: resolve(registry, i) for scope, i in ids.items()}
    need(bindings[MAIN].db_path.stat().st_ino != bindings[PEER].db_path.stat().st_ino,
         "fixture did not use two physical writer files")
    return manifest, pin, ids, bindings, approved


@asynccontextmanager
async def own_child(work, op, args):
    profile, env = race.props(work, "writer")
    proc = await asyncio.create_subprocess_exec(
        "/usr/bin/sandbox-exec", "-p", profile, sys.executable, "-B", "-m",
        "research.memory_book_isolation.process", op, wire(args).decode(),
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
        env=env, cwd=race.REPO,
    )
    try:
        yield proc
    finally:
        if proc.returncode is None:
            proc.kill()
            await proc.wait()


@asynccontextmanager
async def read_books(work, manifest, pin, ids):
    profile, env = race.props(work, "reader")
    sessions = {}
    async with AsyncExitStack() as stack:
        for scope, shard in ids.items():
            params = StdioServerParameters(command="/usr/bin/sandbox-exec", cwd=race.REPO, env=env, args=[
                "-p", profile, sys.executable, "-B", "-m", "research.memory_book_shards.entrypoints",
                "mcp", "--layout", str(manifest), "--layout-sha256", pin, "--shard", shard])
            streams = await stack.enter_async_context(stdio_client(params))
            session = await stack.enter_async_context(ClientSession(*streams))
            await asyncio.wait_for(session.initialize(), 10)
            sessions[scope] = session
        yield sessions


async def launch_publication(work, spec):
    async with own_child(work, "publisher", spec) as p:
        result = await race.event(p, "publisher_result")
        await race.clean_exit(p)
    need(result["status"] == "PUBLISHED", f"expected actual durable publication: {result}")
    return result


def remember(binding):
    with writer(binding.db_path, binding.enrollment.scope) as w:
        return route(w, archive=True)


async def run(work):
    need(sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(), "macOS sandbox required")
    (work / "home").mkdir()
    manifest, pin, ids, books, approved = fixture(work)
    a, b = books[MAIN], books[PEER]
    old_a, amended_a, rebound_a = approved[MAIN]
    old_b, new_b = approved[PEER]

    def spec(scope, target, previous, pause=False):
        return {"layout": str(manifest), "layout_sha256": pin, "shard": ids[scope], "scope": asdict(scope),
                "target": target, "previous": previous, "pause": pause}

    async with asyncio.TaskGroup() as tg:
        boot_a = tg.create_task(launch_publication(work, spec(MAIN, old_a, None)))
        boot_b = tg.create_task(launch_publication(work, spec(PEER, old_b, None)))
    original_a, original_b = a.publication_path.read_bytes(), b.publication_path.read_bytes()
    need(boot_a.result()["publication_sha256"] == sha(original_a)
         and boot_b.result()["publication_sha256"] == sha(original_b), "wrong initial publisher acknowledgements")
    await race.read_only_probe(work, b.db_path)

    earlier_a, earlier_b = remember(a), remember(b)
    causal, observations = [], {}

    def resolved(labels, packet):
        return ("RESOLVED", labels, None, packet)

    lag = ("PUBLICATION_LAG", None, None, None)
    stale = ("REQUIRED_UNAVAILABLE", [], "SUPERSEDED_REQUIRED_DEPENDENCY", None)
    a_prior = resolved(["Café dispatch: ceiling 25 loads.", "Initial load review."], earlier_a)
    b_prior = resolved(["Café dispatch: ceiling 90 loads.", "Initial load review."], earlier_b)

    async def pair(sessions, stage, a_expect, b_expect):
        check = await asyncio.gather(race.read(sessions[MAIN]), race.read(sessions[PEER]))
        for scope, (raw, dto, _spent), (status, labels, reason, verified) in zip(
                (MAIN, PEER), check, (a_expect, b_expect)):
            need(dto["status"] == status, f"{stage}/{scope.book}: wrong status")
            packet = dto["packet"]
            if labels is None:
                need(packet is None, "lag returned a packet")
            else:
                need(packet["cut"]["scope"] == asdict(scope) and packet["authorizes_action"] is False
                     and [x["quote"] for x in packet["required"]] == labels
                     and packet["optional"] == [] and packet.get("reason") == reason,
                     f"{stage}/{scope.book}: wrong scoped evidence")
            if verified is not None:
                need(packet == verified, "MCP bytes differ from enrolled source snapshot")
            shape = {"wire_sha256": sha(raw), "status": status, "excerpts": labels, "reason": reason}
            if packet is not None:
                shape["committed_seq"] = packet["cut"]["committed_seq"]
            observations.setdefault(stage, {})[scope.book] = shape

    retry = spec(MAIN, amended_a, sha(original_a), pause=True)
    async with read_books(work, manifest, pin, ids) as started:
        await pair(started, "initial", a_prior, b_prior)
        with writer(a.db_path, MAIN) as w:
            race.revise(w)
            need(frontier(w, MAIN) == amended_a, "actual correction did not reach enrolled A head")
        causal += ["a_correction_committed"]
        async with own_child(work, "publisher", retry) as paused:
            before = await race.event(paused, "before_replace")
            need(before["book"] == ids[MAIN] and a.publication_path.read_bytes() == original_a,
                 "A did not reach its real pre-replace barrier")
            causal += ["a_pause_before_replace_entered"]
            await pair(started, "a_paused_b_still_old", lag, b_prior)
            async with own_child(work, "advance", spec(PEER, new_b, sha(original_b))) as independent:
                wrote = await race.event(independent, "book_committed")
                need({k: wrote[k] for k in new_b} == new_b, "B commit differed from enrolled head")
                causal += ["b_separate_typed_writer_committed"]
                b_ack = await race.event(independent, "publisher_result")
                await race.clean_exit(independent)
            current_b_pointer = b.publication_path.read_bytes()
            need(b_ack["status"] == "PUBLISHED" and b_ack["publication_sha256"] == sha(current_b_pointer)
                 and current_b_pointer != original_b and a.publication_path.read_bytes() == original_a
                 and paused.returncode is None, "B publication not completed under the unreleased A barrier")
            causal += ["b_durable_publication_acknowledged_before_a_release"]
            # A separate connection again proves that A's transaction is still
            # occupying its own writer lock after B's published ack.
            async with race.child(work, "contend", {"db": str(a.db_path)}) as contender:
                locked = await race.event(contender, "writer_lock_observed")
                await race.clean_exit(contender)
            need(locked["status"] == "SQLITE_BUSY", "A's same-file writer did not still serialize")
            causal += ["same_book_a_writer_lock_still_busy"]
            later_b = remember(b)
            b_current = resolved(["Café dispatch: ceiling 70 loads.", "Revised load review."], later_b)
            await pair(started, "b_advanced_before_a_release", lag, b_current)
            causal += ["b_corrected_mcp_read_while_a_still_lagging"]
            wrong_book = await asyncio.wait_for(started[MAIN].call_tool(
                race.TOOL_NAME, {"shard": ids[PEER]}), 10)
            need(wrong_book.isError, "A's caller selected B's current proof")
            causal += ["a_model_book_override_rejected"]
            paused.kill()
            need(await asyncio.wait_for(paused.wait(), 5) < 0, "A publisher did not lose its process")
            need(a.publication_path.read_bytes() == original_a and b.publication_path.read_bytes() == current_b_pointer,
                 "one pointer changed as collateral of A publication interruption")
            causal += ["a_publisher_killed_without_releasing_barrier"]

    async with read_books(work, manifest, pin, ids) as resumed:
        async with own_child(work, "publisher", retry) as restarted:
            await race.event(restarted, "before_replace")
            need(a.publication_path.read_bytes() == original_a, "A restart changed pointer before barrier")
            causal += ["a_reader_and_publisher_restarted_before_replace"]
            await pair(resumed, "restart_a_still_lagging", lag, b_current)
            await race.release(restarted, "replace")
            a_ack = await race.event(restarted, "publisher_result")
            await race.clean_exit(restarted)
        need(a_ack["status"] == "PUBLISHED" and a_ack["publication_sha256"] == sha(a.publication_path.read_bytes()),
             "A recovery publication did not acknowledge actual bytes")
        causal += ["a_restart_released_and_acknowledged"]
        await pair(resumed, "published_a_stale_root", stale, b_current)
        with writer(a.db_path, MAIN) as w:
            race.rebind(w)
            need(frontier(w, MAIN) == rebound_a, "actual A rebind failed to reach enrollment")
        await pair(resumed, "a_rebound_unpublished", lag, b_current)
        await launch_publication(work, spec(MAIN, rebound_a, a_ack["publication_sha256"]))
        later_a = remember(a)
        a_current = resolved(["Café dispatch: ceiling 15 loads.", "Revised load review."], later_a)
        await pair(resumed, "a_current_b_unchanged", a_current, b_current)

    cases = {MAIN: (earlier_a, later_a, earlier_b, later_b), PEER: (earlier_b, later_b, earlier_a, later_a)}
    for home, (prior, current, alien_prior, alien_current) in cases.items():
        other = PEER if home == MAIN else MAIN
        with writer(books[home].db_path, home) as w:
            for own, alien in zip((prior, current), (alien_prior, alien_current)):
                need(w.store.reopen(home, own["receipt_sha256"]) == own
                     and w.store.reopen(home, alien["receipt_sha256"]) is None
                     and w.store.reopen(other, alien["receipt_sha256"]) is None,
                     "archived current/historical receipts no longer exact or separated")
                need(w.store.capture(other, EFFECTIVE).committed_seq == 0, "foreign book present in the writer")
    final_b = observations["b_advanced_before_a_release"][PEER.book]["wire_sha256"]
    need(all(observations[name][PEER.book]["wire_sha256"] == final_b for name in observations
             if name not in ("initial", "a_paused_b_still_old"))
         and b.publication_path.read_bytes() == current_b_pointer, "B changed during A recovery")
    return {"schema": "og.memory-book-writer-isolation/v1", "synthetic_only": True, "authorizes_action": False,
            "scoped_physical_writers": 2, "reader_processes": 4, "publisher_invocations": 6,
            "actual_mcp_reads": len(observations) * 2, "rejected_mcp_book_override_calls": 1,
            "one_waiting_book_did_not_block_other_book_publication": True,
            "writer_file_writes_and_loopback_denied_for_readers": True,
            "historical_and_current_archives_exact_and_book_confined": True,
            "closed_book_a_recovery_unchanged_b_evidence": True,
            "causal_marker_order": causal, "mcp_stage_order": list(observations), "observations": observations}


def main():
    parser = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    parser.parse_args()
    with tempfile.TemporaryDirectory(prefix="og-memory-book-writer-") as d:
        print(json.dumps(asyncio.run(run(Path(d).resolve())), ensure_ascii=False, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
