"""Run the actual two-span offline display over fresh fictional data."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from . import fixture
from .display import PIN_SCHEMA
from ..decision_memory_routes import routes
from ..memory_required_context import inbox

HERE = "research.p3_complete_evidence_offline"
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
    runpy.run_module('research.p3_complete_evidence_offline.display', run_name='__main__')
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
    return {str(p.relative_to(root)): (routes.sha(p.read_bytes()), p.stat().st_mode, p.stat().st_ino, p.stat().st_mtime_ns)
            for p in root.rglob("*") if p.is_file()}


def flags(f):
    home = f["inbox_path"].parent
    subscription = inbox.load_subscription(f["subscription_path"], f["subscription_sha256"])
    pin_path = home / "offline-view-pin.json"
    pin = {"schema": PIN_SCHEMA, "scope": {"tenant": f["scope"].tenant, "book": f["scope"].book,
                                          "generation": f["scope"].generation},
           "layout_sha256": f["layout_sha256"], "subscription_sha256": f["subscription_sha256"],
           "prior_receipt_sha256": subscription.prior_receipt_sha256, "consumer": subscription.consumer,
           "shard": f["shard"], "review": f["root_key"], "required_dependency": f["leaf_key"], "effective_tick": fixture.TICK,
           "earlier_cut": f["old"]["invalidated_frontier"], "later_cut": f["new"]["invalidated_frontier"]}
    pin_path.write_bytes(routes.raw_json(pin))
    return {"pin": pin_path, "pin-sha256": routes.sha(pin_path.read_bytes()), "layout": f["layout_path"],
            "subscription": f["subscription_path"], "inbox": f["inbox_path"], "tenant": f["scope"].tenant,
            "book": f["scope"].book, "generation": f["scope"].generation,
            "review": f["root_key"], "notice-id": f["old"]["event_id"]}


def command(options):
    return [item for k, v in options.items() for item in ("--" + k, str(v))]


def verify():
    with tempfile.TemporaryDirectory(prefix="og-complete-evidence-") as temp:
        scope = routes.Scope("fictional-archive", "ceramics", "edition-7")
        other_scope = routes.Scope("fictional-museum", "ceramics", "edition-9")
        home = Path(temp)
        good = fixture.prepare(home / "complete", scope=scope)
        bad = fixture.prepare(home / "leaf-unavailable", missing=True, scope=scope)
        other = fixture.prepare(home / "foreign", scope=other_scope)
        require(good["stock_status"] == "RESOLVED", "complete stock proof not available")
        require(bad["stock_status"] == "REQUIRED_UNAVAILABLE" and bad["root_readable"]
                and bad["lookalike_present"], "control did not retain root and unrelated lookalike")
        gp, bp = flags(good), flags(bad)
        datasets = {"complete": good, "leaf-unavailable": bad, "foreign": other}
        before = {name: inventory(f) for name, f in datasets.items()}
        require(all(before[k]["events"] == [f["old"], f["new"]] for k, f in datasets.items()),
                "precondition requires exact pending and acknowledged IDs")
        baseline = snapshot(home)
        views, counts = {}, {}
        def observe(name, opts, expected_calls):
            p = run(["-c", ISOLATED_CLI, *command(opts)])
            counts[name] = [int(x) for x in p.stderr.split()]
            require(counts[name][:2] == expected_calls, f"{name}: wrong read counts")
            views[name] = json.loads(p.stdout)
            require(views[name]["atomic_observation"] is False and views[name]["authorizes_action"] is False,
                    f"{name}: bad authority or time claim")
            return views[name]
        complete = observe("complete", gp, [1, 1])
        direct = run(["-m", HERE + ".display", *command(gp)])
        require(json.loads(direct.stdout) == complete, "direct CLI mismatch")
        current = complete["current"]
        require(current["status"] == "verified for this read"
                and current["cut"] == {"scope": vars(scope), "effective_tick": fixture.TICK,
                                       **good["new"]["invalidated_frontier"]},
                "current cut is not exactly the independently enrolled cut")
        require([(s["role"], s["claim_key"]) for s in current["spans"]] ==
                [("required dependency", good["leaf_key"]), ("root", good["root_key"])],
                "wrong complete evidence set")
        for span in current["spans"]:
            key = span["claim_key"]
            source = good["sources"][key]
            expected = good["expected_spans"][key]
            literal = source[span["start"]:span["end"]]
            require(literal == span["quote"].encode("utf-8") and routes.sha(literal) == span["span_sha256"]
                    and routes.sha(source) == span["source_sha256"]
                    and all(span[k] == expected[k] for k in expected),
                    "source identity or byte interval not independently matched")
        require(len({span["source_sha256"] for span in current["spans"]}) == 2, "source files not distinct")
        unavailable = {"status": "current evidence unavailable"}
        for label, f, options in (("required_leaf_unavailable", bad, bp),):
            v = observe(label, options, [1, 1])
            require(v["current"] == unavailable, "unavailable proof leaked partial/cached material")
            require(v["notice"]["label"] == "historical and pending" and v["notice"]["id"] == f["old"]["event_id"]
                    and v["notice"]["cut"] == {**f["old"]["invalidated_frontier"], "effective_tick": fixture.TICK},
                    "historical notice was lost or substituted")
        require(complete["notice"]["label"] == "historical and pending"
                and complete["notice"]["id"] == good["old"]["event_id"], "complete case lost historical notice")
        wrong = observe("foreign_notice", {**gp, "notice-id": other["old"]["event_id"]}, [1, 1])
        require(wrong["notice"] is None and wrong["current"] == current, "foreign notice disclosed")
        wrong = observe("wrong_scope", {**gp, "generation": other_scope.generation}, [0, 0])
        require(wrong["notice"] is None and wrong["current"] == unavailable, "wrong scope disclosed")
        require(snapshot(home) == baseline, "durable fixture changed during display")
        stale_witness = fixture.advance_without_publication(good)  # separate producer/control
        after_advance = snapshot(home)
        lag = observe("stale_publication", gp, [1, 1])
        require(lag["current"] == unavailable and lag["notice"] == complete["notice"],
                "stale main revision returned cached or partial evidence")
        require(snapshot(home) == after_advance, "display mutated stale control")
        after = {name: inventory(f) for name, f in datasets.items()}
        require(before == after, "one or more notice states changed")
        return {"operator_stdout": views, "independent_read_only_inventory_before": before,
                "independent_read_only_inventory_after": after,
                "audited_current_inventory_ro_sqlite_counts": counts, "direct_cli_matched": True,
                "fixture_bytes_inode_mode_mtime_unchanged_within_each_display_baseline": True,
                "setup_proof_capabilities": {"complete": good["stock_status"],
                    "leaf_unavailable": bad["stock_reason"], "stale_root": stale_witness,
                    "leaf_control_root_witness": bad["root_witness"],
                    "leaf_control_root_readable": bool(bad["root_readable"]),
                    "leaf_control_unrelated_lookalike_present": bool(bad["lookalike_present"])}}


if __name__ == "__main__":
    print(json.dumps(verify(), ensure_ascii=False, sort_keys=True, indent=2))
