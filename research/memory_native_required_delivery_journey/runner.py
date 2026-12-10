"""Follow a pending required-context notice from native admission to a fresh read."""

import argparse
import asyncio
import json
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from ..memory_architecture.native_compaction_next_request_v1 import probe
from ..memory_native_required_delivery import delivery
from ..memory_native_tool import server
from ..memory_required_context_journey import runner as prior
from . import native_host as host

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
op, race = prior.operator, prior.race
MAIN = race.MAIN
need, wire, sha = race.need, race.CANONICAL, race.SHA
TOOL = "og_read_src_memory_current"
NOTICE = "SUPERSEDED_REQUIRED_DEPENDENCY"
ADMITTED = "session.next.prompt.admitted"
PROMOTED = "session.next.prompted"


def native_config(runtime, selected):
    env = probe.prepare(runtime)
    shutil.copyfile(HERE / "stub.mjs", runtime / "stub.mjs")
    cfg = json.loads(env["OPENCODE_CONFIG_CONTENT"])
    cfg["compaction"]["auto"] = False  # The prior #18 journey owns compaction.
    cfg["permission"] = {"*": "deny", TOOL: "allow"}
    cfg["mcp"] = {"og": {"type": "local", "enabled": True, "timeout": 15000,
                        "command": [sys.executable, "-B", "-m", "research.memory_operator.cli", "mcp", *selected],
                        "environment": {"PYTHONPATH": str(REPO)}}}
    env.update(OPENCODE_CONFIG_CONTENT=json.dumps(cfg), OG_REQUIRED_EVENT_FILE=str(runtime / "event-id"))
    return env


def receipts(runtime):
    trace = runtime / "receipts"
    return [json.loads(line) for line in trace.read_bytes().splitlines()] if trace.exists() else []


def read_cli(runtime, env, phase, message, expected, *, sid=None, native_text_in_context=False, check_neutral=False):
    db = runtime / "data/opencode/opencode.db"
    before = len(receipts(runtime))
    args = [host.BIN, "run", "--model", "ogfixture/only", "--format", "json"]
    args += ["--session", sid] if sid is not None else ["--title", "Fictional required context"]
    process, stdout, stderr = probe.run([*args, message], env, runtime, 45)
    need(process["rc"] == 0 and not process["timed_out"], f"{phase} real CLI failed: {stderr[-500:]!r}")
    callbacks = receipts(runtime)[before:]
    ids, _, parts = probe.native_rows(db)
    need(len(ids) == 1 and (sid is None or ids == [sid]), f"{phase}: wrong stored native session")
    if check_neutral and len(callbacks) == 1 and callbacks[0]["phase"] == "ordinary":
        only = callbacks[0]
        need(only["step"] == "responded" and only["sawArchive"] and not only["contextContainsEvent"]
             and only["call"] is None and b"NO-FRESH-PROOF" in stdout
             and all(p.get("callID") != "og-native-required-notice" for _, p in parts),
             "neutral native pickup used proof without receiving its cue")
        return ids[0], process["pid"], None
    need(len(callbacks) == 2 and [r["step"] for r in callbacks] == ["requested-tool", "responded"]
         and all(r["phase"] == phase for r in callbacks), f"{phase} did not request/receive one fresh tool result")
    raw = wire(server.envelope(expected["status"], expected))
    call = "og-native-required-" + phase
    found = [part for _, part in parts if part.get("type") == "tool" and part.get("callID") == call]
    need(len(found) == 1 and found[0]["tool"] == TOOL and found[0]["state"]["status"] == "completed"
         and found[0]["state"]["input"] == {} and found[0]["state"]["output"].encode() == raw,
         f"{phase} native session/call did not preserve the exact fresh proof response")
    marker = (b"ARCHIVED-FIXTURE-PROOF-25" if phase == "initial" else b"FRESH-FIXTURE-PROOF"
              if phase == "refresh" else b"NO-FRESH-PROOF")
    response = callbacks[-1]
    need(response["call"] == callbacks[0]["call"] == call and response["inputHash"] == sha(raw)
         and response["status"] == expected["status"] and marker in stdout,
         f"{phase} native runtime output did not match the recipient boundary")
    if phase != "initial":
        need(response["sawArchive"], f"{phase} callback did not retain old transcript")
    if phase == "notice":
        need(all(row["contextContainsEvent"] for row in callbacks)
             and (not native_text_in_context or all(not row["lastContainsEvent"] for row in callbacks)),
             "recipient did not get the cue from the confirmed projected native message")
    return ids[0], process["pid"], {"status": expected["status"], "tool_output_sha256": sha(raw)}


def offer(runtime, env, number, enrollment, subflags):
    args = ["/usr/bin/sandbox-exec", "-p", host.profile(runtime, number, write=False), sys.executable, "-B",
            "-m", "research.memory_native_required_delivery.cli", "offer",
            "--enrollment", str(enrollment), "--enrollment-sha256", sha(enrollment.read_bytes()),
            "--subscription", subflags[1], "--inbox", subflags[5]]
    proc = subprocess.run(args, env={**env, "PYTHONPATH": str(REPO)}, cwd=REPO,
                          capture_output=True, timeout=15, check=False)
    need(proc.returncode == 0, f"adapter refused native offer: {proc.stdout[:400]!r} {proc.stderr[:400]!r}")
    result = json.loads(proc.stdout)
    need(result["status"] == "HOST_ADMITTED" and result["delivery"] == "queue"
         and result["resume_requested"] is result["consumer_acknowledged_by_adapter"]
         is result["model_receipt_verified"] is result["authorizes_action"] is result["authorizes_reuse"] is False,
         "native adapter conflated admission, acknowledgement or proof")
    return result


def relevant(number, base, mid):
    events = host.get(number, base + "/history")["data"]
    return [e for e in events if e.get("data", {}).get("messageID") == mid]


def projected(runtime, mid, cue):
    _, msgs, parts = probe.native_rows(runtime / "data/opencode/opencode.db")
    return any(i == mid and data["role"] == "user" for i, data in msgs) and any(
        i == mid and item.get("type") == "text" and item.get("text") == cue for i, item in parts)


def promote(number, base, mid, cue):
    desired = {"id": mid, "prompt": {"text": cue}, "delivery": "queue", "resume": True}
    result = host.ask(number, "POST", base + "/prompt", desired)["data"]
    need(result["id"] == mid and result["delivery"] == "queue", "resume changed the offered admission")

    def seen():
        return next((item for item in relevant(number, base, mid) if item["type"] == PROMOTED), None)

    try:
        return host.wait_for(seen, timeout=7)
    except TimeoutError:
        # The bounded fallback is explicit CLI presentation of the original
        # verified redacted cue. No promotion event is invented.
        return None


async def run(work):
    need(sys.platform == "darwin" and host.SHA(host.BIN.read_bytes()) == host.PIN,
         "fixture requires reviewed OpenCode 1.18.18 on macOS")
    (work / "home").mkdir()
    layout, ids, heads, book_args, paths = op.fixture(work)
    layout_flags = ["--layout", str(layout)]
    pin = (await op.ok(work, "prepare", layout_flags + book_args, "PREPARED", write=True))["layout_sha256"]
    selected = layout_flags + ["--layout-sha256", pin, "--shard", ids[MAIN]]
    old, amended, rebound = heads[MAIN]
    db, _ = paths[MAIN]
    publication = await prior.published(work, selected, old)
    archive = op.remember(db, MAIN)
    need("ceiling 25 loads." in archive["required"][0]["quote"], "wrong initial archived proof")
    subscriptions = work / "subscriptions"
    subscriptions.mkdir(mode=0o700)
    sub = prior.subscription(subscriptions, "dependent", "dependent", ids[MAIN], pin, archive)

    async def context(action, *extras, status):
        flags = ["-m", prior.CONTEXT, action, *sub, *extras]
        data = await prior.cli(work, flags, write=action != "inbox")
        need(data["status"] == status and data["authorizes_action"] is data["authorizes_reuse"] is False,
             f"wrong inbox step {action}: {data['status']}")
        return data

    clock = [*layout_flags, "--effective-tick", str(race.EFFECTIVE)]
    await context("observe", *clock, status="REQUIRED_UNCHANGED")
    runtime = work / "runtime"
    runtime.mkdir()
    env = native_config(runtime, selected)
    sid, first_pid, first = read_cli(runtime, env, "initial", "OG-NATIVE-INITIAL", archive)
    with race.writer(db, MAIN) as source:
        race.revise(source)
        need(race.frontier(source, MAIN) == amended, "incorrect writer correction frontier")
    publication = await prior.published(work, selected, amended, publication)
    event = (await context("observe", *clock, status="INVALIDATION_QUEUED"))["event"]
    need(event["reason"] == NOTICE and event["delivery_state"] == "PENDING"
         and event["invalidated_frontier"] == amended, "wrong required invalidation")
    runtime.joinpath("event-id").write_text(event["event_id"], encoding="utf-8")

    number = host.port()
    base = "/api/session/" + sid
    enrollment = subscriptions / "host.json"
    before = receipts(runtime)
    with host.serve(runtime, env, number, "initial-native-queue") as first_server:
        info = host.get(number, base)["data"]
        need(info["id"] == sid and info["location"]["directory"] == str(runtime / "project"),
             "host did not reopen the actual scoped fixture session")
        enrollment.write_bytes(wire({"schema": delivery.ENROLLMENT, "subscription_sha256": sub[3],
            "event_id": event["event_id"], "port": number, "session_id": sid,
            "session_sha256": delivery.session_identity(info)}))
        admitted = offer(runtime, env, number, enrollment, sub)
        mid = admitted["message_id"]
        recorded = relevant(number, base, mid)
        need(len(recorded) == 1 and recorded[0]["type"] == ADMITTED, "queue did not durably admit exactly one event")
        cue_data = recorded[0]["data"]
        cue = cue_data["prompt"]["text"]
        meta = json.loads(cue.split("\n", 1)[1])
        need(recorded[0]["durable"]["seq"] == admitted["admitted_seq"] and cue_data["sessionID"] == sid
             and cue_data["delivery"] == "queue" and meta["event_id"] == event["event_id"]
             and meta["prior_receipt_sha256"] == archive["receipt_sha256"]
             and meta["invalidated_frontier"] == amended and meta["reason"] == NOTICE
             and meta["authorizes_action"] is meta["authorizes_reuse"] is False
             and "Café" not in cue and "loads." not in cue
             and not projected(runtime, mid, cue) and receipts(runtime) == before,
             "queue admission included evidence, projected or reached callback without resumption")
    need((await context("inbox", status="INBOX"))["events"] == [event],
         "admission incorrectly consumed pending inbox state")

    with host.serve(runtime, env, number, "restarted-native-queue") as resumed_server:
        need(first_server.pid != resumed_server.pid and relevant(number, base, mid) == recorded,
             "native admission did not survive actual host process restart")
        need(offer(runtime, env, number, enrollment, sub) == admitted and relevant(number, base, mid) == recorded,
             "retry mutated/repeated the native admission")
        promoted = promote(number, base, mid, cue)
        if promoted:
            need(promoted["data"] == cue_data and promoted["durable"]["seq"] > admitted["admitted_seq"],
                 "native promotion changed the original cue or ordering")
        v2_projection = any(item.get("id") == mid and item.get("type") == "user" and item.get("text") == cue
                            for item in host.get(number, base + "/message")["data"])
        legacy_projection = projected(runtime, mid, cue)
        need(v2_projection == bool(promoted) and receipts(runtime) == before,
             "host projection did not match its native event or already produced a recipient callback")

    with race.writer(db, MAIN) as source:
        stale = race.route(source)
    need(stale["status"] == "REQUIRED_UNAVAILABLE" and stale["reason"] == NOTICE and stale["required"] == [],
         "source supplied stale proof before rebind")
    _, neutral_pid, stale_read = read_cli(runtime, env, "notice", "OG-NATIVE-CLI-PICKUP", stale, sid=sid,
                                          native_text_in_context=True, check_neutral=True)
    neutral_saw_cue = stale_read is not None
    pickup_pid = neutral_pid
    if not neutral_saw_cue:
        _, pickup_pid, stale_read = read_cli(runtime, env, "notice", cue, stale, sid=sid)
    ack = (await context("ack", "--event-id", event["event_id"], status="INVALIDATION_ACKNOWLEDGED"))["event"]
    need(ack == {**event, "delivery_state": "ACKNOWLEDGED"}, "wrong exact consumer acknowledgement")
    _, ack_pid, after_ack = read_cli(runtime, env, "after-ack", "OG-NATIVE-AFTER-ACK", stale, sid=sid)
    with race.writer(db, MAIN) as source:
        race.rebind(source)
        need(race.frontier(source, MAIN) == rebound, "writer did not rebind to enrolled frontier")
    await prior.published(work, selected, rebound, publication)
    fresh = op.remember(db, MAIN)
    need("ceiling 15 loads." in fresh["required"][0]["quote"]
         and fresh["receipt_sha256"] != archive["receipt_sha256"],
         "post-invalidation proof did not use the exact corrected source")
    _, refresh_pid, refreshed = read_cli(runtime, env, "refresh", "OG-NATIVE-REFRESH", fresh, sid=sid)
    with race.writer(db, MAIN) as source:
        need(wire(source.store.reopen(MAIN, archive["receipt_sha256"])) == wire(archive),
             "old archival proof was rewritten on refresh")
    need((await context("inbox", status="INBOX"))["events"] == [ack],
         "source rebind erased or changed the delivered invalidation")
    n_cli = len({first_pid, neutral_pid, pickup_pid, ack_pid, refresh_pid})
    need(n_cli == (4 if neutral_saw_cue else 5), "unexpected native CLI process reuse")
    return {"schema": "og.memory-native-required-context-journey/v1", "synthetic_only": True,
            "authorizes_action": False, "authorizes_reuse": False, "remote_model_used": False,
            "binary_sha256": host.PIN, "native_host_processes": 2, "native_cli_processes": n_cli,
            "actual_fresh_mcp_reads": 4, "durable_required_notice_queued": True,
            "host_admission": {"native_event": ADMITTED, "exact_retry_after_host_restart": True,
                               "inbox_pending_after_admission": True, "new_callback": False},
            "host_promotion": {"native_event": PROMOTED if promoted else None,
                                "v2_user_message_projected": v2_projection, "legacy_text_part_present": legacy_projection,
                               "new_callback": False},
            "neutral_cli_resume_received_cue": neutral_saw_cue,
            "pickup": "explicit_cli_resume_of_projected_native_message" if neutral_saw_cue
                      else "explicit_cli_redelivery_of_exact_admitted_notice",
            "reads": {"original_historical": first, "notice_reread": stale_read,
                      "after_consumer_ack_before_rebind": after_ack, "rebound_and_published": refreshed},
            "exact_original_archive_immutable": True, "old_acknowledged_notice_retained": True}


def main():
    argparse.ArgumentParser(description=__doc__, allow_abbrev=False).parse_args()
    with tempfile.TemporaryDirectory(prefix="og-native-required-delivery-") as directory:
        observed = asyncio.run(run(Path(directory).resolve()))
    print(json.dumps(observed, indent=2, sort_keys=True, ensure_ascii=False))


if __name__ == "__main__":
    main()
