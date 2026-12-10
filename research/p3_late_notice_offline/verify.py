"""Run the actual offline display CLI over frozen fictional data; no prior suite reruns."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from . import fixture
from .display import PIN_SCHEMA
from ..decision_memory_routes import routes
from ..memory_required_context import inbox

HERE = "research.p3_late_notice_offline"
ISOLATED_CLI = r"""
import os
from pathlib import Path
import runpy
import sys
from research.memory_book_shards import entrypoints
from research.memory_required_context import inbox
from research.memory_native_required_delivery import delivery
from research.memory_publication import publisher
original_read, original_list = entrypoints.read_shard, inbox.list_events
counts = {'read': 0, 'inventory': 0, 'sqlite_read_only': 0}
def read(*args, **kwargs):
    counts['read'] += 1
    return original_read(*args, **kwargs)
def scan(*args, **kwargs):
    counts['inventory'] += 1
    return original_list(*args, **kwargs)
def denied(*args, **kwargs):
    raise AssertionError('write or delivery API invoked')
entrypoints.read_shard, inbox.list_events = read, scan
entrypoints.publish_shard = publisher.publish = inbox.observe = inbox.record_observation = inbox.acknowledge = delivery.offer = denied
def audit(event, args):
    if event == 'sqlite3.connect':
        if not str(args[0]).startswith('file:') or 'mode=ro' not in str(args[0]):
            raise AssertionError('non-read-only sqlite connection')
        counts['sqlite_read_only'] += 1
    if event == 'open' and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_TRUNC | os.O_APPEND):
        raise AssertionError('write file open')
    if event.startswith(('socket.', 'subprocess.')) or event in {
            'os.remove', 'os.rename', 'os.mkdir', 'os.rmdir', 'os.link', 'os.symlink', 'os.chmod', 'os.truncate'}:
        raise AssertionError('unexpected side effect: ' + event)
sys.addaudithook(audit)
try:
    runpy.run_module('research.p3_late_notice_offline.display', run_name='__main__')
except SystemExit as e:
    if e.code != 0:
        raise
    print(counts['read'], counts['inventory'], counts['sqlite_read_only'], file=sys.stderr)
"""


def require(test, msg):
    if not test:
        raise AssertionError(msg)


def run(args):
    cmd = [sys.executable, "-B", *args]
    return subprocess.run(cmd, capture_output=True, check=True, timeout=15, text=True)


def inventory(f):
    return json.loads(run(["-m", "research.memory_required_context.cli", "inbox",
                           "--subscription", str(f["subscription_path"]), "--subscription-sha256",
                           f["subscription_sha256"], "--inbox", str(f["inbox_path"])]).stdout)


def snapshot(root):
    return {str(p.relative_to(root)): (routes.sha(p.read_bytes()), p.stat().st_mode)
            for p in root.rglob("*") if p.is_file()}


def flags(f):
    home = f["inbox_path"].parent
    subscription = inbox.load_subscription(f["subscription_path"], f["subscription_sha256"])
    pin_path = home / "offline-view-pin.json"
    pin = {"schema": PIN_SCHEMA, "scope": {"tenant": f["scope"].tenant, "book": f["scope"].book,
                                          "generation": f["scope"].generation},
           "layout_sha256": f["layout_sha256"], "subscription_sha256": f["subscription_sha256"],
           "prior_receipt_sha256": subscription.prior_receipt_sha256, "consumer": subscription.consumer,
           "shard": f["shard"], "review": fixture.KEY, "effective_tick": fixture.TICK,
           "earlier_cut": f["old"]["invalidated_frontier"], "later_cut": f["new"]["invalidated_frontier"]}
    pin_path.write_bytes(routes.raw_json(pin))
    return {"pin": pin_path, "pin-sha256": routes.sha(pin_path.read_bytes()), "layout": f["layout_path"],
            "subscription": f["subscription_path"], "inbox": f["inbox_path"], "tenant": f["scope"].tenant,
            "book": f["scope"].book, "generation": f["scope"].generation,
            "review": fixture.KEY, "notice-id": f["old"]["event_id"]}


def command(options):
    return [item for k, v in options.items() for item in ("--" + k, str(v))]


def verify():
    with tempfile.TemporaryDirectory(prefix="og-late-notice-") as directory:
        root = Path(directory)
        target = fixture.prepare(root / "target")
        other = fixture.prepare(root / "foreign",
                                scope=routes.Scope("fictional-gallery", "guest-meter", "exhibit-9"))
        base = flags(target)
        initial_inv = inventory(target)
        foreign_inv = inventory(other)
        require(initial_inv["events"] == [target["old"], target["new"]], "bad target pre-inventory")
        require(foreign_inv["events"] == [other["old"], other["new"]], "bad foreign pre-inventory")
        first_snapshot = snapshot(root)
        observed, traces = {}, {}
        def observe(name, opts, expected_calls):
            p = run(["-c", ISOLATED_CLI, *command(opts)])
            traces[name] = [int(x) for x in p.stderr.split()]
            require(traces[name][:2] == expected_calls, f"{name}: wrong read counts")
            observed[name] = json.loads(p.stdout)
            require(observed[name]["authorizes_action"] is False and observed[name]["atomic_observation"] is False,
                    f"{name}: display promoted authority or atomicity")

        observe("current", base, [1, 1])
        plain = run(["-m", HERE + ".display", *command(base)])
        require(json.loads(plain.stdout) == observed["current"], "plain CLI disagrees with audited CLI")
        first = observed["current"]
        require(first["notice"]["label"] == "historical and pending"
                and first["notice"]["id"] == target["old"]["event_id"]
                and first["notice"]["cut"] == {**target["old"]["invalidated_frontier"],
                                                "effective_tick": fixture.TICK}, "older ID/cut not historical")
        current = first["current"]
        require(current["status"] == "verified for this read"
                and current["cut"]["committed_seq"] == target["new"]["invalidated_frontier"]["committed_seq"]
                and current["cut"]["head_sha256"] == target["new"]["invalidated_frontier"]["head_sha256"],
                "latest current cut not freshly verified")
        span = current["span"]
        literal = target["source"][span["start"]:span["end"]]
        require(literal == target["quote"].encode("utf-8") == span["quote"].encode("utf-8")
                and span["span_sha256"] == routes.sha(literal)
                and span["source_sha256"] == routes.sha(target["source"])
                and span["arrival_id"] == fixture.ROWS[2][0], "exact C2 source span not independently matched")

        for name, change in [
            ("foreign_id", {"notice-id": other["old"]["event_id"]}),
            ("missing_id", {"notice-id": "a" * 64}),
            ("acknowledged_selected", {"notice-id": target["new"]["event_id"]}),
            ("foreign_inbox", {"inbox": other["inbox_path"]}),
        ]:
            observe(name, {**base, **change}, [1, 1])
            require(observed[name]["notice"] is None and observed[name]["current"] == current,
                    f"{name}: disclosed a notice or lost in-scope current data")
        for field, bad in [("tenant", "fictional-gallery"), ("book", "guest-meter"),
                           ("review", "different-review"), ("generation", "exhibit-9")]:
            observe("wrong_" + field, {**base, field: bad}, [0, 0])
            require(observed["wrong_" + field]["notice"] is None and
                    observed["wrong_" + field]["current"] == {"status": "current evidence unavailable"},
                    f"{field}: leaked material for wrong scope")
        require(snapshot(root) == first_snapshot, "display changed durable files at C2")
        mid_inv = inventory(target)
        require(mid_inv == initial_inv and inventory(other) == foreign_inv, "C2 inventory changed")

        fixture.advance_without_publication(target)  # producer-only control, outside display
        lag_baseline = snapshot(root)
        observe("publication_lag", base, [1, 1])
        lag = observed["publication_lag"]
        require(lag["notice"] == first["notice"] and lag["current"] == {"status": "current evidence unavailable"},
                "showed cached C2 or substituted the prior pending notice")
        require(snapshot(root) == lag_baseline, "display changed durable files at lag")
        end_inv = inventory(target)
        require(end_inv == initial_inv and inventory(other) == foreign_inv, "notice states changed")
        return {"operator_stdout": observed, "separate_inventory_stdout": {
                "target_before": initial_inv, "target_after_current": mid_inv, "target_after_lag": end_inv,
                "foreign_before_and_after_matched": foreign_inv},
                "read_inventory_ro_sqlite_counts": traces, "plain_cli_matches_audited_current": True,
                "all_durable_fixture_bytes_and_modes_unchanged_within_each_baseline": True,
                "producer_only_lag_transition": "C3 writer advanced separately; publication stayed at C2"}


if __name__ == "__main__":
    print(json.dumps(verify(), ensure_ascii=False, sort_keys=True, indent=2))
