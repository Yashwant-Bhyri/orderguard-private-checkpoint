"""Offline actual OpenCode queue admission, restart, and exact replay gate."""
import argparse
from contextlib import contextmanager
import errno
import hashlib
import http.client
import json
from pathlib import Path
import socket
import sqlite3
import subprocess
import sys
import tempfile
import time

from ..decision_memory_routes import routes
from ..memory_native_tool import server as native
from ..memory_required_context import inbox
from . import delivery


BINARY_SHA = "4f5979c2dadb06fbff1335335afaaea274e58f92e79aa43cf2ed98618d555422"


def need(check, why):
    if not check:
        raise RuntimeError(why)


def network_denied(port):
    for endpoint in (("127.0.0.1", port - 1 if port > 1024 else port + 1), ("192.0.2.1", port)):
        try:
            with socket.create_connection(endpoint, timeout=0.3):
                pass
        except OSError as exc:
            need(exc.errno == errno.EPERM, "outside target port lacked kernel network denial")
        else:
            raise RuntimeError("outside target port connection unexpectedly allowed")


@contextmanager
def opencode(work, binary, port):
    env = {"PATH": "/opt/homebrew/bin:/usr/bin:/bin", "HOME": str(work / "home"),
           "XDG_CONFIG_HOME": str(work / "config"), "XDG_DATA_HOME": str(work / "data"),
           "XDG_CACHE_HOME": str(work / "cache"), "XDG_STATE_HOME": str(work / "state"),
           "TMPDIR": str(work / "tmp"), "OPENCODE_DISABLE_DEFAULT_PLUGINS": "1",
           "OPENCODE_DISABLE_AUTOUPDATE": "1", "OPENCODE_DISABLE_MODELS_FETCH": "1",
           "OPENCODE_DISABLE_LSP_DOWNLOAD": "1",
           "OPENCODE_CONFIG_CONTENT": json.dumps({"share": "disabled", "autoupdate": False})}
    for d in ("home", "config", "data", "cache", "state", "tmp", "project"):
        (work / d).mkdir(exist_ok=True)
    p = subprocess.Popen([str(binary), "serve", "--pure", "--hostname", "127.0.0.1", "--port", str(port)],
                         cwd=work / "project", env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    try:
        for _ in range(100):
            need(p.poll() is None, "pinned OpenCode server exited before listen")
            try:
                status, cfg = delivery.request(port, "GET", "/global/health")
            except delivery.HTTP_ERRORS:
                time.sleep(0.05)
                continue
            need(status == 200 and cfg == {"healthy": True, "version": delivery.NATIVE_VERSION},
                 "unexpected local OpenCode version")
            break
        else:
            raise RuntimeError("pinned OpenCode startup timed out")
        yield
    finally:
        if p.poll() is None:
            p.terminate()
            try:
                p.wait(timeout=5)
            except subprocess.TimeoutExpired:
                p.kill()
                p.wait(timeout=3)


def events(port, sid):
    c = http.client.HTTPConnection("127.0.0.1", port, timeout=1)
    list_ = []
    try:
        c.request("GET", "/api/session/" + sid + "/event")
        res = c.getresponse()
        need(res.status == 200 and res.getheader("Content-Type", "").startswith("text/event-stream"),
             "native durable event trace unavailable")
        for _ in range(24):
            try:
                line = res.readline(8193)
            except TimeoutError:
                return list_
            if not line:
                break
            if line.startswith(b"data: "):
                list_.append(json.loads(line[6:]))
        return list_
    finally:
        c.close()


def scenario(work, binary, port):
    network_denied(port)
    host = work / "host"
    host.mkdir(mode=0o700)
    sub_path, db_path, enroll_path = (host / name for name in ("subscriber.json", "reader.sqlite", "native.json"))
    sub_raw = routes.raw_json({"schema": inbox.SUBSCRIPTION, "consumer": "synthetic-reader", "shard": "east",
                                "layout_sha256": "3" * 64, "prior_receipt_sha256": "4" * 64})
    sub_path.write_bytes(sub_raw)
    pin = inbox.load_subscription(sub_path, routes.sha(sub_raw))
    # Test the transport on a real durable synthetic inbox event; the joined
    # journey independently supplies this event through actual scoped Memory.
    state = inbox.record_observation(db_path, pin, inbox.Observation(native.Frontier(2, "5" * 64), 8,
                                                                     "SUPERSEDED_REQUIRED_DEPENDENCY"))
    notice = state["event"]
    need(state["status"] == "INVALIDATION_QUEUED", "fixture inbox did not contain pending event")

    def cli(blob, status, *, override=None):
        raw = routes.raw_json(blob)
        enroll_path.write_bytes(raw)
        cmd = [sys.executable, "-B", "-m", "research.memory_native_required_delivery.cli", "offer",
               "--enrollment", str(enroll_path), "--enrollment-sha256", override or routes.sha(raw),
               "--subscription", str(sub_path), "--inbox", str(db_path)]
        got = subprocess.run(cmd, capture_output=True, timeout=12, check=False)
        want = 0 if status == "HOST_ADMITTED" else 2
        need(not got.stderr and got.returncode == want, f"adapter {status} unexpectedly exited {got.returncode}")
        result = json.loads(got.stdout)
        need(result["status"] == status and result["authorizes_action"] is result["authorizes_reuse"]
             is result["consumer_acknowledged_by_adapter"] is result["model_receipt_verified"] is False,
             "adapter response overstated authority or receipt")
        return result

    def session():
        code, created = delivery.request(port, "POST", "/api/session", {})
        need(code == 200, "failed to create disposable native session")
        result = created["data"]
        need(result["location"]["directory"] == str(work / "project"), "native session outside fixture")
        return result

    def messages(sid):
        code, response = delivery.request(port, "GET", "/api/session/" + sid + "/message")
        need(code == 200, "failed to inspect native messages")
        return response["data"]

    with opencode(work, binary, port):
        main, neighbor = session(), session()
        config = {"schema": delivery.ENROLLMENT, "subscription_sha256": pin.sha256, "event_id": notice["event_id"],
                  "port": port, "session_id": main["id"], "session_sha256": delivery.session_identity(main)}
        cli(config, "REFUSED", override="6" * 64)
        cli({**config, "session_id": neighbor["id"]}, "REFUSED")
        cli({**config, "event_id": "7" * 64}, "REFUSED")
        original = cli(config, "HOST_ADMITTED")
        need(original["session_id"] == main["id"] and original["event_id"] == notice["event_id"]
             and original["delivery"] == "queue" and original["resume_requested"] is False
             and original["admitted_seq"] >= 1 and messages(main["id"]) == messages(neighbor["id"]) == [],
             "admission promoted a message or changed session target")

    with opencode(work, binary, port):
        again = cli(config, "HOST_ADMITTED")
        need(again == original and messages(main["id"]) == messages(neighbor["id"]) == [],
             "native restart caused duplicate admission or promotion")
        trace = events(port, main["id"])
        need(len(trace) == 1, "unexpected duplicate native durable event")
        event = trace[0]
        expected_text = delivery.notice(pin, notice)
        need(event["type"] == "session.next.prompt.admitted"
             and event["durable"]["seq"] == original["admitted_seq"]
             and event["data"]["messageID"] == original["message_id"]
             and event["data"]["delivery"] == "queue"
             and event["data"]["prompt"] == {"text": expected_text}, "native durable admission did not match exactly")
        need(inbox.list_events(db_path, pin)["events"] == [notice], "native adapter acknowledged local inbox")
        _ = inbox.acknowledge(db_path, pin, notice["event_id"])
        cli(config, "REFUSED")
    # Inspect only the disposable fixture's native queue/event tables after the
    # server stops. Empty peer SSE may send no headers, so silence is not proof.
    native_db = work / "data" / "opencode" / "opencode.db"
    db = sqlite3.connect(native_db.as_uri() + "?mode=ro", uri=True)
    try:
        queued = db.execute("SELECT session_id,id,delivery,admitted_seq,promoted_seq FROM session_input").fetchall()
        transitions = db.execute(
            "SELECT aggregate_id,seq,type FROM event WHERE type IN "
            "('session.next.prompt.admitted.1','session.next.prompted.1')"
        ).fetchall()
    finally:
        db.close()
    need(queued == [(main["id"], original["message_id"], "queue", original["admitted_seq"], None)]
         and transitions == [(main["id"], original["admitted_seq"], "session.next.prompt.admitted.1")],
         "native queue duplicated, promoted, or leaked across sessions")
    return {"schema": "og.memory-native-required-delivery.local-observation/v1",
            "native_version": delivery.NATIVE_VERSION, "host_queue_admissions_after_restart": 1,
            "native_prompted_messages": 0, "unrelated_session_events": 0, "resume_requested": False,
            "exact_retry_retained_id_and_admitted_sequence": True, "wrong_session_pin_and_event_refused": True,
            "outside_fixture_socket_attempts_kernel_denied": 2, "adapter_acknowledged_inbox": False,
            "already_acknowledged_notice_refused": True, "provider_invoked": False, "model_receipt_verified": False}


def main():
    p = argparse.ArgumentParser()
    p.add_argument("--binary", type=Path, default=Path("/opt/homebrew/bin/opencode"))
    p.add_argument("--port", type=int, default=49372)
    p.add_argument("--inside", type=Path, help=argparse.SUPPRESS)
    a = p.parse_args()
    need(sys.platform == "darwin" and 1024 <= a.port <= 65535, "macOS fixture and explicit local port required")
    executable = a.binary.resolve(strict=True)
    with executable.open("rb") as stream:
        need(hashlib.file_digest(stream, "sha256").hexdigest() == BINARY_SHA, "native binary pin mismatch")
    if a.inside is not None:
        print(json.dumps(scenario(a.inside, executable, a.port), sort_keys=True, indent=2))
        return 0
    with tempfile.TemporaryDirectory(prefix="og-native-required-delivery-") as work:
        path = Path(work).resolve()
        filter_ = (f'(version 1)(allow default)(deny network*)'
                   f'(allow network-bind (local ip "localhost:{a.port}"))'
                   f'(allow network-inbound (local ip "localhost:{a.port}"))'
                   f'(allow network-outbound (remote ip "localhost:{a.port}"))'
                   f'(deny file-write*)(allow file-write* (subpath "{path}") (literal "/dev/null"))')
        run = ["/usr/bin/sandbox-exec", "-p", filter_, sys.executable, "-B", "-m",
               "research.memory_native_required_delivery.verify",
               "--binary", str(executable), "--port", str(a.port), "--inside", str(path)]
        child = subprocess.run(run, check=False, timeout=55)
        return child.returncode


if __name__ == "__main__":
    raise SystemExit(main())
