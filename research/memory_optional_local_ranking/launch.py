"""Own one isolated Ollama daemon and a bounded synthetic experiment command."""
import argparse
import errno
import hashlib
import os
from pathlib import Path
import signal
import socket
import subprocess
import sys
import tempfile
import time

from . import backend, ranking


BINARY_SHA = "a7064306915e10abe1a5cc4276f0a9495f69f5d7984a80c76f005d21e0871c65"


def _need(ok, why):
    if not ok:
        raise RuntimeError(why)


def _network_guard(port):
    # The client owns a fixed host port. Native runner needs dynamically
    # selected loopback ports. No off-host socket may pass this policy.
    try:
        with socket.create_connection(("192.0.2.1", port), timeout=0.3):
            pass
    except OSError as exc:
        _need(exc.errno == errno.EPERM, "kernel did not explicitly deny nonloopback socket")
    else:
        raise RuntimeError("nonloopback connection unexpectedly allowed")
    with socket.socket() as probe:
        probe.bind(("127.0.0.1", port))  # never attach to an existing daemon


def _pin(path, pin):
    with path.open("rb") as fd:
        _need(hashlib.file_digest(fd, "sha256").hexdigest() == pin, "exact local installation pin mismatch")


def _stop(group):
    try:
        os.killpg(group.pid, signal.SIGTERM)
    except ProcessLookupError:
        pass
    try:
        group.wait(timeout=5)
    except subprocess.TimeoutExpired:
        os.killpg(group.pid, signal.SIGKILL)
        group.wait(timeout=3)


def _inside(work, binary, store, model, port, command):
    _network_guard(port)
    for d in ("home", "tmp"):
        (work / d).mkdir()
    env = {"HOME": str(work / "home"), "TMPDIR": str(work / "tmp"),
           "PATH": "/opt/homebrew/bin:/usr/bin:/bin", "TZ": "UTC", "PYTHONDONTWRITEBYTECODE": "1"}
    daemon = {**env, "OLLAMA_MODELS": str(store), "OLLAMA_HOST": f"127.0.0.1:{port}",
              "OLLAMA_NO_CLOUD": "1", "OLLAMA_NOPRUNE": "1", "OLLAMA_NUM_PARALLEL": "1",
              "OLLAMA_MAX_LOADED_MODELS": "1", "OLLAMA_CONTEXT_LENGTH": "4096", "OLLAMA_LOAD_TIMEOUT": "60s"}
    with (work / "sandbox-ollama.log").open("wb") as log:
        child = subprocess.Popen([str(binary), "serve"], env=daemon, stdout=subprocess.DEVNULL, stderr=log,
                                 start_new_session=True)
        try:
            expected = ranking.Model(model, ranking.MODELS[model][0], port, 60)
            end = time.monotonic() + 55
            while time.monotonic() < end:
                _need(child.poll() is None, "isolated local daemon exited before readiness")
                try:
                    ready = backend.verify_local(expected)
                except backend.HTTP_ERRORS:
                    ready = False
                if ready:
                    break
                time.sleep(0.1)
            else:
                raise RuntimeError("isolated pinned model not available")
            child_env = {**env, "OG_OPTIONAL_RANKING_ISOLATED": "1", "OG_LOCAL_RANK_PORT": str(port),
                         "OG_LOCAL_RANK_MODEL": model}
            return subprocess.run(command, env=child_env, check=False, timeout=900).returncode
        finally:
            _stop(child)


def _term(signum, _frame):
    raise SystemExit(128 + signum)


def main(argv=None):
    signal.signal(signal.SIGTERM, _term)
    p = argparse.ArgumentParser(description=__doc__, allow_abbrev=False)
    p.add_argument("--binary", type=Path, default=Path("/opt/homebrew/bin/ollama"))
    p.add_argument("--model-store", type=Path, default=Path.home() / ".ollama" / "models")
    p.add_argument("--port", type=int, default=49154)
    p.add_argument("--model", choices=ranking.MODELS, default="qwen3:4b")
    p.add_argument("--inside", type=Path, help=argparse.SUPPRESS)
    p.add_argument("command", nargs=argparse.REMAINDER)
    args = p.parse_args(argv)
    command = args.command[1:] if args.command[:1] == ["--"] else args.command
    _need(sys.platform == "darwin" and command and 1024 <= args.port <= 65535, "macOS and bounded program required")
    binary, store = args.binary.resolve(strict=True), args.model_store.resolve(strict=True)
    _pin(binary, BINARY_SHA)
    tag = args.model.split(":", 1)[1]
    _pin(store / "manifests" / "registry.ollama.ai" / "library" / "qwen3" / tag, ranking.MODELS[args.model][1])
    if args.inside is not None:
        return _inside(args.inside, binary, store, args.model, args.port, command)
    with tempfile.TemporaryDirectory(prefix="og-local-optional-ranking-") as folder:
        work = Path(folder).resolve()
        policy = ('(version 1)(allow default)(deny network*)'
                  '(allow network-bind (local ip "localhost:*"))'
                  '(allow network-inbound (local ip "localhost:*"))'
                  '(allow network-outbound (remote ip "localhost:*"))'
                  f'(deny file-write*)(allow file-write* (subpath "{work}") (literal "/dev/null"))')
        call = ["/usr/bin/sandbox-exec", "-p", policy, sys.executable, "-B", "-m",
                "research.memory_optional_local_ranking.launch", "--inside", str(work), "--binary", str(binary),
                "--model-store", str(store), "--model", args.model, "--port", str(args.port), "--", *command]
        # Let the inner process terminate its own daemon on experiment timeout
        # or a normal operator stop, before removing its disposable state.
        inner = subprocess.Popen(call)
        try:
            return inner.wait()
        finally:
            if inner.poll() is None:
                inner.terminate()
                inner.wait(timeout=10)


if __name__ == "__main__":
    raise SystemExit(main())
