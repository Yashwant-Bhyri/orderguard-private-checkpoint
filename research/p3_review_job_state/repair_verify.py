"""Play exact notices through fresh observer CLIs; inspect jobs and inbox separately."""
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from . import repair_fixture as fixture
from . import state
from ..decision_memory_routes import routes
from ..memory_required_context import inbox

MODULE = "research.p3_review_job_state.state"
AUDITED = r"""
import os, runpy, sys
from pathlib import Path
from research.memory_book_shards import entrypoints
from research.memory_publication import publisher
from research.memory_required_context import inbox
from research.memory_native_required_delivery import delivery
job = Path(sys.argv.pop(1)).resolve(strict=True)
allowed_rw = sys.argv.pop(1) == '1'
stats = dict(memory_reads=0, inventory_reads=0, sqlite_ro=0, disposable_rw=0)
orig_read, orig_inv = entrypoints.read_shard, inbox.list_events
def counted_read(*a, **kw):
    stats['memory_reads'] += 1
    return orig_read(*a, **kw)
def counted_inventory(*a, **kw):
    stats['inventory_reads'] += 1
    return orig_inv(*a, **kw)
def deny(*a, **kw):
    raise AssertionError('forbidden observer write/transport API')
entrypoints.read_shard, inbox.list_events = counted_read, counted_inventory
publisher.publish = entrypoints.publish_shard = inbox.observe = inbox.acknowledge = inbox.record_observation = delivery.offer = deny
def on_audit(event, args):
    if event == 'sqlite3.connect':
        name = str(args[0])
        if name.startswith('file:') and name.endswith('?mode=ro'):
            stats['sqlite_ro'] += 1
        elif allowed_rw and name == job.as_uri() + '?mode=rw':
            stats['disposable_rw'] += 1
        else:
            raise AssertionError('unexpected SQLite open')
    if event == 'open' and args[2] & (os.O_WRONLY | os.O_RDWR | os.O_CREAT | os.O_APPEND | os.O_TRUNC):
        raise AssertionError('observer Python write file open')
    if event.startswith(('socket.', 'subprocess.')) or event in {
            'os.remove', 'os.rename', 'os.mkdir', 'os.rmdir', 'os.link', 'os.symlink', 'os.chmod', 'os.truncate'}:
        raise AssertionError('unexpected observer operation: ' + event)
sys.addaudithook(on_audit)
try:
    runpy.run_module('research.p3_review_job_state.state', run_name='__main__')
except SystemExit as e:
    if e.code != 0:
        raise
    import json
    print(json.dumps(stats, sort_keys=True), file=sys.stderr)
"""


def require(ok, reason):
    if not ok:
        raise AssertionError(reason)


def cli(args):
    return subprocess.run([sys.executable, "-B", *args], check=True, capture_output=True,
                          timeout=15, text=True)


def inventory(f):
    return json.loads(cli(["-m", "research.memory_required_context.cli", "inbox",
                          "--subscription", str(f["subscription_path"]), "--subscription-sha256",
                          f["subscription_sha256"], "--inbox", str(f["inbox_path"])]).stdout)


def file_sign(path):
    st = path.stat()
    return (routes.sha(path.read_bytes()), st.st_ino, st.st_mode, st.st_mtime_ns)


def snap(root, jobs):
    return {str(p.relative_to(root)): file_sign(p) for p in root.rglob("*")
            if p.is_file() and p != jobs}


def flags(opts):
    return [v for key, val in opts.items() for v in ("--" + key, str(val))]


def verify_variant(variant):
    with tempfile.TemporaryDirectory(prefix="og-c1-repair-") as temp:
        root = Path(temp)
        f = fixture.prepare(root / "memory", variant=variant)
        jobs = root / "synthetic-review-jobs.sqlite"
        pin_path = root / "exact-synthetic-pin.json"
        sub = inbox.load_subscription(f["subscription_path"], f["subscription_sha256"])
        c1, c2, c3 = f["events"]
        pin = {"schema": state.PIN_SCHEMA, "scope": vars(f["scope"]), "review": f["review"],
               "dependency": f["dependency"], "effective_tick": f["tick"], "shard": f["shard"],
               "consumer": sub.consumer, "prior_receipt_sha256": sub.prior_receipt_sha256,
               "layout_sha256": f["layout_sha256"], "subscription_sha256": f["subscription_sha256"],
               "job_id": "bell-chime-review", "sibling_id": "unrelated-sheet-review",
               "completed_receipt_sha256": f["c2_proof"]["receipt_sha256"]}
        for label, event in (("c1", c1), ("c2", c2), ("c3", c3)):
            pin[label] = {"notice_id": event["event_id"], "frontier": event["invalidated_frontier"]}
        pin_path.write_bytes(routes.raw_json(pin))
        psha = routes.sha(pin_path.read_bytes())
        state.initialize(jobs, pin, psha, f["c2_proof"],
                         {"kind": "synthetic-sibling-completion", "result": "sheet binder intact"})
        base = {"jobs": jobs, "pin-sha256": psha}
        scope = vars(f["scope"])
        args = {**base, **scope, "pin": pin_path, "job-id": pin["job_id"], "review": f["review"],
                "layout": f["layout_path"], "subscription": f["subscription_path"], "inbox": f["inbox_path"]}
        def read_jobs():
            return json.loads(cli(["-m", MODULE, "read-jobs", *flags(base)]).stdout)
        start = read_jobs()
        before = inventory(f)
        files = snap(root, jobs)
        require(before["events"] == f["events"] and all(e["delivery_state"] == "PENDING" for e in f["events"]),
                "all three stock notices must start and end pending")
        require(start["completed"][pin["job_id"]]["receipt"] == f["c2_proof"] and not start["pending"],
                "missing exact completed C2 or unexpected start job")

        # Same sequence, scoped and hash-shaped, with a correctly constructed
        # event-ID for a different *unverified* head. Not a corrupt input token.
        fake_cut = {**c2["invalidated_frontier"], "head_sha256": routes.sha(b"fictional unverified head B")}
        require(fake_cut != c2["invalidated_frontier"], "head B accidentally matched")
        fake_id = state.digest({"schema": inbox.EVENT, "consumer": sub.consumer, "shard": sub.shard,
                                "prior_receipt_sha256": sub.prior_receipt_sha256,
                                "scope_layout_sha256": sub.layout_sha256, "frontier": fake_cut})
        require(fake_id not in {e["event_id"] for e in f["events"]}, "unverified ID cannot be in inventory")
        fork = {"event_id": fake_id, "invalidated_frontier": fake_cut}
        cases = [("older_1", c1, "HISTORICAL_PENDING"), ("older_2", c1, "HISTORICAL_PENDING"),
                 ("exact_completed", c2, "DUPLICATE_COMPLETED"), ("same_sequence_wrong_head", fork, "WITHHELD_UNVERIFIED"),
                 ("genuine_newer", c3, "REOPENED_PENDING"), ("exact_newer_repeat", c3, "DUPLICATE_PENDING")]
        if variant != "superseded":
            cases = [(variant, c1, "WITHHELD_UNVERIFIED" if variant == "reason_only" else "HISTORICAL_PENDING")]
        actual = {}
        unchanged = 0
        for name, event, expected in cases:
            cut = event["invalidated_frontier"]
            options = {**args, "notice-id": event["event_id"], "sequence": cut["committed_seq"],
                       "writer-head": cut["head_sha256"]}
            is_new = name == "genuine_newer"
            job_before = file_sign(jobs)
            p = cli(["-c", AUDITED, str(jobs), str(int(is_new)), "present", *flags(options)])
            got, audit = json.loads(p.stdout), json.loads(p.stderr)
            after = read_jobs()
            require(got == state.outcome(expected, int(is_new)), f"{name}: unexpected outcome {got}")
            require(audit["disposable_rw"] == int(is_new), f"{name}: wrong writable connection")
            require(audit["inventory_reads"] == (0 if name == "same_sequence_wrong_head" else 1)
                    and audit["memory_reads"] == int(name in ("genuine_newer", "exact_newer_repeat")),
                    f"{name}: wrong stock call count {audit}")
            if name in ("older_1", "older_2", "reason_only"):
                require(audit["sqlite_ro"] == 3, f"{name}: archived proof was not reread")
            require(after["completed"] == start["completed"], f"{name}: completion or sibling changed")
            if not is_new:
                require(file_sign(jobs) == job_before, f"{name}: no-op rewrote job store")
                unchanged += 1
            want_pending = {}
            if name in ("genuine_newer", "exact_newer_repeat"):
                want_pending[pin["job_id"]] = {
                    "notice_id": c3["event_id"], "sequence": c3["invalidated_frontier"]["committed_seq"],
                    "writer_head": c3["invalidated_frontier"]["head_sha256"],
                    "evidence_receipt_sha256": f["c3_proof"]["receipt_sha256"]}
            require(after["pending"] == want_pending, f"{name}: wrong pending work")
            require(snap(root, jobs) == files, f"{name}: Memory or extra files changed")
            actual[name] = {"offered_notice_id": event["event_id"], "offered_cut": cut, "operator_stdout": got,
                            "read_jobs_stdout": after, "audit": audit}
        end = inventory(f)
        require(end == before, "notice inventory changed")
        return {"c1_inventory_reason": c1["reason"], "initial_job_state": start, "job_transitions": actual,
                "separate_stock_inventory_before": before, "separate_stock_inventory_after": end,
                "all_memory_fixture_bytes_inode_mode_mtime_unchanged": True,
                "job_store_byte_identical_noop_count": unchanged,
                "independent_c3_stock_proof_sha256": f["c3_proof"]["receipt_sha256"]}


if __name__ == "__main__":
    print(json.dumps({v: verify_variant(v) for v in ("superseded", "changed", "reason_only")},
                     ensure_ascii=False, sort_keys=True, indent=2))
