"""Follow one quiet correction to the exact dependent worker across a restart."""
import argparse
import asyncio
from contextlib import asynccontextmanager
import json
from pathlib import Path
import sys
import tempfile

from ..memory_operator_journey import runner as operator
from ..memory_publication_race import runner as race

MAIN, PEER = race.MAIN, race.PEER
need, wire, sha = race.need, race.CANONICAL, race.SHA
REQUIRED, OPTIONAL, FOREIGN = "dependent", "same-topic", "other-book"
CONTEXT = "research.memory_required_context.cli"
BASE_WORDS = ["Café dispatch: ceiling 25 loads.", "Initial load review."]
FIXED_WORDS = ["Café dispatch: ceiling 15 loads.", "Revised load review."]
PEER_WORDS = ["Café dispatch: ceiling 90 loads.", "Initial load review."]

# A real child receives the actual supported CLI output, but cannot write an
# acknowledgement. It remains alive until killed after stdout was delivered.
RECEIVE_WITHOUT_ACK = """
import signal, subprocess, sys
read = subprocess.run([sys.executable, "-B", "-m", *sys.argv[1:]],
                      capture_output=True, check=True)
sys.stdout.buffer.write(read.stdout)
sys.stdout.buffer.flush()
signal.pause()
"""


@asynccontextmanager
async def child(work, flags, *, write=True):
    profile, env = race.props(work, "writer" if write else "reader")
    proc = await asyncio.create_subprocess_exec(
        "/usr/bin/sandbox-exec", "-p", profile, sys.executable, "-B", *flags,
        cwd=race.REPO, env=env, stdin=asyncio.subprocess.DEVNULL,
        stdout=asyncio.subprocess.PIPE, stderr=asyncio.subprocess.PIPE,
    )
    try:
        yield proc
    finally:
        if proc.returncode is None:
            proc.kill()
            await proc.wait()


async def cli(work, flags, *, write=True, success=0):
    async with child(work, flags, write=write) as proc:
        out, err = await asyncio.wait_for(proc.communicate(), 12)
        need(proc.returncode == success and out, f"subprocess exit {proc.returncode}: {err[:300]!r} {out[:300]!r}")
        return json.loads(out)


def quotes(packet):
    return [item["quote"] for item in packet["required"]]


async def published(work, selected, frontier, prior=None):
    opts = ["--sequence", str(frontier["committed_seq"]), "--head-sha256", frontier["head_sha256"]]
    opts += ["--initialize"] if prior is None else ["--previous-sha256", prior]
    status = await operator.ok(work, "publish", selected + opts, "PUBLISHED", write=True)
    return status["publication_sha256"]


async def current(session, status, expect=None, *, reason=None):
    raw, outer, _ = await race.read(session)
    need(outer["status"] == status, f"native current tool unexpectedly returned {outer['status']}")
    if expect is not None:
        need(outer["packet"] == expect, "native current tool did not deliver exact route packet")
    elif reason is not None:
        need(outer["packet"]["reason"] == reason and outer["packet"]["required"] == []
             and outer["packet"]["optional"] == [], "unexpected stale-proof content")
    else:
        need(outer["packet"] is None, "native current tool supplied a packet before publication")
    return raw


def subscription(work, label, consumer, shard, layout_pin, packet):
    path = work / f"{label}.subscription.json"
    raw = wire({"schema": "og.memory-required-context.subscription/v1", "consumer": consumer,
                "shard": shard, "layout_sha256": layout_pin, "prior_receipt_sha256": packet["receipt_sha256"]})
    path.write_bytes(raw)
    return ["--subscription", str(path), "--subscription-sha256", sha(raw),
            "--inbox", str(work / f"{label}.inbox.sqlite")]


def optional_receipt(db, *, archive=False):
    with race.writer(db, MAIN) as writer:
        return writer.read_current(race.EFFECTIVE, ("observation-0000",), query="ceiling",
                                   byte_budget=4096, optional_limit=1, archive=archive)


def optional_words(packet):
    return [item["quote"] for item in packet["optional"]]


async def run(work):
    need(sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(), "macOS kernel sandbox required")
    (work / "home").mkdir()
    layout, ids, bounds, settings, paths = operator.fixture(work)
    layout_args = ["--layout", str(layout)]
    prepared = await operator.ok(work, "prepare", layout_args + settings, "PREPARED", write=True)
    pin = prepared["layout_sha256"]
    selected = {scope: layout_args + ["--layout-sha256", pin, "--shard", name] for scope, name in ids.items()}
    a_db, _ = paths[MAIN]
    b_db, b_pointer = paths[PEER]
    a0, a1, a2 = bounds[MAIN]
    (b0,) = bounds[PEER]
    a_pub = await published(work, selected[MAIN], a0)
    await published(work, selected[PEER], b0)
    original_a = operator.remember(a_db, MAIN)
    original_b = operator.remember(b_db, PEER)
    optional_a = optional_receipt(a_db, archive=True)
    need(quotes(original_a) == BASE_WORDS and quotes(original_b) == PEER_WORDS
         and optional_a["status"] == "RESOLVED" and optional_words(optional_a) == BASE_WORDS[:1]
         and all("ceiling" not in q for q in quotes(optional_a)),
         "fixture did not separate the same source's required and optional use")
    inbox_root = work / "host"
    inbox_root.mkdir(mode=0o700)
    subscriptions = {
        REQUIRED: subscription(inbox_root, REQUIRED, REQUIRED, ids[MAIN], pin, original_a),
        OPTIONAL: subscription(inbox_root, OPTIONAL, OPTIONAL, ids[MAIN], pin, optional_a),
        FOREIGN: subscription(inbox_root, FOREIGN, FOREIGN, ids[PEER], pin, original_b),
    }

    def call_flags(action, name, *extras):
        return [CONTEXT, action, *subscriptions[name], *extras]

    def expect_value(value, status):
        need(value["status"] == status, f"context operation returned {value['status']} instead of {status}")
        payload = wire(value)
        excerpts = [BASE_WORDS[0], FIXED_WORDS[0], PEER_WORDS[0]]
        need(all(quote.encode() not in payload for quote in excerpts) and b'"packet"' not in payload
             and b'"quote"' not in payload
             and value.get("authorizes_action") is value.get("authorizes_reuse") is False,
             "inbox operation leaked evidence or authority")
        return value

    async def context(action, name, status, *extras, write=True):
        rc = 2 if status in ("OBSERVATION_UNAVAILABLE", "REFUSED") else 0
        return expect_value(await cli(work, ["-m", *call_flags(action, name, *extras)],
                                      write=write, success=rc), status)

    async def observe(name, status):
        return await context("observe", name, status, *layout_args, "--effective-tick", str(race.EFFECTIVE))

    async def poll(name):
        return (await context("inbox", name, "INBOX", write=False))["events"]

    async def no_notices(*names):
        for name in names:
            need(await poll(name) == [], f"irrelevant interruption for {name}")

    for name in (REQUIRED, OPTIONAL, FOREIGN):
        await observe(name, "REQUIRED_UNCHANGED")
    await no_notices(REQUIRED, OPTIONAL, FOREIGN)
    b_before = (sha(b_db.read_bytes()), sha(b_pointer.read_bytes()))

    async with operator.start_books(work, selected) as readers:
        await current(readers[MAIN], "RESOLVED", original_a)
        b_wire = await current(readers[PEER], "RESOLVED", original_b)
        with race.writer(a_db, MAIN) as w:
            race.revise(w)
            need(race.frontier(w, MAIN) == a1, "quiet revision did not match enrolled frontier")
        await current(readers[MAIN], "PUBLICATION_LAG")
        await observe(REQUIRED, "OBSERVATION_UNAVAILABLE")
        await no_notices(REQUIRED)
        a_pub = await published(work, selected[MAIN], a1, a_pub)

        # Host observation classifies the source-backed change. It is not an
        # ingest hook or a broadcast, and returning QUEUED isn't delivery.
        reason = "SUPERSEDED_REQUIRED_DEPENDENCY"
        queued = (await observe(REQUIRED, "INVALIDATION_QUEUED"))["event"]
        need(queued["invalidated_frontier"] == a1 and queued["delivery_state"] == "PENDING"
             and queued["reason"] == reason
             and queued["observed_effective_tick"] == race.EFFECTIVE,
             "queued notice does not identify the exact changed frontier")
        await observe(OPTIONAL, "REQUIRED_UNCHANGED")
        await observe(FOREIGN, "REQUIRED_UNCHANGED")
        await no_notices(OPTIONAL, FOREIGN)
        optional_fresh = optional_receipt(a_db)
        need(optional_fresh["required"] == optional_a["required"] and optional_words(optional_fresh) == FIXED_WORDS[:1],
             "optional context did not change independently of required proof")
        await current(readers[MAIN], "REQUIRED_UNAVAILABLE", reason=reason)

        async with child(work, ["-c", RECEIVE_WITHOUT_ACK, *call_flags("inbox", REQUIRED)], write=False) as first:
            message = await asyncio.wait_for(first.stdout.readline(), 12)
            need(message, "first worker never received an inbox line")
            delivered = expect_value(json.loads(message), "INBOX")
            need(delivered["events"] == [queued] and first.returncode is None,
                 "queued notice did not arrive, or delivery did not remain separate from acknowledgement")
            first.kill()
            await first.wait()
            need(first.returncode < 0, "first worker did not terminate before acknowledgement")
        # A fresh process, before any subsequent host observe, recovers the
        # exact pending notice from durable path; no in-memory state is passed.
        need(await poll(REQUIRED) == [queued], "replacement did not recover the exact pending notice")
        pending = (await observe(REQUIRED, "INVALIDATION_PENDING"))["event"]
        need(pending == queued and await poll(REQUIRED) == [queued], "host reobservation duplicated the notice")
        ack = (await context("ack", REQUIRED, "INVALIDATION_ACKNOWLEDGED", "--event-id", queued["event_id"]))["event"]
        need(ack == {**queued, "delivery_state": "ACKNOWLEDGED"} and await poll(REQUIRED) == [ack],
             "ack did not durably advance exactly one delivery state")
        need((await observe(REQUIRED, "INVALIDATION_ACKNOWLEDGED"))["event"] == ack,
             "ack was incorrectly treated as revalidation")
        await current(readers[MAIN], "REQUIRED_UNAVAILABLE", reason=reason)

        with race.writer(a_db, MAIN) as w:
            race.rebind(w)
            need(race.frontier(w, MAIN) == a2, "repair did not match enrolled rebind frontier")
        await published(work, selected[MAIN], a2, a_pub)
        refreshed = operator.remember(a_db, MAIN)
        need(refreshed["receipt_sha256"] != original_a["receipt_sha256"] and quotes(refreshed) == FIXED_WORDS,
             "the refreshed receipt did not bind the new required source")
        await current(readers[MAIN], "RESOLVED", refreshed)
        subscriptions["refreshed"] = subscription(inbox_root, "refreshed", REQUIRED, ids[MAIN], pin, refreshed)
        await observe("refreshed", "REQUIRED_UNCHANGED")
        await no_notices("refreshed", OPTIONAL, FOREIGN)
        need(await poll(REQUIRED) == [ack], "verified refresh erased the old acknowledged invalidation")
        need(await current(readers[PEER], "RESOLVED", original_b) == b_wire
             and (sha(b_db.read_bytes()), sha(b_pointer.read_bytes())) == b_before,
             "peer's live evidence/publication changed")
        with race.writer(a_db, MAIN) as w:
            prior = w.store.reopen(MAIN, original_a["receipt_sha256"])
            need(wire(prior) == wire(original_a), "old archived decision basis was changed or lost")

    return {"schema": "og.memory-required-context-journey/v1", "synthetic_only": True, "authorizes_action": False,
            "trigger": "explicit_host_observation_of_authorized_published_frontier",
            "required_worker": {"prior_excerpt": BASE_WORDS[0], "quiet_unpublished_status": "PUBLICATION_LAG",
                "notices_after_publish": 1, "notice_reason": queued["reason"],
                "notice_frontier_seq": queued["invalidated_frontier"]["committed_seq"],
                "recipient_died_after_observed_delivery_before_ack": True,
                "replacement_recovered_exact_pending_notice": True, "reobservation_did_not_duplicate": True,
                "status_after_ack": "REQUIRED_UNAVAILABLE", "refreshed_excerpt": FIXED_WORDS[0],
                "fresh_subscription_status": "REQUIRED_UNCHANGED", "old_acked_notice_still_durable": True,
                "exact_original_archive_preserved": True, "verified_new_receipt_sha256": refreshed["receipt_sha256"]},
            "optional_same_book_worker": {"optional_excerpt_before": BASE_WORDS[0],
                "optional_excerpt_after": FIXED_WORDS[0], "required_proof_unchanged": True, "notices": 0},
            "other_book_worker": {"excerpt": PEER_WORDS[0], "required_response_and_disk_identical": True, "notices": 0},
            "actual_mcp_processes": 2, "actual_mcp_calls": 7}


def main():
    argparse.ArgumentParser(description=__doc__, allow_abbrev=False).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-memory-required-context-") as directory:
        evidence = asyncio.run(run(Path(directory).resolve()))
    print(json.dumps(evidence, sort_keys=True, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
