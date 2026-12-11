"""Feed untouched P3 pickup stdout to the accepted offline System One receiver."""
import argparse
import asyncio
from dataclasses import asdict
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from ..decision_memory_routes import routes
from ..memory_book_shards import registry
from ..memory_native_tool import server as native
from ..memory_required_context_journey import runner as prior
from ..p3_review_job_pickup_journey import fixture as f

PICKUP = "research.p3_review_job_pickup.read"
RECEIVER = "research.system_one_pickup_receive.receive"
BASE = "79a07a681b36dbf6c247b80d566162f93b15f1db"
EXPECTED_SOURCE_PINS = {
    PICKUP: "b2b9575828be5bda692b0fc3f3aeeb848995126c9eb2d6e1cfc3b78e07b804f6",
    RECEIVER: "af1cb8ed6d892a6847a661372e77159d2bb094440fa0dd2a97b0e07931dced52",
}
TARGET, FOREIGN = (routes.Scope("fictional-letterpress-collective", book, "j9")
                   for book in ("small-galley", "casting-bench"))
FULL, UNAVAILABLE = "VERIFIED_PICKUP", "CURRENT_EVIDENCE_UNAVAILABLE"
REFUSAL = {"status": "WITHHELD_UNVERIFIED", "authorizes_action": False}
MESSAGE = "current evidence unavailable"
HOST_SCHEMA = "og.system-one-pickup-receive.enrollment/v1"
VIEW = "og.system-one-pickup-view/v1"
race = prior.race
wire, sha, require = f.wire, f.sha, f.need
REPO = Path(__file__).resolve().parents[2]


def check_code():
    for name, pin in EXPECTED_SOURCE_PINS.items():
        path = REPO / (name.replace(".", "/") + ".py")
        require(sha(path.read_bytes()) == pin, "accepted producer/receiver source changed")


def inventory(root):
    """Measured processes cannot mutate even a file mode, identity or mtime."""
    out = {}
    for p in (root, *root.rglob("*")):
        s = p.lstat()
        require(not p.is_symlink() and (p.is_dir() or p.is_file()), "unexpected fixture file kind")
        out[str(p.relative_to(root))] = (s.st_dev, s.st_ino, s.st_mode, s.st_mtime_ns,
                                        sha(p.read_bytes()) if p.is_file() else "directory")
    return out


def material(scope, phase, cut):
    """Pure oracle from the declared originals and a separate forecast frontier."""
    leaf, quote, decision, ruling = f.BODIES[phase]
    required, originals = [], {}
    for seq, aid, claim, kind, source, fragment in zip(
            (cut["committed_seq"] - 1, cut["committed_seq"]),
            (f"lead-{phase}", f"review-{phase}"), (f.LEAF, f.ROOT),
            ("revision", "decision"), (leaf, decision), (quote, ruling), strict=True):
        body, part = source.encode("utf-8"), fragment.encode("utf-8")
        start = body.index(part)
        required.append({"seq": seq, "arrival_id": aid, "producer": f.OWNER, "kind": kind, "claim_key": claim,
                         "source_sha256": sha(body), "start": start, "end": start + len(part),
                         "quote": fragment, "span_sha256": sha(part)})
        originals[aid] = source
    packet = {"schema": routes.SCHEMA, "status": "RESOLVED", "roots": [f.ROOT], "authorizes_action": False,
              "cut": {**cut, "scope": asdict(scope), "effective_tick": f.TICK},
              "required": required, "optional": [], "optional_truncated": False}
    return {**packet, "receipt_sha256": sha(wire(packet))}, originals


def freeze(work, label, data, relevant):
    """Write the controlled host record BEFORE a measured source CLI can run."""
    scope = data["scope"]
    historical, h_sources = material(scope, 1, data["cuts"][1])
    current, c_sources = material(scope, 2, data["cuts"][2])
    require(historical == data["c2"] and current == data["c3"],
            "independent exact receipt oracle differs from setup stock witnesses")
    spec = json.loads(data["subpath"].read_bytes())
    notice_id = f.notice_id(spec, data["cuts"][2])
    require(data["notice"]["event_id"] == notice_id and data["notice"]["delivery_state"] == "PENDING",
            "separate subscription oracle differs from setup raw notice")
    own = {"status": FULL if relevant else UNAVAILABLE, "job_id": f.JOB, "notice_id": notice_id,
           "job_status": "pending", "authorizes_action": False}
    if relevant:
        details = {"historical_completion": {"status": "historical", "receipt": historical},
                   "current_cut": current["cut"], "current_proof": current, "changed_source": current["required"][0]}
    else:
        details = {"message": MESSAGE}
    expected_payload = {**own, **details}
    payload_frame = wire(expected_payload) + b"\n"
    record = {"schema": HOST_SCHEMA, "scope": asdict(scope), "review": f.ROOT, "dependency": f.LEAF,
              "producer": f.OWNER, "job_id": f.JOB, "notice_id": notice_id, "historical_cut": historical["cut"],
              "current_cut": current["cut"], "historical_receipt_sha256": historical["receipt_sha256"],
              "current_receipt_sha256": current["receipt_sha256"], "wire_sha256": sha(payload_frame),
              "source_text": {**h_sources, **c_sources} if relevant else {}}
    host = work / (label + "-receiver-enrollment.json")
    host_pin = f.stamp(host, record)
    expected_view = {**expected_payload, "schema": VIEW, "scope": asdict(scope), "review": f.ROOT, "evidence_only": True}
    if relevant:
        expected_view["source_byte_ranges_independently_checked"] = True
    return {"path": host, "pin": host_pin, "record": record, "wire": payload_frame, "view": expected_view}


def flags(values):
    return [x for k, v in values.items() for x in ("--" + k, str(v))]


def invoke(work, module, argv, *, stdin=None):
    profile, env = race.props(work, "reader")
    result = subprocess.run(["/usr/bin/sandbox-exec", "-p", profile, sys.executable, "-B", "-m", module, *argv],
                            capture_output=True, cwd=REPO, env=env, check=False, timeout=15,
                            stdin=subprocess.DEVNULL if stdin is None else stdin)
    require(not result.stderr, "measured offline subprocess emitted stderr")
    return result.returncode, result.stdout


def pickup(work, fixture, frozen):
    e, e_sha = fixture["enrollment"]
    status, output = invoke(work, PICKUP, flags({"enrollment": e, "enrollment-sha256": e_sha,
        "frontier-sha256": fixture["frontier_pin"], **asdict(fixture["scope"]), "review": f.ROOT, "job-id": f.JOB}))
    require(status == 0 and output == frozen["wire"] and sha(output) == frozen["record"]["wire_sha256"]
            and output.endswith(b"\n") and not output.endswith(b"\n\n"),
            "actual producer differs from independently pre-enrolled complete framed bytes")
    return status, output


def receive(work, frozen, frame, *, refusal=False):
    # Anonymous read-only spool outside the protected corpus. There is
    # no write-open descriptor during the child; pread does not alter offset.
    with tempfile.TemporaryDirectory(prefix="og-handoff-spool-") as scratch:
        path = Path(scratch) / "incoming"
        with path.open("xb") as writer:
            writer.write(frame)
        with path.open("rb", buffering=0) as stdin:
            path.unlink()
            fd = stdin.fileno()
            held = os.pread(fd, len(frame) + 1, 0)
            require(held == frame and sha(held) == sha(frame) and os.lseek(fd, 0, os.SEEK_CUR) == 0,
                    "spool did not preserve the exact complete frame in read-only stdin")
            status, output = invoke(work, RECEIVER, flags({"enrollment": frozen["path"],
                                                          "enrollment-sha256": frozen["pin"]}), stdin=stdin)
            consumed_offset = os.lseek(fd, 0, os.SEEK_CUR)
            require(consumed_offset == len(frame), "actual receiver did not consume the full bounded input")
    expected = REFUSAL if refusal else frozen["view"]
    require(status == (2 if refusal else 0) and output == wire(expected),
            "actual receiver response differs from exactly expected view or generic refusal")
    if refusal:
        require(b"notice_id" not in output and b"job_id" not in output and b"scope" not in output,
                "refusal leaked binding")
    return {"exit": status, "status": expected["status"], "stdout_bytes": len(output),
            "receiver_stdin_final_offset": consumed_offset, "read_only_spool_sha_matched_frame": True}


async def run(work, *, include_frame_pins):
    require(sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(), "macOS kernel boundary required")
    check_code()
    (work / "home").mkdir(mode=0o700)
    exact = await f.prepare(work, "enrolled-c3", TARGET)
    later = await f.prepare(work, "distinct-published-c4", TARGET, advance="same")
    foreign = await f.prepare(work, "separate-other-book", FOREIGN)
    lag = await f.prepare(work, "committed-c4-pointer-still-c3", TARGET)
    pub_path = lag["writer"].with_name(registry.PUBLICATION)
    prior_pointer = pub_path.read_bytes()
    require(f.source(lag)["packet"] == lag["c3"], "lag control did not begin at a readable exact C3")
    committed_c4, _ = f.stage(lag["writer"], TARGET, 3)
    require(committed_c4 == later["cuts"][3] and pub_path.read_bytes() == prior_pointer
            and f.source(lag) == {"schema": native.READ_SCHEMA, "status": "PUBLICATION_LAG",
                                  "authorizes_action": False, "packet": None},
            "new committed C4 did not leave genuine publication lag at the byte-exact C3 pointer")
    future, _ = material(TARGET, 3, later["cuts"][3])
    stock_c4 = f.source(later)
    require(stock_c4["status"] == "RESOLVED" and stock_c4["packet"] == future
            and future["receipt_sha256"] != later["c3"]["receipt_sha256"]
            and [x["quote"] for x in future["required"]] == [x["quote"] for x in later["c3"]["required"]],
            "later control must publish a distinct exact same-visible-word C4, not a synthetic status")
    require(f.source(foreign)["packet"] == foreign["c3"]
            and [x["quote"] for x in foreign["c3"]["required"]] == [x["quote"] for x in exact["c3"]["required"]]
            and foreign["c3"]["cut"]["committed_seq"] == exact["c3"]["cut"]["committed_seq"]
            and foreign["c3"]["receipt_sha256"] != exact["c3"]["receipt_sha256"],
            "foreign control not independently valid at same sequence and visible values")
    target_cfg = freeze(work, "target", exact, True)
    later_cfg = freeze(work, "later", later, False)
    foreign_cfg = freeze(work, "foreign", foreign, True)
    lag_cfg = freeze(work, "lag", lag, False)
    require(target_cfg["record"]["job_id"] == foreign_cfg["record"]["job_id"]
            and target_cfg["record"]["notice_id"] != foreign_cfg["record"]["notice_id"]
            and target_cfg["record"]["wire_sha256"] != foreign_cfg["record"]["wire_sha256"],
            "foreign fixture must collide only on textual job name")
    before = inventory(work)
    observed, raw_pins = {}, {}
    for label, data, config in (("exact_C3", exact, target_cfg), ("later_C4", later, later_cfg),
                                ("foreign_same_job_text", foreign, foreign_cfg), ("publication_lag_C4", lag, lag_cfg)):
        good_exit, exact_frame = pickup(work, data, config)
        outcome = receive(work, config, exact_frame)
        observed[label] = {"pickup_exit": good_exit, "pickup_frame_bytes": len(exact_frame),
                           "whole_frame_including_single_lf_matched_frozen_pin": True, "receiver": outcome}
        raw_pins[label] = {"before_producer_expected_frame_sha256": config["record"]["wire_sha256"],
                           "actual_pickup_stdout_sha256": sha(exact_frame),
                           "receiver_enrollment_sha256": config["pin"]}
        if label == "exact_C3":
            require(config["view"]["historical_completion"]["status"] == "historical"
                    and config["view"]["current_proof"]["cut"] == config["view"]["current_cut"]
                    and config["view"]["source_byte_ranges_independently_checked"] is True
                    and config["view"]["changed_source"] == config["view"]["current_proof"]["required"][0],
                    "typed evidence display lost a cut or original span")
            observed[label]["removed_final_lf_receiver"] = receive(work, target_cfg, exact_frame[:-1], refusal=True)
        elif label in ("later_C4", "publication_lag_C4"):
            require(not {"historical_completion", "current_cut", "current_proof", "changed_source"} & config["view"].keys()
                    and config["view"]["job_status"] == "pending", "unavailable used historical fallback")
        else:
            observed[label]["wrong_enrollment_receiver"] = receive(work, target_cfg, exact_frame, refusal=True)
        require(inventory(work) == before, "measured child changed a job, source, inbox or fixture file")
    answer = {"schema": "og.system-one-pickup-framed-handoff.author-observation/v1", "base": BASE,
              "synthetic_only": True, "producer_processes": 4, "receiver_processes": 6,
              "measured_operating_boundary": "kernel denied network and file writes to both CLI modules",
              "host_enrollment_and_wire_pins_frozen_before_all_measured_producers": True,
              "valid_frames_passed_without_normalizing_or_extracting_fields": True,
              "historical_and_current_receipts_recomputed_from_four_independent_full_originals": True,
              "fixture_job_inbox_source_and_other_bytes_unchanged": True,
              "later_same_visible_words_do_not_supply_pending_old_cut": True,
              "stock_read_witnessed_genuine_C4_lag_behind_retained_C3_pointer": True,
              "foreign_valid_own_enrollment_not_target": True, "authorizes_action": False, "native_join": False,
              "accepted_module_pins": EXPECTED_SOURCE_PINS, "cases": observed}
    if include_frame_pins:
        answer["fixture_specific_frame_pins"] = raw_pins
    return answer


def main():
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--include-frame-pins", action="store_true", help="emit exact instance-dependent frozen and observed digests")
    opts = p.parse_args()
    with tempfile.TemporaryDirectory(prefix="og-pickup-framed-handoff-") as tmp:
        answer = asyncio.run(run(Path(tmp).resolve(), include_frame_pins=opts.include_frame_pins))
    print(json.dumps(answer, sort_keys=True, indent=2))


if __name__ == "__main__":
    main()
