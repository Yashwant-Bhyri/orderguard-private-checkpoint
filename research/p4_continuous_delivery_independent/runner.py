"""Independent assessment of an external plan against the exact whole-run CLI."""
import asyncio
import json
from pathlib import Path
import stat
import subprocess
import sys
import tempfile

from .fixture import freeze_plan, pin, wire

REPO = Path(__file__).resolve().parents[2]
CANDIDATE = "0bf939d6a50643bb47d067b40e6280b96719783a"
BASE = "7289165c628251eac8df0df22ca018711d04c6ef"
PINS = {
    "research/system_one_whole_handoff/run.py": "2535ba72cdc23d79176d055e9dd5b31bb051ac681496a1eed7bc16ce28fd4238",
    "research/system_one_whole_handoff/witness.py": "14961f123e74f117326d86d1b1f0940c23449303107d6b03e3912677df7d49c9",
    "research/p3_review_job_pickup/read.py": "b2b9575828be5bda692b0fc3f3aeeb848995126c9eb2d6e1cfc3b78e07b804f6",
    "research/system_one_pickup_receive/receive.py": "af1cb8ed6d892a6847a661372e77159d2bb094440fa0dd2a97b0e07931dced52",
    "research/system_one_recipient_opencode/run.py": "30b9343062971fe89542bad04357de75b3c97f630d009c8f546d8627e7392b97",
    "research/system_one_recipient_opencode/adapter.mjs": "2e6011fb3e70198a42f1ef0e48f5f5908f5555c5e231f8ffaa34ad42a2c8c892",
    "research/system_one_recipient_opencode/bridge.py": "7692ce0cee1a5a55d4d37f95d04306e43339ed75df7c3f9ea2eacdbdc68cc524",
    "research/system_one_recipient_opencode/tool.py": "80379cb1d6bc0557dea19013acbceb27edbba03e2882c3ae59bf745de76a55c8",
    "research/system_one_recipient_stdio/recipient.py": "2abde600900ab9a57b6f93f1f5468a15826257d1851d2ff7008368de9eb753f7",
    "/opt/homebrew/bin/opencode": "4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422",
}
K = ("measured_pickups", "measured_system_one_receivers", "measured_opencode_processes", "measured_portable_recipients",
     "separate_stock_source_witness_reads")


def census(root):
    rows = {}
    for p in [root, *root.rglob("*")]:
        s = p.lstat()
        rows[str(p.relative_to(root))] = (s.st_dev, s.st_ino, s.st_uid, s.st_gid, s.st_mode, s.st_nlink, s.st_mtime_ns,
                                         pin(p.read_bytes()) if stat.S_ISREG(s.st_mode) else None)
    return rows


def confirm(label, frozen, actual):
    known = frozen["current_packet"]["cut"]
    stock, a, b, n = (actual[k] for k in ("source_witness", "pickup", "system_one", "native"))
    c, d = n["recipient"], n["display"]
    raw, view, display = [frozen[k] for k in ("expected_pickup_frame", "expected_system_one_frame",
                                               "expected_terminal_display")]
    raw_pin, view_pin, display_pin = pin(raw), pin(view), pin(display)
    scope_binding = json.loads(display)
    checks = {
        "same_fresh_run_and_exact_scoped_pending_identity": actual["run_id"] == c["run_id"] == c["ingress"]["run_id"] ==
        frozen["run_id"] and d["scope"] == frozen["scope"] and d["notice_id"] == frozen["notice"] and
        d["job_id"] == scope_binding["job_id"] and d["review"] == scope_binding["review"] and
        d["job_status"] == "pending" and d["evidence_only"] is True and d["authorizes_action"] is False,
        "same_original_pre_advance_C3_pointer": stock["pointer_sha256"] == frozen["initial_C3_pointer_sha256"] and
        (stock["published_seq"], stock["published_head"]) == (known["committed_seq"], known["head_sha256"]),
        "stock_witness_about_exact_case": stock["status"] == frozen["stock_witness"],
        "whole_pickup_lf_framed_stdout_equals_frozen_and_full_S1_stdin": a["ends_in_lf"] is True and
        a["stdout_bytes"] == b["stdin_offset_after_read"] == len(raw) and a["stdout_sha256"] == raw_pin and
        b["stdin_exact_match"] is True,
        "actual_no_lf_S1_stdout_equals_native_callback_and_recipient_ingress": not b["ends_in_lf"] and
        b["stdout_bytes"] == n["callback_body_bytes"] == c["ingress"]["bytes_read"] == len(view) and
        b["stdout_sha256"] == n["native_output_sha256"] == n["callback_body_sha256"] == c["ingress"]["input_sha256"] ==
        view_pin and c["accepted_ingress_equal"] is True,
        "real_tool_callback_fresh_and_only_one_native_call": n["native_call_ids"] == n["callback_seen_tool_call_ids"] ==
        [n["ticket"]] and n["phase"] == "deliver" and n["new_native_calls"] == 1 and n["callbacks"] == 2 and
        n["callback_role"] == "tool" and n["callback_tool"] == "fixture_view" and n["observed_matching_fresh_parts"] == 1,
        "visible_terminal_exact_oracle_and_correlated_child_stdout_exit": wire(d) == wire(c["display"]) == display and
        c["stdout_sha256"] == display_pin and c["exit"] == 0,
        "one_process_for_each_measured_role_and_one_separate_stock_read": all(actual[k] == 1 for k in K) and
        len({a["pid"], b["pid"], n["host_process_pid"], c["pid"]}) == 4,
        "protected_inputs_unchanged_no_attempt_count_inferred": actual["protected_inventory_unchanged"] is True and
        actual["denied_operation_attempt_counts"] is None,
    }
    if label == "complete":
        checks["current_stock_proof_is_same_C3_with_exact_dual_ranges_and_separate_history_not_shown"] = (
            stock["packet_present"] is True and stock["published_seq"] == stock["writer_seq"] and
            stock["published_head"] == stock["writer_head"] and stock["receipt_sha256"] ==
            frozen["current_packet"]["receipt_sha256"] and d["current_cut"] == known and
            d["required"] == frozen["current_packet"]["required"] and b"18 L" not in wire(d)
        )
    else:
        checks["genuine_advanced_unpublished_lag_pending_no_old_or_current_proof"] = (
            stock["writer_seq"] > stock["published_seq"] and stock["writer_head"] != stock["published_head"] and
            stock["receipt_sha256"] is None and stock["packet_present"] is False and
            d["status"] == "CURRENT_EVIDENCE_UNAVAILABLE" and not
            ({"historical_completion", "current_cut", "current_proof", "required", "changed_source"} & d.keys())
        )
    return {"checks": checks, "verdict": "PASS" if all(checks.values()) else "FAILED",
            "expected_pickup_actual_capture_sha256": raw_pin, "expected_system_one_actual_callback_ingress_sha256": view_pin,
            "expected_terminal_actual_visible_sha256": display_pin,
            "pickup_bytes": len(raw), "system_one_bytes": len(view), "terminal_bytes": len(display),
            "status": d["status"], "callbacks": n["callbacks"], "measured": {k: actual[k] for k in K},
            "protected_inventory_entries": actual["protected_inventory_entries"],
            "stock_status": stock["status"], "stock_published_seq": stock["published_seq"],
            "stock_writer_seq": stock["writer_seq"],
            "current_ranges": [[r["start"], r["end"], r["quote"]] for r in d["required"]] if label == "complete" else []}


def run():
    for rel, expected in PINS.items():
        if pin((REPO / rel).read_bytes()) != expected:
            raise RuntimeError("unexpected exact executable bytes: " + rel)
    with tempfile.TemporaryDirectory(prefix="og-terrarium-whole-review-") as d:
        tmp = Path(d).resolve()
        protected = tmp / "protected"
        home = tmp / "launcher-home"
        protected.mkdir(mode=0o700)
        home.mkdir(mode=0o700)
        plan, plan_pin, fixtures = asyncio.run(freeze_plan(protected))
        before = census(protected)
        env = {"HOME": str(home), "TMPDIR": str(tmp), "PATH": "/opt/homebrew/bin:/usr/bin:/bin",
               "TZ": "UTC", "LANG": "en_US.UTF-8", "PYTHONDONTWRITEBYTECODE": "1"}
        command = [sys.executable, "-B", "-m", "research.system_one_whole_handoff.run", "--plan", str(plan),
                   "--plan-sha256", plan_pin]
        ran = subprocess.run(command, env=env, cwd=REPO, capture_output=True, timeout=140, check=False)
        stable = census(protected) == before
        report = {
            "candidate": CANDIDATE, "candidate_source_sha256": PINS["research/system_one_whole_handoff/run.py"], "base": BASE,
            "actual_composed_candidate_invocations": 1, "independent_fixture_census_entries": len(before),
            "independent_protected_fixture_bytes_and_metadata_unchanged": stable, "exit": ran.returncode,
            "stderr_bytes": len(ran.stderr), "denied_operation_attempt_counts": None,
            "fresh_setup_only_stock_witnesses": {label: spec["stock_witness"] for label, spec in fixtures.items()},
            "fixture_plan_sha256": plan_pin,
        }
        if ran.returncode:
            lines = ran.stderr.decode("utf-8", errors="replace").replace(str(tmp), "[fixture-root]").splitlines()
            return {**report, "verdict": "FAILED", "stderr_sha256": pin(ran.stderr),
                    "last_error": lines[-1][:360] if lines else None}
        try:
            observed = json.loads(ran.stdout)
            shape = (observed["schema"] == "og.whole-handoff.receipt/v1" and
                     observed["authorizes_action"] is observed["default_changed"] is False and
                     set(observed["arms"]) == set(fixtures))
            arms = {label: confirm(label, spec, observed["arms"][label]) for label, spec in fixtures.items()}
            self_contained = stable and shape and not ran.stderr and all(r["verdict"] == "PASS" for r in arms.values())
            return {**report, "arms": arms, "measured_stage_totals": {k: sum(r["measured"][k] for r in arms.values()) for k in K},
                    "native_callback_total": sum(r["callbacks"] for r in arms.values()),
                    "original_candidate_stdout_sha256": pin(ran.stdout),
                    "verdict": "PASS" if self_contained else "FAILED"}
        except (KeyError, TypeError, ValueError) as e:
            return {**report, "verdict": "FAILED", "receipt_parse_failure_type": type(e).__name__,
                    "original_candidate_stdout_sha256": pin(ran.stdout)}


if __name__ == "__main__":
    outcome = run()
    print(json.dumps(outcome, sort_keys=True, ensure_ascii=False, indent=2))
    raise SystemExit(0 if outcome["verdict"] == "PASS" else 1)
