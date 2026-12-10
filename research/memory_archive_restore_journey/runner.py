"""Restore a scoped historical receipt without making the old snapshot current."""

import argparse
import asyncio
from dataclasses import asdict
import json
from pathlib import Path
import shutil
import sys
import tempfile

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client

from ..memory_operator_journey import runner as operator
from ..memory_publication_race import runner as race

MAIN, PEER = race.MAIN, race.PEER
need, wire, sha = race.need, race.CANONICAL, race.SHA
ARCHIVE = "research.memory_archive_restore.cli"
NATIVE = "research.memory_native_tool.server"
PUBLISHER = "research.memory_publication.publisher"
IMAGE, MANIFEST, RECEIPT = "memory-archive.sqlite", "archive.json", "archived-receipt.json"


def sandbox(work, flags, *, write=False, isolated_from=()):
    profile, env = race.props(work, "writer" if write else "reader")
    for subtree in isolated_from:
        path = json.dumps(str(subtree))
        profile += f"(deny file-read* (subpath {path}))(deny file-write* (subpath {path}))"
    return ["/usr/bin/sandbox-exec", "-p", profile, sys.executable, "-B", *flags], env


async def process(work, flags, *, write=False, isolated_from=()):
    args, env = sandbox(work, flags, write=write, isolated_from=isolated_from)
    proc = await asyncio.create_subprocess_exec(*args, cwd=race.REPO, env=env,
        stdin=asyncio.subprocess.DEVNULL, stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE)
    try:
        out, err = await asyncio.wait_for(proc.communicate(), 15)
        return proc.returncode, out, err
    finally:
        if proc.returncode is None:
            proc.kill()
            await proc.wait()


def publish_flags(frontier, prior=None):
    return ["--sequence", str(frontier["committed_seq"]), "--head-sha256", frontier["head_sha256"],
            *(["--initialize"] if prior is None else ["--previous-sha256", prior])]


def acknowledge(path, scope, head, receipt):
    expected = {"schema": "og.memory-archive.ack/v1", "scope": asdict(scope), "producer": race.PRODUCER,
                "effective_tick": race.EFFECTIVE, **head, "receipt_sha256": receipt["receipt_sha256"]}
    raw = wire(expected)
    path.write_bytes(raw)
    return ["--ack", str(path), "--ack-sha256", sha(raw)]


def snapshot(*files):
    return {path: sha(path.read_bytes()) for path in files}


async def archive_cmd(work, action, flags, destination, status, *, isolation=()):
    rc, raw, err = await process(work, ["-m", ARCHIVE, action, *flags, "--destination", str(destination)],
                                write=True, isolated_from=isolation)
    expected = 0 if status in ("EXPORTED", "ARCHIVE_OPENED") else 2
    need(rc == expected and raw, f"{action}: expected {status}, exit {rc}: {raw[:200] or err[:200]}")
    value = json.loads(raw)
    need(value["status"] == status and value["schema"] == "og.memory-archive.operation/v1",
         f"{action}: returned {value['status']} instead of {status}")
    need(value.get("authorizes_action") is False and not value.get("authorizes_publish")
         and not value.get("authorizes_resume") and "packet" not in value and b"Caf" not in raw
         and b"Initial load review." not in raw and b"Revised load review." not in raw,
         f"{action}: metadata response contains proof or authority")
    if expected == 0:
        need(value["archive_only"] is True and value["authorizes_publish"] is False
             and value["authorizes_resume"] is False, "archive may not be mistaken for live authority")
    else:
        need(not destination.exists(), f"{action}: {status} left a destination")
    return value


async def read_archived_as_current(work, db, config, pointer):
    args, env = sandbox(work, ["-m", NATIVE, "--db", str(db), "--enrollment", str(config),
                              "--enrollment-sha256", sha(config.read_bytes()), "--publication", str(pointer)])
    params = StdioServerParameters(command=args[0], args=args[1:], cwd=race.REPO, env=env)
    async with stdio_client(params) as streams, ClientSession(*streams) as session:
        await asyncio.wait_for(session.initialize(), 10)
        _, result, _ = await race.read(session)
    need(result["status"] == "SCOPED_WRITER_UNAVAILABLE" and result["packet"] is None,
         "real native current tool issued a proof from the archive")
    return result["status"]


async def run(work):
    need(sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(), "macOS sandbox required")
    (work / "home").mkdir()
    layout, aliases, heads, book_args, endpoints = operator.fixture(work)
    layout_arg = ["--layout", str(layout)]
    setup = await operator.ok(work, "prepare", layout_arg + book_args, "PREPARED", write=True)
    enrolled = layout_arg + ["--layout-sha256", setup["layout_sha256"]]
    selected = {scope: enrolled + ["--shard", alias] for scope, alias in aliases.items()}
    db_a, pub_a = endpoints[MAIN]
    db_b, pub_b = endpoints[PEER]
    cfg_a, cfg_b = db_a.parent / "enrollment.json", db_b.parent / "enrollment.json"
    a0, _, a2 = heads[MAIN]
    (b0,) = heads[PEER]

    async def publish(scope, frontier, prev=None):
        value = await operator.ok(work, "publish", selected[scope] + publish_flags(frontier, prev),
                                  "PUBLISHED", write=True)
        need(value["publication_sha256"] == sha(endpoints[scope][1].read_bytes()),
             "publication acknowledgement mismatches storage")
        return value["publication_sha256"]

    actual_live_calls = 0

    async def current(session, expected, words):
        nonlocal actual_live_calls
        raw, result, _ = await race.read(session)
        actual_live_calls += 1
        need(result["status"] == "RESOLVED" and result["packet"] == expected
             and [p["quote"] for p in result["packet"]["required"]] == words,
             "live MCP did not deliver its exact scoped evidence")
        return raw

    first_a = await publish(MAIN, a0)
    await publish(PEER, b0)
    old_pointer = pub_a.read_bytes()
    old_a, old_b = operator.remember(db_a, MAIN), operator.remember(db_b, PEER)
    initial_words = ["Café dispatch: ceiling 25 loads.", "Initial load review."]
    peer_words = ["Café dispatch: ceiling 90 loads.", "Initial load review."]
    fixed_words = ["Café dispatch: ceiling 15 loads.", "Revised load review."]
    solitary_ack = work / "retained-host-acknowledgements"
    solitary_ack.mkdir()
    ack_a = acknowledge(solitary_ack / "east.json", MAIN, a0, old_a)
    ack_b = acknowledge(solitary_ack / "west.json", PEER, b0, old_b)
    with_snapshot = (layout, db_a, db_b, pub_a, pub_b, cfg_a, cfg_b)
    history = snapshot(*with_snapshot)
    bundle = work / "outbound"
    failures = {}

    async with operator.start_books(work, selected) as sessions:
        await current(sessions[MAIN], old_a, initial_words)
        peer_wire = await current(sessions[PEER], old_b, peer_words)
        failures["export_ack_applied_to_wrong_book"] = (await archive_cmd(
            work, "export", selected[PEER] + ack_a, work / "unexpected-east-from-west",
            "SOURCE_SCOPE_MISMATCH"))["status"]
        exported = await archive_cmd(work, "export", selected[MAIN] + ack_a, bundle, "EXPORTED")
        need(exported["receipt_sha256"] == old_a["receipt_sha256"]
             and exported["manifest_sha256"] == sha((bundle / MANIFEST).read_bytes())
             and exported["image_sha256"] == sha((bundle / IMAGE).read_bytes())
             and history == snapshot(*with_snapshot), "export changed source bytes or acknowledged wrong bundle")
        with race.writer(db_a, MAIN) as w:
            race.revise(w)
            race.rebind(w)
            need(race.frontier(w, MAIN) == a2, "live correction did not meet pre-enrolled frontier")
        await publish(MAIN, a2, first_a)
        now_a = operator.remember(db_a, MAIN)
        current_wire = await current(sessions[MAIN], now_a, fixed_words)
        failures["stale_export_after_live_rebind"] = (await archive_cmd(
            work, "export", selected[MAIN] + ack_a, work / "unexpected-stale-export",
            "SOURCE_FRONTIER_CHANGED"))["status"]

        fresh = work / "fresh-store"
        fresh.mkdir()
        transferred = fresh / "transferred"
        shutil.copytree(bundle, transferred)
        open_pins = ["--manifest-sha256", exported["manifest_sha256"], "--image-sha256", exported["image_sha256"]]
        no_live_source = (layout.parent, bundle)
        rc, raw, err = await process(
            work, ["-c", "import pathlib,sys\nfor a in sys.argv[1:]:\n"
                         " try: pathlib.Path(a).read_bytes()\n except PermissionError: print('denied')\n",
                   str(db_a), str(bundle / IMAGE)], isolated_from=no_live_source)
        need(rc == 0 and raw == b"denied\ndenied\n" and not err, "restore isolation does not deny original bytes")
        base = ["--archive", str(transferred)]
        faults = {
            "read_with_wrong_book_ack": base + ack_b + open_pins,
            "read_with_wrong_manifest_pin": base + ack_a + ["--manifest-sha256", "0" * 64] + open_pins[2:],
        }
        partial = fresh / "missing-image"
        partial.mkdir()
        shutil.copyfile(transferred / MANIFEST, partial / MANIFEST)
        faults["read_with_missing_image_bytes"] = ["--archive", str(partial)] + ack_a + open_pins
        for case, flags in faults.items():
            failed = await archive_cmd(work, "open", flags, fresh / case, "ARCHIVE_VERIFICATION_FAILED",
                                       isolation=no_live_source)
            failures[case] = failed["status"]
        recovered = fresh / "restored"
        opened = await archive_cmd(work, "open", base + ack_a + open_pins, recovered, "ARCHIVE_OPENED",
                                   isolation=no_live_source)
        old_exact = (recovered / RECEIPT).read_bytes()
        need(old_exact == wire(old_a) and old_exact != wire(now_a)
             and opened["receipt_sha256"] == old_a["receipt_sha256"]
             and sha((recovered / IMAGE).read_bytes()) == exported["image_sha256"]
             and sha((recovered / MANIFEST).read_bytes()) == exported["manifest_sha256"],
             "recovered packet proof or restored artifact was not byte-exact")

        # A disposable candidate includes genuine old enrollment and publication, so
        # these checks are not passing only because the host forgot a pin.
        candidate = fresh / "candidate-live" / MAIN.book
        candidate.mkdir(parents=True)
        candidate_db, candidate_cfg, candidate_pub = [candidate / n for n in
                                                      ("writer.sqlite", "enrollment.json", "publication.json")]
        shutil.copyfile(recovered / IMAGE, candidate_db)
        shutil.copyfile(cfg_a, candidate_cfg)
        candidate_pub.write_bytes(old_pointer)
        candidate_bytes = snapshot(candidate_db, candidate_cfg, candidate_pub)
        bad_layout = candidate.parent / "layout.json"
        params = ["--layout", str(bad_layout), "--book", f"{aliases[MAIN]}:{MAIN.book}:{sha(candidate_cfg.read_bytes())}"]
        rc, raw, _ = await operator.command(work, "prepare", params, write=True)
        need(rc == 2 and json.loads(raw)["status"] == "PREPARE_UNAVAILABLE"
             and not bad_layout.exists() and not (candidate / "publication.json.lock").exists(),
             "operator accepted the archive as a live book")
        no_current = await read_archived_as_current(work, candidate_db, candidate_cfg, candidate_pub)
        (candidate / "publication.json.lock").touch()
        rc, raw, _ = await process(work, ["-m", PUBLISHER, "--db", str(candidate_db),
            "--enrollment", str(candidate_cfg), "--enrollment-sha256", sha(candidate_cfg.read_bytes()),
            "--publication", str(candidate_pub), *publish_flags(a0, first_a)], write=True)
        publish_refusal = json.loads(raw)["status"]
        need(rc == 2 and publish_refusal == "SCOPED_WRITER_UNAVAILABLE",
             "archive replay acknowledged a publication")
        with race.writer(candidate_db, MAIN) as w:
            body = "Synthetic operation that an archive must not accept."
            event = race.Event(MAIN, race.PRODUCER, "archive-resume-attempt", "new-note", "source",
                               body, race.Span(0, len(body.encode()), sha(body.encode())))
            resume = w.ingest(event)
        need(resume.status == "UNSUPPORTED_PRODUCER" and resume.ref is None
             and candidate_bytes == snapshot(candidate_db, candidate_cfg, candidate_pub),
             "archive resumed producer intake or modified source/publication bytes")
        need(await current(sessions[MAIN], now_a, fixed_words) == current_wire
             and await current(sessions[PEER], old_b, peer_words) == peer_wire
             and snapshot(db_b, pub_b, cfg_b) == {p: history[p] for p in (db_b, pub_b, cfg_b)},
             "recovery disturbed a live book")

    return {"schema": "og.memory-archive-restore-journey/v1", "synthetic_only": True,
            "authorizes_action": False, "authorizes_resume": False, "authorizes_publish": False,
            "export": exported["status"], "restore": opened["status"],
            "restored_history": {"scope": asdict(MAIN), "receipt_sha256": opened["receipt_sha256"],
                                 "exact_packet_sha256": sha(old_exact), "excerpts": initial_words,
                                 "live_source_and_outbound_export_reads_kernel_denied": True},
            "archive_is_not_current": {"live_east_excerpts": fixed_words, "archive_as_live_prepare_exit": 2,
                                       "archive_native_current": no_current, "archive_publish": publish_refusal,
                                       "archive_resume": resume.status, "candidate_bytes_unchanged": True},
            "unrelated_live_book": {"excerpts": peer_words, "database_publication_and_wire_bytes_unchanged": True},
            "refusals": failures, "actual_mcp_processes": 3, "actual_mcp_calls": actual_live_calls + 1}


def main():
    argparse.ArgumentParser(description=__doc__, allow_abbrev=False).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-memory-archive-use-") as directory:
        print(json.dumps(asyncio.run(run(Path(directory).resolve())), sort_keys=True, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
