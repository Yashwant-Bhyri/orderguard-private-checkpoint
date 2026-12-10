"""Disposable paper-only integration experiment. No host account or live service."""
import argparse
from copy import deepcopy
from datetime import datetime, timedelta, timezone
import re
import hashlib
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

HERE = Path(__file__).resolve().parent
REPO = HERE.parents[1]
PAPER_PIN = "27c66b030ecaab80948161d2283b668b94d9fedd"
MEMORY_PIN = "21d4a4b8c9bc19f294b75f60be10edc6df1f22d0"
SANDBOX = "/usr/bin/sandbox-exec"
LOOPBACK = '(version 1) (allow default) (deny network-outbound) (allow network-outbound (remote ip "localhost:*"))'
LABELS = ("target", "foreign", "sibling")


def need(condition, reason):
    if not condition:
        raise RuntimeError(reason)


def sha(data):
    return hashlib.sha256(data).hexdigest()


def child(argv, *, env, label):
    workdir = env["TMPDIR"]
    result = subprocess.run(argv, cwd=workdir, env=env, capture_output=True, timeout=180, check=False)
    if result.returncode != 0:
        try:
            code = json.loads(result.stdout).get("reason", "")
        except (ValueError, AttributeError):
            code = ""
        if not isinstance(code, str) or not re.fullmatch(r"[A-Z_]{1,96}", code):
            code = "UNAVAILABLE"
        raise RuntimeError(f"{label} exited {result.returncode}: {code}")
    return result.stdout


def local_file(root, value):
    path = Path(value)
    need(path.is_absolute() and path.resolve() == path and path.is_relative_to(root) and path.is_file(),
         "Fixture returned an unexpected file.")
    need(not any(Path(str(path) + suffix).exists() for suffix in (".lock", "-wal", "-shm", "-journal")),
         "Need a stopped, checkpointed ledger.")
    return path


def save_json(path, value):
    raw = json.dumps(value, ensure_ascii=False, sort_keys=True).encode()
    path.write_bytes(raw)
    return path, sha(raw)


def run():
    from network_boundary import verify_and_wrap

    need(sys.platform == "darwin" and Path(SANDBOX).is_file(), "Require the verified macOS sandbox.")
    node = shutil.which("node")
    need(node is not None, "Require existing Node and repository dependencies.")
    with tempfile.TemporaryDirectory(prefix="og-joined-paper-") as tmp:
        tmp = Path(tmp).resolve()
        home = tmp / "home"
        home.mkdir()
        env = {"HOME": str(home), "TMPDIR": str(tmp),
               "PATH": os.environ.get("PATH", "/opt/homebrew/bin:/usr/bin:/bin"),
               "PYTHONDONTWRITEBYTECODE": "1", "ORDERGUARD_DISABLE_LOCAL_ENV": "1",
               "OG_JOINED_FIXTURE_EXPIRY": (datetime.now(timezone.utc) + timedelta(minutes=15)).isoformat(timespec="milliseconds").replace("+00:00", "Z")}
        names = ("first", "second")
        manifests = [
            json.loads(child([SANDBOX, "-p", LOOPBACK, node, str(HERE / "stock_fixture.mjs"),
                              "--out", str(tmp / name)], env=env, label=f"stock {name}"))
            for name in names
        ]
        for manifest in manifests:
            need(manifest["schema"] == "og.joined.paper-stock-fixture/v1", "Unexpected stock manifest schema.")
            need(set(manifest["books"]) == set(LABELS), "Missing target or sibling control.")
        manifest_files = [save_json(tmp / (name + "-manifest.json"), entry)[0]
                          for name, entry in zip(names, manifests)]
        captures = [save_json(tmp / (name + "-capture.json"), entry["capture"])
                    for name, entry in zip(names, manifests)]
        ledgers = {
            (index, label): local_file(tmp / name, entry["books"][label]["ledger"])
            for index, (name, entry) in enumerate(zip(names, manifests))
            for label in LABELS
        }
        need(len(set(ledgers.values())) == 4
             and ledgers[0, "target"] == ledgers[0, "sibling"]
             and ledgers[1, "target"] == ledgers[1, "sibling"],
             "Same-book sibling and separate-run controls were not actually created.")
        oracle = [SANDBOX, "-p", "(version 1) (allow default) (deny network*)",
                  sys.executable, "-B", str(HERE / "verify_economics.py")]
        def snapshots(phase):
            outputs = [tmp / f"{name}-{phase}.json" for name in names]
            for path, out in zip(manifest_files, outputs):
                child(oracle + ["capture", "--manifest", str(path), "--out", str(out)],
                      env=env, label=f"economics {phase}")
            return outputs

        before = {key: sha(path.read_bytes()) for key, path in ledgers.items()}
        before_economics = snapshots("before")
        first, second = captures
        argv = [sys.executable, "-B", str(HERE / "memory_journey.py"), "--repo", str(REPO),
                "--capture", str(first[0]), "--sha256", first[1], "--producer-pin", PAPER_PIN,
                "--foreign-capture", str(second[0]), "--foreign-sha256", second[1]]
        argv, boundary = verify_and_wrap(argv, python_executable=sys.executable)
        evidence = json.loads(child(argv, env=env, label="joined Memory"))
        need(evidence["status"] == "JOINED_STOCK_HISTORICAL_IDENTITY_AND_FICTIONAL_MEMORY"
             and evidence["sibling_kind"] == "SAME_BOOK_INDEPENDENT_MEMORY_WRITER", "Joined positive missing.")
        for case in ("same_order_foreign_book", "same_order_same_book_other_generation"):
            control = evidence["stock_transplant_control"][case]
            need(control["own_scope_status"] == "STOCK_HISTORICAL_BINDING_MATCH"
                 and control["target_scope_status"] == "STOCK_BINDING_WITHHELD"
                 and control["target_binding"] is None
                 and control["mcp_invocations_attempted_before_refusal"] == 0,
                 "Foreign or separate-generation transplant was not withheld.")
        rejected = {}
        for title, real in (("same_book_other_review", manifests[0]["capture"]["accepted"]["C"]),
                            ("same_book_new_generation", manifests[1]["capture"]["accepted"]["A"])):
            wrong = deepcopy(manifests[0]["capture"])
            for key in ("stdout_base64", "stdout_sha256"):
                wrong["accepted"]["A"][key] = real[key]
            bad_path, bad_sha = save_json(tmp / (title + ".json"), wrong)
            probe = argv.copy()
            probe[probe.index("--capture") + 1] = str(bad_path)
            probe[probe.index("--sha256") + 1] = bad_sha
            refusal = subprocess.run(probe, cwd=tmp, env=env, capture_output=True, timeout=30)
            seen = json.loads(refusal.stdout)
            need(refusal.returncode == 1 and seen == {
                "status": "JOINED_MEMORY_WITHHELD", "reason": "TARGET_STOCK_BINDING_WITHHELD",
                "mcp_invocations_attempted": 0, "authorizes_action": False},
                 "A truly substituted capture did not fail before the MCP boundary.")
            rejected[title] = seen
        after_economics = snapshots("after")
        economics = [
            json.loads(child(oracle + ["compare", "--before", str(a), "--after", str(b)],
                             env=env, label="economics compare"))
            for a, b in zip(before_economics, after_economics)
        ]
        need(all(row["unchanged"] is True for row in economics), "Independent economics changed.")
        after = {key: sha(local_file(tmp, str(path)).read_bytes()) for key, path in ledgers.items()}
        need(after == before, "A stopped native ledger changed during Memory execution.")
        return {"schema": "og.joined-paper-memory/v1", "paper_base": PAPER_PIN, "memory_base": MEMORY_PIN,
                "closed_ledger_images_unchanged": len(set(ledgers.values())),
                "network_control": boundary, "memory_evidence": evidence, "economics": economics,
                "executable_refusals": rejected,
                "claims": {"default_product_integration": False, "live_freshness": False,
                           "model_reasoning": False, "trading_authority": False}}


if __name__ == "__main__":
    args = argparse.ArgumentParser(description=__doc__)
    args.parse_args()
    try:
        print(json.dumps(run(), sort_keys=True, indent=2))
    except RuntimeError as exc:
        print(json.dumps({"status": "JOINED_RUN_FAILED", "at": str(exc)}))
        sys.exit(1)
    except (OSError, ValueError, KeyError, subprocess.SubprocessError) as exc:
        print(json.dumps({"status": "JOINED_RUN_FAILED", "error_type": type(exc).__name__}))
        sys.exit(1)
