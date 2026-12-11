"""Run only the independently pinned offline receiving matrix."""
import json
from pathlib import Path
import stat
import subprocess
import sys
import tempfile

from .fixture import cases, frozen, sha

CANDIDATE = "af8a5e5495cfa061e72c06fae7573749a8442146"
SOURCE_SHA256 = "af1cb8ed6d892a6847a661372e77159d2bb094440fa0dd2a97b0e07931dced52"
HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
AUTHOR = Path("research/system_one_pickup_receive/receive.py")
CLI = "research.system_one_pickup_receive.receive"
PROFILE = "(version 1)(allow default)(deny network*)(deny file-write*)"
KNOWN = {"VERIFIED_PICKUP", "CURRENT_EVIDENCE_UNAVAILABLE", "WITHHELD_UNVERIFIED"}


def snapshot(root):
    names = [root, *sorted(root.rglob("*"))]
    census = {}
    for p in names:
        i = p.lstat()
        content = sha(p.read_bytes()) if stat.S_ISREG(i.st_mode) else None
        census[str(p.relative_to(root))] = (
            content, i.st_dev, i.st_ino, i.st_mode, i.st_uid, i.st_gid, i.st_mtime_ns, i.st_nlink,
        )
    return census


def run():
    if sys.platform != "darwin" or not Path("/usr/bin/sandbox-exec").is_file():
        raise RuntimeError("macOS kernel no-write/no-network sandbox required")
    if sha((REPO / AUTHOR).read_bytes()) != SOURCE_SHA256:
        raise RuntimeError("use only exact candidate receiving CLI")
    frozen_bytes = (HERE / "gold.json").read_bytes()
    if json.loads(frozen_bytes) != frozen():
        raise RuntimeError("fixture bytes differ from preregistered expected pins")
    values = cases()
    outcomes = {}
    with tempfile.TemporaryDirectory(prefix="og-independent-receiving-") as tmp:
        root = Path(tmp).resolve()
        home = root / "home"
        home.mkdir(mode=0o700)
        enrollments = root / "recipient-enrollments"
        enrollments.mkdir(mode=0o700)
        for name, f in values.items():
            (enrollments / (name + ".json")).write_bytes(f["enrollment"])
        before = snapshot(root)
        env = {"HOME": str(home), "TMPDIR": str(root), "PATH": "/usr/bin:/bin",
               "PYTHONDONTWRITEBYTECODE": "1"}
        for name, f in values.items():
            enrollment = enrollments / (name + ".json")
            ran = subprocess.run(
                ["/usr/bin/sandbox-exec", "-p", PROFILE, sys.executable, "-B", "-m", CLI,
                 "--enrollment", str(enrollment), "--enrollment-sha256", f["host_pin"]],
                input=f["raw"], capture_output=True, timeout=8, check=False, cwd=REPO, env=env,
            )
            stable = snapshot(root) == before
            try:
                output = json.loads(ran.stdout)
                view = output.get("status")
                if not isinstance(view, str) or view not in KNOWN:
                    view = "UNEXPECTED_DISPOSITION"
            except (ValueError, TypeError, AttributeError):
                view = "UNPARSEABLE_DISPOSITION"
            bounds = {"exit": ran.returncode, "stdout_bytes": len(ran.stdout),
                      "stdout_sha256": sha(ran.stdout), "stderr_bytes": len(ran.stderr),
                      "status": view, "files_metadata_and_bytes_unchanged": stable,
                      "exact_expected_exit_and_bytes": ran.returncode == f["exit"] and ran.stdout == f["response"]}
            if bounds["exact_expected_exit_and_bytes"] and view == "VERIFIED_PICKUP":
                bounds["current_source_byte_ranges"] = [
                    [row["start"], row["end"], row["quote"]] for row in output["current_proof"]["required"]
                ]
                bounds["historical_source_visible_only_in_typed_section"] = (
                    output["historical_completion"]["status"] == "historical"
                )
                bounds["changed_source_exact_current_leaf"] = (
                    output["changed_source"] == output["current_proof"]["required"][0]
                )
                bounds["evidence_only_no_authority"] = (
                    output["evidence_only"] is True and output["authorizes_action"] is False
                )
            if bounds["exact_expected_exit_and_bytes"] and view == "CURRENT_EVIDENCE_UNAVAILABLE":
                bounds["pending_without_proof_or_history"] = output["job_status"] == "pending" and all(
                    k not in output for k in ("current_cut", "current_proof", "changed_source", "historical_completion")
                )
            outcomes[name] = bounds
    accepted = all(row["files_metadata_and_bytes_unchanged"] and not row["stderr_bytes"]
                   and row["exact_expected_exit_and_bytes"] for row in outcomes.values())
    by_status = {code: sum(r["status"] == code for r in outcomes.values()) for code in sorted(KNOWN)}
    return {
        "candidate_sha": CANDIDATE,
        "receiver_source_sha256": SOURCE_SHA256,
        "frozen_independent_gold_sha256": sha(frozen_bytes),
        "actual_fresh_receiver_processes": len(outcomes),
        "observed_by_disposition": by_status,
        "boundary": "synthetic offline stdin and independently supplied exact host pins; no pickup process",
        "observer": "macOS kernel deny network and file write; independent fixture census before/after each",
        "fixture_file_inventory_entries": len(before),
        "cases": outcomes,
        "verdict": "PASS" if accepted else "FAILED",
    }


if __name__ == "__main__":
    report = run()
    print(json.dumps(report, ensure_ascii=False, sort_keys=True, indent=2))
    raise SystemExit(0 if report["verdict"] == "PASS" else 1)
