"""Disposable OpenCode host, restricted to one IPv4 loopback port."""

import contextlib
import http.client
import json
import os
from pathlib import Path
import signal
import socket
import subprocess
import time

from ..memory_architecture.native_compaction_next_request_v1 import probe

BIN, SHA = probe.BIN, probe.SHA
PIN = "4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422"


def port():
    with socket.socket() as reserved:
        reserved.bind(("127.0.0.1", 0))
        return reserved.getsockname()[1]


def profile(scratch, number, *, write=True):
    where = json.dumps(f"localhost:{number}")
    files = f"(allow file-write* (subpath {json.dumps(str(scratch))}))" if write else ""
    return ("(version 1)(allow default)(deny network*)"
            f"(allow network-bind (local ip {where}))(allow network-inbound (local ip {where}))"
            f"(allow network-outbound (remote ip {where}))(deny file-write*){files}")


def request(number, method, route, payload=None, *, timeout=5):
    conn = http.client.HTTPConnection("127.0.0.1", number, timeout=timeout)
    try:
        body = None if payload is None else json.dumps(payload, separators=(",", ":"), ensure_ascii=False).encode()
        conn.request(method, route, body=body, headers={"Content-Type": "application/json"})
        data = conn.getresponse()
        raw = data.read()
        return data.status, json.loads(raw) if raw else None
    finally:
        conn.close()


def get(number, route):
    code, value = request(number, "GET", route)
    if code != 200:
        raise RuntimeError(f"OpenCode GET {route} returned {code}")
    return value


def ask(number, method, route, payload, codes=(200,)):
    code, value = request(number, method, route, payload)
    if code not in codes:
        raise RuntimeError(f"OpenCode {method} {route} returned {code}: {str(value)[:350]}")
    return value


def wait_for(check, *, timeout=25, frequency=.12):
    end = time.monotonic() + timeout
    while time.monotonic() < end:
        result = check()
        if result:
            return result
        time.sleep(frequency)
    raise TimeoutError("native host or callback did not reach its expected state")


@contextlib.contextmanager
def serve(scratch, env, number, label):
    log = scratch / f"{label}.host.stderr"
    with log.open("wb") as stderr, (scratch / f"{label}.host.stdout").open("wb") as stdout:
        args = ["/usr/bin/sandbox-exec", "-p", profile(scratch, number), str(BIN), "serve",
                "--pure", "--hostname", "127.0.0.1", "--port", str(number)]
        with subprocess.Popen(args, env=env, cwd=scratch / "project", stdin=subprocess.DEVNULL,
                              stdout=stdout, stderr=stderr, start_new_session=True) as server:
            def ready():
                if server.poll() is not None:
                    raise RuntimeError(f"OpenCode stopped: {log.read_text(errors='replace')[-1200:]}")
                try:
                    code, _ = request(number, "GET", "/doc", timeout=1)
                    return code == 200
                except (OSError, http.client.HTTPException):
                    return False
            try:
                wait_for(ready)
                yield server
            finally:
                if server.poll() is None:
                    os.killpg(server.pid, signal.SIGTERM)
                    try:
                        server.wait(timeout=5)
                    except subprocess.TimeoutExpired:
                        os.killpg(server.pid, signal.SIGKILL)
                        server.wait(timeout=5)
