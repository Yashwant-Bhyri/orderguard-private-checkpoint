"""Run exactly the independent actual framed handoff matrix, locally only."""
from argparse import ArgumentParser
import asyncio
import json
from pathlib import Path
import stat
import subprocess
import sys
import tempfile

from . import fixture as f
from ..decision_memory_routes import routes

CANDIDATE = "db81593444e5899df9fa69e80ed6c51115a0c319"
PARENT = "79a07a681b36dbf6c247b80d566162f93b15f1db"
CANDIDATE_RUNNER_SHA = "bf4e35c16cf9f729590229719c0f386b017ce994bda8693567b514b0bb4be527"
PICK, RECEIVE = "research.p3_review_job_pickup.read", "research.system_one_pickup_receive.receive"
PICK_SHA = "b2b9575828be5bda692b0fc3f3aeeb848995126c9eb2d6e1cfc3b78e07b804f6"
RECV_SHA = "af1cb8ed6d892a6847a661372e77159d2bb094440fa0dd2a97b0e07931dced52"
REP = Path(__file__).resolve().parents[2]
REFUSAL = f.wire({"status": "WITHHELD_UNVERIFIED", "authorizes_action": False})


def inventory(work):
    result = {}
    for path in [work, *work.rglob("*")]:
        row = path.lstat()
        is_file = stat.S_ISREG(row.st_mode)
        f.expect(is_file or stat.S_ISDIR(row.st_mode), "unexpected synthetic inode class")
        result[str(path.relative_to(work))] = (row.st_dev, row.st_ino, row.st_mode, row.st_mtime_ns,
                                               row.st_uid, row.st_gid, row.st_nlink,
                                               f.pin(path.read_bytes()) if is_file else None)
    return result


def child(work, denied_paths, module, *flags, raw=None):
    base, env = f.setup.race.props(work, "reader")
    # Receiver cannot open any producer state. Producer cannot open receiving
    # enrollment or another scope even if a future logic bug would try it.
    profile = base + "".join("(deny file-read* (subpath " + json.dumps(str(p)) + "))" for p in denied_paths)
    cmd = ["/usr/bin/sandbox-exec", "-p", profile, sys.executable, "-B", "-m", module, *map(str, flags)]
    kwargs = {"stdin": subprocess.DEVNULL} if raw is None else {"input": raw}
    return subprocess.run(cmd, **kwargs, timeout=12, capture_output=True, check=False, cwd=REP, env=env)


async def run(work, instance=False):
    f.expect(sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(), "macOS kernel sandbox required")
    for module, pin in [(PICK, PICK_SHA), (RECEIVE, RECV_SHA)]:
        f.expect(f.pin((REP / (module.replace(".", "/") + ".py")).read_bytes()) == pin, "unexpected exact CLI bytes")
    west = routes.Scope("fictional-cabinet", "orchid-west", "g8")
    east = routes.Scope("fictional-cabinet", "orchid-east", "g8")
    for name in ("home", "producer-state", "host-inbox"):
        (work / name).mkdir(mode=0o700)
    fixtures = {}
    for label, scope, advancement in (("exact", west, None), ("lag", west, "unpublished"),
                                      ("later", west, "published"), ("peer", east, None)):
        fixtures[label] = await f.prepare(work, label, scope, advancement)
    main, peer = fixtures["exact"], fixtures["peer"]
    pair = lambda h: (h["current_packet"]["cut"]["committed_seq"], [r["quote"] for r in h["current_packet"]["required"]])
    f.expect(pair(main) == pair(peer) and main["current_packet"]["receipt_sha256"] != peer["current_packet"]["receipt_sha256"]
             and main["scope"] != peer["scope"] and main["notice"] != peer["notice"],
             "genuine same-word sibling contrast did not bind separately")

    # Bind this precise expected foreign frame independently for one control but
    # leave the target's independently enrolled identity, cuts and proofs intact.
    cross_rec = {**main["receiver_pin_record"], "wire_sha256": f.pin(peer["expected_frame"])}
    cross_rec_path = work / "host-inbox" / "foreign-exactly-pinned-target.json"
    cross = (cross_rec_path, f.emit(cross_rec_path, cross_rec))
    initial = inventory(work)  # All exact full frames and host pins freeze here.
    producers, receivers, exact_frames, pin_ledger = {}, {}, {}, {}
    for label, fix in fixtures.items():
        denied = [work / "host-inbox", *(other["base"] for k, other in fixtures.items() if label != k)]
        actual = child(work, denied, PICK, *fix["produce"])
        stable = inventory(work) == initial
        match = actual.stdout == fix["expected_frame"]
        producers[label] = {
            "exit": actual.returncode, "stdout_bytes": len(actual.stdout), "stderr_bytes": len(actual.stderr),
            "actual_exact_full_frame_and_final_lf": match and actual.stdout.endswith(b"\n"),
            "stock_source_witness": fix["stock_witness"], "fixture_unchanged": stable,
        }
        pin_ledger[label] = {"expected_frame_sha256": f.pin(fix["expected_frame"]),
                             "actual_unmodified_stdout_sha256": f.pin(actual.stdout),
                             "expected_receiver_enrollment_sha256": fix["receive"][1]}
        exact_frames[label] = actual.stdout
    cases = [("exact", "exact", main["receive"], main["expected_receiver"]),
             ("lag", "lag", fixtures["lag"]["receive"], fixtures["lag"]["expected_receiver"]),
             ("later", "later", fixtures["later"]["receive"], fixtures["later"]["expected_receiver"]),
             ("peer_own", "peer", peer["receive"], peer["expected_receiver"]),
             ("peer_offered_to_target", "peer", main["receive"], REFUSAL),
             ("peer_wire_pin_matches_but_target_scope_retained", "peer", cross, REFUSAL)]
    for case, frame_name, enrollment, expected in cases:
        raw = exact_frames[frame_name]  # No parse, re-encode, strip or relay rewrite.
        actual = child(work, [work / "producer-state"], RECEIVE, "--enrollment", enrollment[0],
                       "--enrollment-sha256", enrollment[1], raw=raw)
        stable = inventory(work) == initial
        body = json.loads(actual.stdout) if actual.stdout == expected else {}
        status = body.get("status", "UNEXPECTED_OR_UNPARSEABLE_VIEW")
        row = {"exit": actual.returncode, "stdin_bytes": len(raw), "stdout_bytes": len(actual.stdout),
               "stderr_bytes": len(actual.stderr), "exact_expected_view": actual.stdout == expected,
               "fixture_unchanged": stable, "received_exact_producer_frame": raw == fixtures[frame_name]["expected_frame"],
               "status": status}
        if status == f.VERIFIED:
            row.update(current_required_ranges=[[s["start"], s["end"], s["quote"]] for s in body["current_proof"]["required"]],
                       historical_completion_separate=body["historical_completion"]["status"] == "historical",
                       historical_leaf_quote=body["historical_completion"]["receipt"]["required"][0]["quote"],
                       changed_source_is_exact_current_leaf=body["changed_source"] == body["current_proof"]["required"][0],
                       evidence_only_no_action=body["evidence_only"] and body["authorizes_action"] is False)
        if status == f.UNAVAILABLE:
            row["pending_no_history_or_evidence"] = body["job_status"] == "pending" and not (
                {"historical_completion", "current_cut", "current_proof", "changed_source"} & body.keys()
            )
        receivers[case] = row
    ok = all(x["exit"] == 0 and not x["stderr_bytes"] and x["fixture_unchanged"]
             and x["actual_exact_full_frame_and_final_lf"] for x in producers.values())
    ok &= all(y["exit"] == (2 if "offered" in label or "scope_retained" in label else 0)
              and not y["stderr_bytes"] and y["exact_expected_view"] and y["fixture_unchanged"]
              and y["received_exact_producer_frame"] for label, y in receivers.items())
    report = {
        "author_journey_commit": CANDIDATE, "base": PARENT, "author_journey_source_sha256": CANDIDATE_RUNNER_SHA,
        "actual_pickup_source_sha256": PICK_SHA, "actual_receiver_source_sha256": RECV_SHA,
        "author_journey_not_executed": True, "pins_frozen_before_first_measured_child": True,
        "pickup_isolated_from_receiver_and_other_fixture_state": True, "receiver_denied_producer_state_reads": True,
        "stage_boundary": "all measured stages kernel no writes/network; only earlier independent synthetic setup writes",
        "census_entries_unchanged_each_stage": len(initial), "pickup_process_count": len(producers),
        "receiver_process_count": len(receivers), "pickup": producers, "receiver": receivers,
        "verdict": "PASS" if ok else "FAILED",
    }
    if instance:
        report["this_run_exact_frame_pins"] = pin_ledger
        report["this_run_semantic_foreign_probe"] = {
            "expected_foreign_stdin_sha256": cross_rec["wire_sha256"],
            "host_enrollment_sha256": cross[1],
            "target_job_notice_scope_and_cut_held_fixed": True,
        }
    return report


if __name__ == "__main__":
    args = ArgumentParser()
    args.add_argument("--include-frame-pins", action="store_true")
    with tempfile.TemporaryDirectory(prefix="og-orchid-handoff-") as d:
        report = asyncio.run(run(Path(d).resolve(), instance=args.parse_args().include_frame_pins))
    print(json.dumps(report, sort_keys=True, ensure_ascii=False, indent=2))
    raise SystemExit(0 if report["verdict"] == "PASS" else 1)
