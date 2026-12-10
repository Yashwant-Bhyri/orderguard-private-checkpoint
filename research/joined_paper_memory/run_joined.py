"""Disposable paper-only integration experiment. No host account or live service."""
import argparse
from copy import deepcopy
from contextlib import ExitStack, contextmanager
from datetime import datetime, timedelta, timezone
import re
import queue
import signal
import threading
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
RECEIVER_INGRESS_SCHEMA = "og.joined-paper-ingress/v1"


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


@contextmanager
def observed_stock(argv, env):
    proc = subprocess.Popen(argv + ["--observe-ingress"], cwd=env["TMPDIR"], env=env,
                            stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.DEVNULL,
                            start_new_session=True)
    def read_record():
        records = queue.Queue(maxsize=1)
        threading.Thread(target=lambda: records.put(proc.stdout.readline(1_048_577)), daemon=True).start()
        try:
            line = records.get(timeout=80)
        except queue.Empty as exc:
            raise RuntimeError("STOCK_OBSERVER_TIMEOUT") from exc
        need(0 < len(line) <= 1_048_576 and line.endswith(b"\n"), "STOCK_OBSERVER_PROTOCOL")
        return json.loads(line)
    def finish():
        proc.stdin.write(b"finish\n")
        proc.stdin.flush()
        report = read_record()
        need(proc.wait(timeout=12) == 0 and proc.stdout.read(1) == b"", "STOCK_OBSERVER_NOT_CLOSED")
        return report
    try:
        yield read_record(), finish
    finally:
        if proc.poll() is None:
            # The disposable stock writer and any descendants belong to this session alone.
            try:
                os.killpg(proc.pid, signal.SIGTERM)
                proc.wait(timeout=12)
            except (subprocess.TimeoutExpired, ProcessLookupError):
                if proc.poll() is None:
                    try:
                        os.killpg(proc.pid, signal.SIGKILL)
                    except ProcessLookupError:
                        pass
                    proc.wait(timeout=8)
        proc.stdin.close()
        proc.stdout.close()


def summarize_ingress(manifest, report):
    setup, read = report["setup"], report["read"]
    need(report["schema"] == "og.joined.paper-ingress-read/v1" and setup == manifest["ingress"]["setup"],
         "MONITORED_SETUP_CHANGED")
    need(setup["proposal_posts"] == setup["forwarded_proposal_posts"] == setup["native_held_responses"] == 3,
         "PROPOSAL_OR_HOLD_COUNT_MISMATCH")
    need(setup["by_book"] == {"target": 2, "foreign": 1}, "BOOK_INGRESS_COUNT_MISMATCH")
    need(setup.get("post_requests", setup["http_requests"]) == 3, "UNEXPECTED_STOCK_SETUP_REQUEST")
    return {"setup_proposal_posts": setup["by_book"], "setup_other_action_posts": 0,
            "read_http_requests": read["http_requests"], "read_proposal_posts": read["proposal_posts"],
            "read_other_action_posts": read["post_requests"] - read["proposal_posts"]}


def run(*, observe_ingress=False):
    from network_boundary import verify_and_wrap

    need(sys.platform == "darwin" and Path(SANDBOX).is_file(), "Require the verified macOS sandbox.")
    node = shutil.which("node")
    need(node is not None, "Require existing Node and repository dependencies.")
    with tempfile.TemporaryDirectory(prefix="og-joined-paper-") as tmp, ExitStack() as monitors:
        tmp = Path(tmp).resolve()
        home = tmp / "home"
        home.mkdir()
        env = {"HOME": str(home), "TMPDIR": str(tmp),
               "PATH": os.environ.get("PATH", "/opt/homebrew/bin:/usr/bin:/bin"),
               "PYTHONDONTWRITEBYTECODE": "1", "ORDERGUARD_DISABLE_LOCAL_ENV": "1",
               "OG_JOINED_FIXTURE_EXPIRY": (datetime.now(timezone.utc) + timedelta(minutes=15)).isoformat(timespec="milliseconds").replace("+00:00", "Z")}
        names = ("first", "second")
        manifests, finishers = [], []
        for name in names:
            stock = [SANDBOX, "-p", LOOPBACK, node, str(HERE / "stock_fixture.mjs"), "--out", str(tmp / name)]
            if observe_ingress:
                manifest, finish = monitors.enter_context(observed_stock(stock, env))
                manifests.append(manifest)
                finishers.append(finish)
            else:
                manifests.append(json.loads(child(stock, env=env, label=f"stock {name}")))
        if observe_ingress:
            endpoints = [entry["ingress"]["url"] for entry in manifests]
            need(len(set(endpoints)) == 2 and all(re.fullmatch(r"http://127[.]0[.]0[.]1:[1-9][0-9]{0,4}", e)
                                                  for e in endpoints), "INVALID_MONITORED_ENDPOINTS")
            env.update({"OG_JOINED_OBSERVER_FIRST": endpoints[0], "OG_JOINED_OBSERVER_SECOND": endpoints[1]})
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
        ingress = None
        if observe_ingress:
            need(evidence["mcp_calls_configured_for_monitored_endpoints"] == {"first": 6, "second": 1},
                 "MONITORED_MEMORY_ROUTE_NOT_EXERCISED")
            observations = [summarize_ingress(entry, stop()) for entry, stop in zip(manifests, finishers)]
            ingress = {"schema": RECEIVER_INGRESS_SCHEMA, "runs": observations,
                       "observation": "independent_loopback_listener"}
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
                "executable_refusals": rejected, "receiver_ingress": ingress,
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
