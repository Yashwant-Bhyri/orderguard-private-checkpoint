"""Barrier-driven fictional publication/restart through the real read-only MCP server."""

import argparse
import asyncio
from contextlib import AsyncExitStack, asynccontextmanager
from dataclasses import asdict
import json
from pathlib import Path
import sys
import tempfile
import time

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from ..memory_native_tool.server import ENROLLMENT_SCHEMA, READ_SCHEMA, TOOL_NAME
from ..memory_source_intake.intake import Enrollment, Event, Intake, Span, routes

REPO = Path(__file__).resolve().parents[2]
PRODUCER = "fixture-dispatch-publisher"
MAIN, PEER, BACKGROUND = [routes.Scope("fictional-publication", desk, "g1")
                          for desk in ("east", "west", "background")]
EFFECTIVE = 41
ROOT = "planned-load-review"
CANONICAL = routes.raw_json
SHA = routes.sha


def need(test, reason):
    if not test:
        raise RuntimeError(reason)


def write(path, value):
    path.write_bytes(CANONICAL(value))


def writer(db, scope):
    return Intake(db, Enrollment(scope, PRODUCER))


def append(service, scope, arrival, key, kind, body, target=None, requires=()):
    raw = body.encode()
    item = Event(scope, PRODUCER, arrival, key, kind, body, Span(0, len(raw), SHA(raw)),
                 target_arrival_id=target, requires=requires)
    result = service.ingest(item)
    need(result.status == "APPLIED", f"one fictional arrival did not apply: {arrival}")


def bootstrap(db, scope, limit, n):
    with writer(db, scope) as svc:
        append(svc, scope, "note-v1", "load-ceiling", "source", f"Café dispatch: ceiling {limit} loads.")
        append(svc, scope, "review-v1", ROOT, "decision", "Initial load review.", requires=("note-v1",))
        for i in range(n):
            key = f"observation-{i:04d}"
            body = f"Fictional dispatch {scope.book} desk, archive observation {i:04d}."
            append(svc, scope, key, key, "source", body)
        return frontier(svc, scope)


def revise(svc):
    append(svc, MAIN, "note-v2", "load-ceiling", "revision", "Café dispatch: ceiling 15 loads.", target="note-v1")


def rebind(svc):
    append(svc, MAIN, "review-v2", ROOT, "decision", "Revised load review.",
           target="review-v1", requires=("note-v2",))


def frontier(svc, scope):
    cut = svc.store.capture(scope, EFFECTIVE)
    return {"committed_seq": cut.committed_seq, "head_sha256": cut.head_sha256}


def route(svc, archive=False):
    return svc.read_current(EFFECTIVE, (ROOT,), "", byte_budget=2048, optional_limit=0, archive=archive)


def setup_enrollment(work, scope, frontiers):
    path = work / f"{scope.book}.enrollment.json"
    write(path, {"schema": ENROLLMENT_SCHEMA, "scope": asdict(scope), "producer": PRODUCER,
                 "effective_tick": EFFECTIVE, "roots": [ROOT], "query": "", "byte_budget": 2048,
                 "optional_limit": 0, "publications": frontiers})
    return path, SHA(path.read_bytes()), work / f"{scope.book}.publication.json"


def props(work, role):
    # The workers get a person-independent home and no inherited credentials.
    path = work / "home"
    env = {"HOME": str(path), "PATH": "/usr/bin:/bin", "TMPDIR": str(work),
           "PYTHONPATH": str(REPO), "PYTHONDONTWRITEBYTECODE": "1"}
    boundary = "(deny file-write*)" if role == "reader" else (
        "(deny file-write*)(allow file-write* (subpath " + json.dumps(str(work)) + "))"
    )
    return f"(version 1)(allow default)(deny network*){boundary}", env


@asynccontextmanager
async def child(work, operation, config):
    profile, env = props(work, "writer")
    proc = await asyncio.create_subprocess_exec(
        "/usr/bin/sandbox-exec", "-p", profile, sys.executable, "-B", "-m",
        "research.memory_publication_race.process", operation,
        json.dumps(config, ensure_ascii=True, separators=(",", ":")),
        stdin=asyncio.subprocess.PIPE, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
        env=env, cwd=REPO,
    )
    try:
        yield proc
    finally:
        if proc.returncode is None:
            proc.kill()
            await proc.wait()


async def event(proc, kind):
    raw = await asyncio.wait_for(proc.stdout.readline(), 10)
    if not raw:
        error = await asyncio.wait_for(proc.stderr.read(), 3)
        raise RuntimeError(f"publisher/fixture process stopped before {kind}: {error.decode(errors='replace')[:600]}")
    data = json.loads(raw)
    need(data.get("event") == kind, f"wrong process event: {data}")
    return data


async def release(proc, text):
    proc.stdin.write((text + "\n").encode())
    await proc.stdin.drain()


async def clean_exit(proc):
    need(await asyncio.wait_for(proc.wait(), 10) == 0, "child did not exit cleanly")


async def read_only_probe(work, path):
    profile, env = props(work, "reader")
    p = await asyncio.create_subprocess_exec("/usr/bin/sandbox-exec", "-p", profile, sys.executable,
          "-I", "-S", "-B", "-c",
          "import errno,os,socket,sys;s=socket.socket();assert s.connect_ex(('127.0.0.1',9))==errno.EPERM;\n"
          "try: fd=os.open(sys.argv[1],os.O_WRONLY)\n"
          "except PermissionError: print('KERNEL-DENIED')\n"
          "else: os.close(fd);sys.exit(4)", str(path), cwd=REPO, env=env,
          stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    out, _ = await asyncio.wait_for(p.communicate(), 10)
    need(p.returncode == 0 and out == b"KERNEL-DENIED\n", "kernel did not deny write/loopback")


@asynccontextmanager
async def readers(work, db, enrollments):
    cfg, env = props(work, "reader")
    sessions = {}
    async with AsyncExitStack() as stack:
        for scope, (enroll_path, enroll_sha, pub_path) in enrollments.items():
            params = StdioServerParameters(command="/usr/bin/sandbox-exec", cwd=REPO, env=env, args=[
                "-p", cfg, sys.executable, "-B", "-m", "research.memory_native_tool.server",
                "--db", str(db), "--enrollment", str(enroll_path), "--enrollment-sha256", enroll_sha,
                "--publication", str(pub_path)])
            streams = await stack.enter_async_context(stdio_client(params))
            session = await stack.enter_async_context(ClientSession(*streams))
            await asyncio.wait_for(session.initialize(), 10)
            sessions[scope] = session
        yield sessions


def publish_config(db, enrollment, target, previous, *, pause=False):
    file, sha, output = enrollment
    return {"db": str(db), "enrollment": str(file), "enrollment_sha256": sha,
            "publication": str(output), "target": target, "previous": previous,
            "pause": pause, "initialize": previous is None}


async def publication(work, spec):
    async with child(work, "publish", spec) as p:
        result = await event(p, "publisher_result")
        await clean_exit(p)
    need(result["status"] == "PUBLISHED", f"publisher did not commit: {result}")
    return result


async def read(session):
    started = time.monotonic_ns()
    result = await asyncio.wait_for(session.call_tool(TOOL_NAME, {}), 10)
    spent = time.monotonic_ns() - started
    need(not result.isError and len(result.content) == 1 and result.content[0].type == "text"
         and result.structuredContent is None, "actual MCP returned noncanonical content framing")
    raw = result.content[0].text.encode()
    value = json.loads(raw)
    need(raw == CANONICAL(value) and set(value) == {"packet", "schema", "status", "authorizes_action"}
         and value["schema"] == READ_SCHEMA and value["authorizes_action"] is False, "invalid tool envelope")
    return raw, value, spent


async def run(work):
    need(sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(), "macOS kernel sandbox required")
    (work / "home").mkdir()
    planned, db = work / "planned.sqlite", work / "writer.sqlite"
    # Independent planned heads fixed before any actual publisher process exists.
    old_main = bootstrap(planned, MAIN, 25, 320)
    old_peer = bootstrap(planned, PEER, 90, 160)
    with writer(planned, MAIN) as svc:
        revise(svc)
        changed = frontier(svc, MAIN)
        rebind(svc)
        renewed = frontier(svc, MAIN)
    enrollments = {MAIN: setup_enrollment(work, MAIN, [old_main, changed, renewed]),
                   PEER: setup_enrollment(work, PEER, [old_peer])}
    main_pub, peer_pub = enrollments[MAIN][2], enrollments[PEER][2]
    n_native = n_publish = 0
    stages, timings = {}, {}
    oldest_pending_ns = None
    need(bootstrap(db, MAIN, 25, 320) == old_main and bootstrap(db, PEER, 90, 160) == old_peer,
         "actual and pre-enrolled initial writer heads differ")
    async with asyncio.TaskGroup() as group:
        a = group.create_task(publication(work, publish_config(db, enrollments[MAIN], old_main, None)))
        b = group.create_task(publication(work, publish_config(db, enrollments[PEER], old_peer, None)))
    n_publish += 2
    original_pub = main_pub.read_bytes()
    peer_pub_bytes = peer_pub.read_bytes()
    need(a.result()["publication_sha256"] == SHA(original_pub) and
         b.result()["publication_sha256"] == SHA(peer_pub_bytes), "initial acknowledgement did not pin live bytes")
    await read_only_probe(work, db)
    with writer(db, MAIN) as svc:
        original = route(svc, archive=True)
    with writer(db, PEER) as svc:
        peer_packet = route(svc, archive=True)
    peer_bytes = None

    async def pair(name, sessions, status, *, labels=None, reason=None, packet=None):
        nonlocal peer_bytes
        (main_raw, main, took_main), (peer_raw, peer, took_peer) = await asyncio.gather(
            read(sessions[MAIN]), read(sessions[PEER]))
        need(peer["status"] == "RESOLVED" and peer["packet"] == peer_packet and
             [p["quote"] for p in peer["packet"]["required"]] == [
                 "Café dispatch: ceiling 90 loads.", "Initial load review."],
             "unrelated scope lost its positive exact evidence")
        if peer_bytes is None:
            peer_bytes = peer_raw
        need(peer_raw == peer_bytes and peer_pub.read_bytes() == peer_pub_bytes, "unrelated published bytes changed")
        need(main["status"] == status, f"wrong target status {name}")
        if packet is not None:
            need(main["packet"] == packet, f"target proof differs from the source-owned snapshot: {name}")
        found = main["packet"]
        if labels is None:
            need(found is None, "lag target produced a nested packet")
        else:
            need(found is not None and [r["quote"] for r in found["required"]] == labels
                 and found["optional"] == [] and found.get("reason") == reason
                 and found["cut"]["scope"] == asdict(MAIN), f"incorrect evidence closure {name}")
        stages[name] = {
            "target_status": status, "target_wire_sha256": SHA(main_raw), "target_wire_bytes": len(main_raw),
            "target_excerpts": [r["quote"] for r in found["required"]] if found is not None else None,
            "target_reason": reason, "unrelated_resolved_at_exact_original_bytes": True,
            "unrelated_wire_sha256": SHA(peer_raw),
        }
        if found is not None:
            stages[name]["target_known_cut"] = found["cut"]["committed_seq"]
        timings[name] = {"target_mcp_ms": round(took_main / 1000000, 3), "unrelated_mcp_ms": round(took_peer / 1000000, 3)}
        if oldest_pending_ns is not None:
            timings[name]["elapsed_since_target_commit_ms"] = round((time.monotonic_ns() - oldest_pending_ns) / 1000000, 3)

    spec = publish_config(db, enrollments[MAIN], changed, SHA(original_pub), pause=True)
    async with readers(work, db, enrollments) as first:
        n_native += 2
        await pair("prior", first, "RESOLVED", labels=[
            "Café dispatch: ceiling 25 loads.", "Initial load review."], packet=original)
        with writer(db, MAIN) as svc:
            revise(svc)
            oldest_pending_ns = time.monotonic_ns()
            need(frontier(svc, MAIN) == changed, "actual correction head differs from the enrollment")
        async with child(work, "publish", spec) as paused:
            n_publish += 1
            await event(paused, "before_replace")
            need(main_pub.read_bytes() == original_pub, "new pointer escaped before the barrier")
            async with child(work, "contend", {"db": str(db)}) as contender:
                pair_task = asyncio.create_task(pair("paused_before_replace", first, "PUBLICATION_LAG"))
                locked = await event(contender, "writer_lock_observed")
                await clean_exit(contender)
                await pair_task
            need(locked["status"] == "SQLITE_BUSY", "the pending publisher was not holding its writer lock")
            paused.kill()
            need(await asyncio.wait_for(paused.wait(), 5) < 0, "publisher did not lose its process")
            need(main_pub.read_bytes() == original_pub, "pointer advanced despite loss before replace")

    # Reopen both independent readers. A bounded third-scope writer grows this
    # same database after the first publisher's transaction has been released.
    async with readers(work, db, enrollments) as restarted:
        n_native += 2
        async with child(work, "grow", {"db": str(db), "scope": asdict(BACKGROUND), "producer": PRODUCER,
                                        "batches": 3, "batch_size": 32, "effective": EFFECTIVE}) as grow:
            for step in range(1, 4):
                await release(grow, "grow")
                checkpoint = await event(grow, "growth_committed")
                need(checkpoint["batch"] == step and checkpoint["committed_seq"] == step * 32, "wrong growth count")
                await pair(f"restarted_reader_background_{step * 32}", restarted, "PUBLICATION_LAG")
            await clean_exit(grow)
        async with child(work, "publish", spec) as retry:
            n_publish += 1
            await event(retry, "before_replace")
            need(main_pub.read_bytes() == original_pub, "restart rewrote the live pointer before release")
            await pair("restarted_publisher_waiting", restarted, "PUBLICATION_LAG")
            await release(retry, "replace")
            confirmed = await event(retry, "publisher_result")
            await clean_exit(retry)
        ack_latency = round((time.monotonic_ns() - oldest_pending_ns) / 1000000, 3)
        oldest_pending_ns = None
        published = main_pub.read_bytes()
        need(confirmed["status"] == "PUBLISHED" and confirmed["publication_sha256"] == SHA(published)
             and published != original_pub, "real published pointer was not acknowledged")
        await pair("published_but_unbound", restarted, "REQUIRED_UNAVAILABLE",
                   labels=[], reason="SUPERSEDED_REQUIRED_DEPENDENCY")
        with writer(db, MAIN) as svc:
            rebind(svc)
            oldest_pending_ns = time.monotonic_ns()
            need(frontier(svc, MAIN) == renewed, "actual rebind differs from enrollment")
        await pair("rebound_unpublished", restarted, "PUBLICATION_LAG")
        result = await publication(work, publish_config(db, enrollments[MAIN], renewed, SHA(published)))
        n_publish += 1
        rebound_latency = round((time.monotonic_ns() - oldest_pending_ns) / 1000000, 3)
        oldest_pending_ns = None
        need(result["publication_sha256"] == SHA(main_pub.read_bytes()), "rebind acknowledgement did not match pointer")
        with writer(db, MAIN) as svc:
            corrected = route(svc, archive=True)
        await pair("corrected", restarted, "RESOLVED", labels=[
            "Café dispatch: ceiling 15 loads.", "Revised load review."], packet=corrected)

    with writer(db, MAIN) as svc:
        need(CANONICAL(svc.store.reopen(MAIN, original["receipt_sha256"])) == CANONICAL(original)
             and CANONICAL(svc.store.reopen(MAIN, corrected["receipt_sha256"])) == CANONICAL(corrected)
             and svc.store.reopen(PEER, original["receipt_sha256"]) is None, "historic receipt or scope drifted")
        final = {scope.book: frontier(svc, scope)["committed_seq"] for scope in enrollments}
        final[BACKGROUND.book] = frontier(svc, BACKGROUND)["committed_seq"]
    need(final == {"east": 324, "west": 162, "background": 96}, "wrong final writer counts")
    return ({"schema": "og.memory-publication-process-journey/v1", "synthetic_only": True,
             "authorizes_action": False, "mcp_reader_processes": n_native, "publisher_processes": n_publish,
             "fresh_mcp_calls": len(stages) * 2, "reader_scope_count": 2, "same_sqlite_contention_observed": True,
             "original_pointer_exact_after_publisher_killed": True,
             "archives_exact_and_scope_bound": True, "kernel_denied_reader_write_and_loopback": True,
             "background_batch_commits": [32, 64, 96], "final_committed_seq": final,
             "stage_order": list(stages), "stages": stages},
            {"scope": "one local run, per-call observations and wall time from fixture writer commit to pointer ACK",
             "status": "not SLO, native throughput, or durable queue telemetry",
             "correction_commit_to_ack_ms": ack_latency, "rebound_commit_to_ack_ms": rebound_latency,
             "observations": timings})


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--timing", action="store_true", help="report non-reproducible wall-clock measurements on stderr")
    args = p.parse_args()
    with tempfile.TemporaryDirectory(prefix="og-mcp-publication-race-") as td:
        report, timing = asyncio.run(run(Path(td).resolve()))
    print(json.dumps(report, sort_keys=True, indent=2, ensure_ascii=False))
    if args.timing:
        print(json.dumps(timing, sort_keys=True), file=sys.stderr)


if __name__ == "__main__":
    main()
