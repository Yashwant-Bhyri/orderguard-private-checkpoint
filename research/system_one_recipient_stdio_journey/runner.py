"""Measure actual isolated portable recipient without re-running older suites."""
import argparse
from concurrent.futures import ThreadPoolExecutor
import json
import os
from pathlib import Path
import stat
import subprocess
import sys
import tempfile

from .fixture import DISPLAY, OK, UNAVAILABLE, WITHHELD, freeze, matrix, sha, wire

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
UP = "research.system_one_pickup_receive.receive"
UP_SHA = "af1cb8ed6d892a6847a661372e77159d2bb094440fa0dd2a97b0e07931dced52"
SCRIPT = REPO / "research/system_one_recipient_stdio/recipient.py"
EXPECTED_REFUSAL = wire({"status": WITHHELD, "authorizes_action": False})


def need(ok, message):
    if not ok:
        raise AssertionError(message)


def inventory(work):
    state = {}
    for p in [work, *work.rglob("*")]:
        s = p.lstat()
        content = sha(p.read_bytes()) if stat.S_ISREG(s.st_mode) else None
        state[str(p.relative_to(work))] = (content, s.st_dev, s.st_ino, s.st_mode,
                                         s.st_mtime_ns, s.st_uid, s.st_gid, s.st_nlink)
    return state


def command(work, *args, barred=()):
    restrictions = "".join("(deny file-read* (subpath " + json.dumps(str(p)) + "))" for p in barred)
    profile = "(version 1)(allow default)(deny network*)(deny file-write*)" + restrictions
    env = {"HOME": str(work / "home"), "TMPDIR": str(work), "PATH": "/usr/bin:/bin", "PYTHONDONTWRITEBYTECODE": "1"}
    return ["/usr/bin/sandbox-exec", "-p", profile, sys.executable, *map(str, args)], env


def call_upstream(work, case, expected, read_path, barred):
    flags = ("-B", "-m", UP, "--enrollment", read_path, "--enrollment-sha256", sha(expected["enrollment"]))
    cmd, env = command(work, *flags, barred=barred)
    ran = subprocess.run(cmd, input=expected["input"], capture_output=True, timeout=10, check=False, cwd=REPO, env=env)
    return ran, {
        "exit": ran.returncode, "stderr_bytes": len(ran.stderr), "actual_stdout_bytes": len(ran.stdout),
        "actual_stdout_sha256": sha(ran.stdout), "actual_matches_fully_frozen_expected_no_lf": (
            ran.stdout == expected["output"] and not ran.stdout.endswith(b"\n")),
    }


def drain(fd):
    with os.fdopen(fd, "rb") as stream:
        raw = stream.read(131073)
        if len(raw) == 131073:
            raise AssertionError("unexpected oversized child trace/spool capture")
        return raw


def call_recipient(work, path, case, raw, barred):
    with tempfile.NamedTemporaryFile(dir=work.parent, prefix="opaque-stdio-", delete=False) as output:
        reference = Path(output.name)
        output.write(raw)
    stdin_fd = os.open(reference, os.O_RDONLY)
    reference.unlink()
    pre = os.pread(stdin_fd, len(raw) + 1, 0)
    initial = os.lseek(stdin_fd, 0, os.SEEK_CUR)
    tracer, tracew = os.pipe()
    ingressr, ingressw = os.pipe()
    cmd, env = command(work, "-I", "-B", SCRIPT, "--enrollment", path, "--enrollment-sha256", case["pin"],
                       "--run-id", case["run_id"], "--trace-fd", tracew, "--accepted-ingress-fd", ingressw,
                       barred=barred)
    try:
        try:
            proc = subprocess.Popen(cmd, cwd=REPO, env=env, stdin=stdin_fd,
                                    stdout=subprocess.PIPE, stderr=subprocess.PIPE, pass_fds=(tracew, ingressw))
        except BaseException:
            os.close(tracer)
            os.close(ingressr)
            raise
        finally:
            os.close(tracew)
            os.close(ingressw)
        with ThreadPoolExecutor(max_workers=2) as pool:
            trace_task, ingress_task = pool.submit(drain, tracer), pool.submit(drain, ingressr)
            try:
                out, err = proc.communicate(timeout=10)
            except subprocess.TimeoutExpired:
                proc.kill()
                proc.communicate()
                raise
            trace, ingress = trace_task.result(timeout=3), ingress_task.result(timeout=3)
        end = os.lseek(stdin_fd, 0, os.SEEK_CUR)
        post = os.pread(stdin_fd, len(raw) + 1, 0)
    finally:
        os.close(stdin_fd)
    try:
        receipt = json.loads(trace) if trace else None
    except (ValueError, TypeError):
        receipt = {"unexpected": True}
    expected_trace = {"run_id": case["run_id"], "bytes_read": len(raw), "input_sha256": sha(raw)}
    bound = receipt == expected_trace
    exact_status = proc.returncode == case["exit"] and out == case["exact_stdout"]
    report = {
        "exit": proc.returncode, "stdout_bytes": len(out), "stderr_bytes": len(err), "same_child_match_exact_exit_and_stdout": exact_status,
        "same_child_trace_full_input_matches_digest_count_and_run_id": bound,
        "trace_present": bool(trace), "stdin_initial_offset": initial, "stdin_final_offset": end, "actual_input_bytes": len(raw),
        "parent_stdin_pread_matches_stable_exact_supplied": pre == post == raw and raw == case["stdin"],
        "accepted_private_bytes_equal_full_expected_and_actual": bool(ingress) and ingress == raw == case["stdin"],
        "accepted_private_output_bytes": len(ingress),
    }
    if exact_status:
        view = json.loads(out)
        status = report["disposition"] = view["status"]
        if status != WITHHELD:
            report["confirmed_expected_fresh_run_id"] = case["run_id"] if bound else None
            report["declared_evidence_only_unauthorized_pending"] = (
                view["schema"] == DISPLAY and view["evidence_only"] is True and view["authorizes_action"] is False
                and view["job_status"] == "pending"
            )
            report["no_history_section_or_value"] = "historical_completion" not in view and b"26 labels" not in out
            if status == OK:
                report["verified_current_ranges"] = [[row["start"], row["end"], row["quote"]] for row in view["required"]]
            elif status == UNAVAILABLE:
                report["unavailable_without_current_cut_value_or_proof"] = all(
                    name not in view for name in ("current_cut", "current_proof", "required", "changed_source")
                )
        else:
            report["fixed_generic_refusal_no_identifiers_or_content"] = out == EXPECTED_REFUSAL
    # Refusals may happen before the child reads stdin; never treat bytes made
    # available or a refused trace as acceptance, and never persist raw denial bytes.
    okay = (report["same_child_match_exact_exit_and_stdout"] and not err and
            report["parent_stdin_pread_matches_stable_exact_supplied"] and initial == 0)
    if case["exit"] == 0:
        okay = (okay and bound and end == len(raw) and report["accepted_private_bytes_equal_full_expected_and_actual"]
                and report.get("declared_evidence_only_unauthorized_pending") and report.get("no_history_section_or_value"))
    else:
        okay = okay and not ingress and (not trace or bound)
    report["verdict"] = "PASS" if okay else "FAILED"
    return report


def prepare(work, up, cases):
    # Deliberate decoys would disclose content if a downstream component
    # fell back. The final profile denies these entire subtrees.
    blocked = [work / name for name in ("history", "source-vault", "fallback")]
    for path in [work / "home", *blocked]:
        path.mkdir(mode=0o700)
    for path in blocked:
        (path / "fictional.txt").write_text("Would leak historical count 26 labels. Not current.")
    upstream_root, recipient_root = work / "upstream", work / "recipient"
    for path in (upstream_root, recipient_root):
        path.mkdir(mode=0o700)
    upstream, recipient = {}, {}
    for dirpath, specs, field, dest in ((upstream_root, up, "enrollment", upstream),
                                          (recipient_root, cases, "host", recipient)):
        for name, spec in specs.items():
            sub = dirpath / name
            sub.mkdir(mode=0o700)
            fname = sub / "enrollment.json"
            fname.write_bytes(spec[field])
            dest[name] = fname
    return upstream_root, recipient_root, blocked, upstream, recipient


def run(candidate_sha, candidate_source_pin):
    need(sys.platform == "darwin" and Path("/usr/bin/sandbox-exec").is_file(), "macOS kernel sandbox required")
    need(sha((REPO / (UP.replace(".", "/") + ".py")).read_bytes()) == UP_SHA, "wrong accepted upstream bytes")
    need(sha(SCRIPT.read_bytes()) == candidate_source_pin, "wrong exact candidate source bytes")
    gold = (HERE / "gold.json").read_bytes()
    need(json.loads(gold) == freeze(), "fixture differs from pre-execution frozen independent bits")
    up, cases = matrix()
    need(up["exact"]["expected_view"]["current_proof"]["required"][0]["quote"] ==
         up["peer"]["expected_view"]["current_proof"]["required"][0]["quote"] and
         up["exact"]["expected_view"]["scope"] != up["peer"]["expected_view"]["scope"],
         "same wording foreign scope control not established")
    with tempfile.TemporaryDirectory(prefix="og-linen-recipient-") as d:
        work = Path(d).resolve() / "fixture"
        work.mkdir(mode=0o700)
        ups, receives, blocked, upfiles, rfiles = prepare(work, up, cases)
        frozen = inventory(work)
        upstream, delivered = {}, {}
        for name, spec in up.items():
            barred = [receives, *blocked, *(item.parent for k, item in upfiles.items() if k != name)]
            arrived, record = call_upstream(work, name, spec, upfiles[name], barred)
            record["files_unchanged"] = inventory(work) == frozen
            record["verdict"] = ("PASS" if arrived.returncode == 0 and not arrived.stderr and record["files_unchanged"]
                                 and record["actual_matches_fully_frozen_expected_no_lf"] else "FAILED")
            upstream[name] = record
            delivered[name] = arrived.stdout
        recipients = {}
        for name, case in cases.items():
            raw = delivered[case["source"]]
            if case["transform"] is not None:
                raw = case["transform"](raw)
            barred = [ups, *blocked, *(item.parent for k, item in rfiles.items() if k != name)]
            result = call_recipient(work, rfiles[name], case, raw, barred)
            result["files_unchanged"] = inventory(work) == frozen
            if not result["files_unchanged"]:
                result["verdict"] = "FAILED"
            recipients[name] = result
    return {"candidate_sha": candidate_sha, "candidate_source_sha256": candidate_source_pin,
            "accepted_upstream_source_sha256": UP_SHA, "frozen_gold_sha256": sha(gold),
            "actual_upstream_processes": len(upstream), "actual_recipient_processes": len(recipients),
            "filesystem_inventory_entries_checked_per_child": len(frozen),
            "fixture_read_policy": "only named own enrollment and inherited stdin, all other synthetic input roots denied",
            "observer_kernel_denies_network_and_filesystem_writes": True,
            "actual_accepted_upstream_outputs": upstream, "recipient": recipients,
            "verdict": "PASS" if all(row["verdict"] == "PASS" for row in (*upstream.values(), *recipients.values())) else "FAILED"}


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--candidate-sha", required=True)
    parser.add_argument("--candidate-source-sha256", required=True)
    args = parser.parse_args()
    report = run(args.candidate_sha, args.candidate_source_sha256)
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))
    raise SystemExit(0 if report["verdict"] == "PASS" else 1)
