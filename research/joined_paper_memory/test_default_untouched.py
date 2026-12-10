"""Independent three-way probe; run against already installed, pinned local wheels.

Pass --lane PIN REPO VENV (repeat) after building each checkout with offline
uv. This observer checks default-off behavior only; it never runs a fixture.
"""

import argparse
import hashlib
import json
import os
from pathlib import Path
import select
import subprocess
import sys
import tempfile
import time

PROFILE = "(version 1) (allow default) (deny network*)"
SANDBOX = "/usr/bin/sandbox-exec"
OFFICIAL = "research/memory_architecture/w1_native_held_review_acceptance/accept.py"
BLOCKED = {
    "status": "BLOCKED_REAL_HARNESS",
    "reason": "STOCK_NATIVE_REVIEW_PRODUCER_NOT_ENROLLED",
    "authorizes_action": False,
}
TIMEOUT_SECONDS = 12


def cli(argv, *, env, cwd):
    return subprocess.run(
        [SANDBOX, "-p", PROFILE, *argv], check=False, cwd=cwd, env=env,
        capture_output=True, stdin=subprocess.DEVNULL, timeout=TIMEOUT_SECONDS,
        text=True, close_fds=True,
    )


def stdio(argv, *, env, cwd):
    with subprocess.Popen(
        [SANDBOX, "-p", PROFILE, *argv], cwd=cwd, env=env, close_fds=True,
        stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
    ) as proc:
        output = bytearray()

        def response_line(method):
            deadline = time.monotonic() + TIMEOUT_SECONDS
            while b"\n" not in output:
                remaining = deadline - time.monotonic()
                assert remaining > 0 and select.select([proc.stdout], [], [], remaining)[0], f"no response for {method}"
                chunk = os.read(proc.stdout.fileno(), 65536)
                assert chunk, f"unexpected EOF for {method}"
                output.extend(chunk)
                assert len(output) <= 2_000_000, f"oversized protocol output for {method}"
            end = output.index(b"\n")
            line = bytes(output[:end])
            del output[:end + 1]
            return line

        def send(method, params, request=None):
            frame = dict(jsonrpc="2.0", method=method, params=params)
            if request is not None:
                frame["id"] = request
            proc.stdin.write(json.dumps(frame).encode() + b"\n")
            proc.stdin.flush()
            if request is None:
                return None
            frame = json.loads(response_line(method))
            assert frame["jsonrpc"] == "2.0" and frame["id"] == request
            return frame["result"]

        try:
            init = send("initialize", {
                "protocolVersion": "2025-06-18", "capabilities": {},
                "clientInfo": {"name": "default-contract-probe", "version": "1"},
            }, 1)
            send("notifications/initialized", {})
            tools = send("tools/list", {}, 2)
            resources = send("resources/list", {}, 3)
            prompts = send("prompts/list", {}, 4)
            proc.stdin.close()
            assert proc.wait(timeout=TIMEOUT_SECONDS) == 0
            assert not output and not proc.stdout.read() and not proc.stderr.read()
            return {"init": init, "tools": tools, "resources": resources, "prompts": prompts}
        finally:
            if proc.poll() is None:
                proc.kill()


def check(pin, repo, venv):
    repo, venv = Path(repo).absolute(), Path(venv).absolute()
    python, command = str(venv / "bin/python"), str(venv / "bin/orderguard-mcp")
    with tempfile.TemporaryDirectory(prefix="og-default-off-") as tmp:
        home = Path(tmp)
        env = {"HOME": tmp, "TMPDIR": tmp, "LC_ALL": "C", "PATH": os.defpath,
               "PYTHONNOUSERSITE": "1", "PYTHONDONTWRITEBYTECODE": "1"}
        # If the official mode opens this enrollment FIFO, it stalls and fails
        # the test. There is no producer, repo, or loaded fixture in this cwd.
        fifo = home / "must-not-open-enrollment"
        os.mkfifo(fifo)
        base = [python, "-I", "-S", "-B", str(repo / OFFICIAL), "--repo", str(home / "absent")]
        runs = ([], ["--enrollment", str(fifo), "--sha256", "0" * 64])
        for args in runs:
            reject = cli(base + args, cwd=tmp, env=env)
            assert reject.returncode == 3 and not reject.stderr, reject
            assert json.loads(reject.stdout) == BLOCKED and list(home.iterdir()) == [fifo]
        fifo.unlink()

        config_run = cli([command, "--print-config"], cwd=tmp, env=env)
        list_run = cli([command, "--list-tools"], cwd=tmp, env=env)
        assert config_run.returncode == list_run.returncode == 0
        assert not list_run.stderr
        config = json.loads(config_run.stdout)
        assert config == {"mcpServers": {"orderguard": {"command": python, "args": ["-m", "orderguard_mcp"]}}}
        config["mcpServers"]["orderguard"]["command"] = "<venv_python>"
        console = stdio([command], cwd=tmp, env=env)
        module = stdio([python, "-B", "-m", "orderguard_mcp"], cwd=tmp, env=env)
        assert console == module
        names = [t["name"] for t in console["tools"]["tools"]]
        assert len(names) == len(set(names)) == 14, names
        assert list(home.iterdir()) == []
        observed = {"cli_list": list_run.stdout, "config": config, "stderr_help": config_run.stderr.replace(python, "<venv_python>"),
                    "mcp": console}
        digest = hashlib.sha256(json.dumps(observed, sort_keys=True).encode()).hexdigest()
        print(f"{pin}: two native exits 3 (absent input and trap FIFO); 14 tools; wheel CLI and module match; {digest}", flush=True)
        return observed


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--lane", action="append", nargs=3, metavar=("PIN", "REPO", "VENV"), required=True)
    a = p.parse_args()
    if not __debug__:
        p.error("run this acceptance probe without optimization")
    if sys.platform != "darwin" or not os.path.isfile(SANDBOX):
        p.error("macOS kernel sandbox required for this acceptance path")
    observed = [check(*lane) for lane in a.lane]
    assert all(result == observed[0] for result in observed[1:]), "default installed interfaces diverged"


if __name__ == "__main__":
    main()
