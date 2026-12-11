"""Actual pinned OpenCode matrix, assessed against independent predeclared data."""
import json
from pathlib import Path
import stat
import subprocess
import sys
import tempfile

from .fixture import GAP, VERIFIED, freeze, matrix, sha, wire

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
CANDIDATE_SHA = "00493f5773a625eaa45c8f36e25d17fe6f41948c"
AUTH = REPO / "research/system_one_recipient_opencode"
PINS = {
    AUTH / "run.py": "30b9343062971fe89542bad04357de75b3c97f630d009c8f546d8627e7392b97",
    AUTH / "adapter.mjs": "2e6011fb3e70198a42f1ef0e48f5f5908f5555c5e231f8ffaa34ad42a2c8c892",
    AUTH / "bridge.py": "7692ce0cee1a5a55d4d37f95d04306e43339ed75df7c3f9ea2eacdbdc68cc524",
    AUTH / "tool.py": "80379cb1d6bc0557dea19013acbceb27edbba03e2882c3ae59bf745de76a55c8",
    Path("/opt/homebrew/bin/opencode"): "4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422",
    REPO / "research/system_one_recipient_stdio/recipient.py": "2abde600900ab9a57b6f93f1f5468a15826257d1851d2ff7008368de9eb753f7",
}
ALLOWED_CHILDREN = {"complete": 0, "explicit_unavailable": 0, "foreign_own": 0,
                    "foreign_bytes_pinned_against_target": 2}


def snapshot(root):
    out = {}
    for p in [root, *root.rglob("*")]:
        row = p.lstat()
        out[str(p.relative_to(root))] = (row.st_dev, row.st_ino, row.st_uid, row.st_gid, row.st_nlink,
                                       row.st_mode, row.st_mtime_ns,
                                       sha(p.read_bytes()) if stat.S_ISREG(row.st_mode) else None)
    return out


def checks(label, case, result):
    statuses = {"shape": (result["schema"] == "og.offline-opencode-view-transport/v1" and
                         result["run_id"] == case["run_id"] and result["mode"] == case["mode"]
                         and result["native_calls"] == 1 and result["sessions"] == 1),
                "kernel_network_policy_test_seen": result["kernel_loopback_denied"] is True}
    stages = result["stages"]
    mode = case["mode"]
    ids = set()
    tickets = set()
    filtered = []
    expected_hash = sha(case["frame"])
    if mode == "retained":
        statuses["phase_count_order"] = [s["phase"] for s in stages] == ["seed", "retained"]
        statuses["real_new_process_for_retained"] = len({s["host_process_pid"] for s in stages}) == 2
    else:
        statuses["phase_count_order"] = [s["phase"] for s in stages] == [mode]
    for s in stages:
        phase, child = s["phase"], s["recipient"]
        ticket = s["ticket"]
        if ticket in tickets:
            statuses["duplicate_ticket"] = False
        tickets.add(ticket)
        fresh = set(s["native_call_ids"])
        seen = set(s["callback_seen_tool_call_ids"])
        wanted = ("wrong" + ticket) if phase == "wrong-call" else ticket
        known_roles = s["callback_role"] == "tool" and s["callback_tool"] == "fixture_view"
        exact = {"callback_marks_real_tool_role": known_roles}
        expected_child = label in ALLOWED_CHILDREN and phase == "deliver"
        exact["expected_child_boundary"] = bool(child) is expected_child
        exact["two_callbacks_accept_or_new_control_one_after_restart"] = s["callbacks"] == (1 if phase == "retained" else 2)
        if phase == "retained":
            exact["old_native_id_seen_but_no_new_call"] = (
                not fresh and ids and seen == ids and s["new_native_calls"] == 0 and
                s["retained_results_visible"] == 1 and s["observed_matching_fresh_parts"] == 0
            )
        else:
            exact["independent_fresh_expected_native_id"] = fresh == {wanted} and seen == {wanted} and s["new_native_calls"] == 1
            exact["expected_callback_fresh_tool_id"] = s["observed_matching_fresh_parts"] == (0 if phase == "wrong-call" else 1)
            if phase in ("deliver", "seed", "wrong-call"):
                exact["actual_native_output_equals_fixed_frame_digest"] = s["native_output_sha256"] == expected_hash
            if phase in ("seed", "deliver"):
                exact["actual_callback_hash_and_length_equal_fixed_frame"] = (
                    s["callback_body_sha256"] == expected_hash and s["callback_body_bytes"] == len(case["frame"])
                )
            if phase == "missing":
                missing = b"NO-ENROLLED-VIEW"
                exact["runtime_saw_no_enrolled_view_not_unavailable"] = (
                    s["callback_body_sha256"] == s["native_output_sha256"] == sha(missing)
                    and s["callback_body_bytes"] == len(missing) and not child
                )
            if phase == "ambiguous":
                exact["ambiguous_not_treated_as_one_complete_current"] = (
                    s["native_output_sha256"] != expected_hash and
                    s["callback_body_sha256"] != expected_hash and not child
                )
        ids |= fresh
        display = s["display"]
        exact["actual_visible_display_equals_independent_oracle"] = wire(display) == wire(case["display"])
        if child:
            expected_exit = ALLOWED_CHILDREN[label]
            exact["child_same_run_full_ingress_exit_and_stdout"] = (
                child["run_id"] == case["run_id"] and child["exit"] == expected_exit
                and child["ingress"] == {"run_id": case["run_id"], "bytes_read": len(case["frame"]), "input_sha256": expected_hash}
                and child["stdout_sha256"] == sha(wire(case["display"]))
                and wire(child["display"]) == wire(case["display"]) and child["pid"] != s["host_process_pid"]
                and child["accepted_ingress_equal"] is (expected_exit == 0)
            )
        row = {"phase": phase, "native_calls": s["new_native_calls"], "native_callbacks": s["callbacks"],
               "callback_bytes": s["callback_body_bytes"], "actual_recipient_child": bool(child),
               "actual_recipient_exit": None if not child else child["exit"], "visible_status": display["status"],
               "checks": exact}
        if display["status"] == VERIFIED and exact["actual_visible_display_equals_independent_oracle"]:
            row["actual_current_ranges"] = [[r["start"], r["end"], r["quote"]] for r in display["required"]]
        if display["status"] == GAP:
            row["explicit_pending_unavailable_no_history_or_proof"] = (
                display["job_status"] == "pending" and not ({"historical_completion", "required", "current_cut"} & display.keys())
            )
        filtered.append(row)
    passed = all(statuses.values()) and all(all(s["checks"].values()) for s in filtered)
    return {"status_checks": statuses, "stages": filtered, "verdict": "PASS" if passed else "FAILED"}


def run():
    need = lambda ok, msg: None if ok else (_ for _ in ()).throw(RuntimeError(msg))
    for f, pin in PINS.items():
        need(sha(f.read_bytes()) == pin, "wrong exact component: " + f.name)
    gold = (HERE / "gold.json").read_bytes()
    need(json.loads(gold) == freeze(), "independent frames not equal to predeclared pins")
    cases = matrix()
    observed = {}
    with tempfile.TemporaryDirectory(prefix="og-pear-independent-") as tmp:
        work = Path(tmp).resolve()
        fr = work / "frozen"
        fr.mkdir()
        engine = work / "scratch"
        engine.mkdir()
        home = work / "home"
        home.mkdir()
        inputs = {}
        for name, case in cases.items():
            frame_file, enroll = fr / (name + ".frame"), fr / (name + ".enrolled")
            frame_file.write_bytes(case["frame"])
            enroll.write_bytes(case["enrollment"])
            inputs[name] = (frame_file, enroll)
        initial = snapshot(fr)
        env = {"HOME": str(home), "TMPDIR": str(engine), "PATH": "/opt/homebrew/bin:/usr/bin:/bin",
               "LANG": "en_US.UTF-8", "TZ": "UTC", "PYTHONDONTWRITEBYTECODE": "1"}
        for name, case in cases.items():
            frame, enroll = inputs[name]
            command = [sys.executable, "-B", str(AUTH / "run.py"), "--frame", str(frame), "--frame-sha256", sha(case["frame"]),
                       "--enrollment", str(enroll), "--enrollment-sha256", sha(case["enrollment"]),
                       "--run-id", case["run_id"], "--mode", case["mode"]]
            try:
                r = subprocess.run(command, env=env, cwd=REPO, capture_output=True, timeout=110, check=False)
                if r.returncode == 0:
                    record = checks(name, case, json.loads(r.stdout))
                else:
                    # Preserve exact hash and final exception text, never raw fixture input.
                    lines = r.stderr.decode("utf-8", errors="replace").splitlines()
                    record = {"verdict": "FAILED", "process_exit": r.returncode,
                              "stderr_sha256": sha(r.stderr), "last_error": lines[-1][:260] if lines else None}
                record["process_exit"] = r.returncode
                record["stderr_bytes"] = len(r.stderr)
            except (ValueError, KeyError, TypeError, subprocess.TimeoutExpired) as exc:
                record = {"verdict": "FAILED", "process_failure_type": type(exc).__name__}
            record["independent_host_inputs_and_metadata_unchanged"] = snapshot(fr) == initial
            if not record["independent_host_inputs_and_metadata_unchanged"]:
                record["verdict"] = "FAILED"
            if any(engine.iterdir()):
                record["scratch_remaining_after_parent_exit"] = True
                record["verdict"] = "FAILED"
            observed[name] = record
    return {"author_candidate": CANDIDATE_SHA, "frozen_fixture_sha256": sha(gold),
            "cases": observed, "actual_outer_launches": len(observed),
            "actual_native_procs": sum(len(v.get("stages", [])) for v in observed.values()),
            "actual_native_tool_calls": sum(s["native_calls"] for v in observed.values() for s in v.get("stages", [])),
            "actual_native_callback_observations": sum(s["native_callbacks"] for v in observed.values() for s in v.get("stages", [])),
            "actual_recipient_children": sum(s["actual_recipient_child"] for v in observed.values() for s in v.get("stages", [])),
            "independent_fixture_entries_checked_per_invocation": len(initial),
            "network_and_file_write_boundary": "kernel no network; kernel runtime write exception confined to disposable scratch",
            "no_direct_zero_attempt_access_trace_claimed": True,
            "verdict": "PASS" if all(v["verdict"] == "PASS" for v in observed.values()) else "FAILED"}


if __name__ == "__main__":
    result = run()
    print(json.dumps(result, sort_keys=True, ensure_ascii=False, indent=2))
    raise SystemExit(0 if result["verdict"] == "PASS" else 1)
