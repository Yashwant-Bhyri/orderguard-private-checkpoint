"""One subprocess-level host preparation, pinned health and publication workflow."""
from dataclasses import asdict
import json
from pathlib import Path
import subprocess
import sys
import tempfile

from ..decision_memory_routes import routes
from ..memory_book_shards import registry
from ..memory_native_tool import server as native
from ..memory_source_intake.intake import Enrollment, Event, Intake
from ..memory_source_intake.verify import selected
from .cli import HEALTH


def need(ok, why):
    if not ok:
        raise RuntimeError(why)


def cli(action, *args):
    return subprocess.run([sys.executable, "-B", "-m", "research.memory_operator.cli", action, *map(str, args)],
                          capture_output=True, timeout=20, check=False)


def expect(action, args, code, status):
    got = cli(action, *args)
    need(got.returncode == code and not got.stderr, f"{action} did not exit {code}")
    reply = json.loads(got.stdout)
    need(reply["status"] == status, f"{action} did not yield {status}")
    if action == "health":
        need(set(reply) == {"schema", "status", "shard", "committed_seq", "published_seq",
                            "evidence_verified", "authorizes_action"}
             and reply["schema"] == HEALTH and reply["evidence_verified"] is False
             and reply["authorizes_action"] is False and b"Fictional" not in got.stdout,
             "health exposed content or overstated evidence")
    return reply


def scenario(root):
    scope = routes.Scope("synthetic", "nursery", "g1")
    owner = Enrollment(scope, "fixture-publisher")
    sub = root / "nursery"
    sub.mkdir()
    writer = sub / registry.WRITER

    def event(key, claim, kind, text, target=None, req=()):
        return Event(scope, owner.producer, key, claim, kind, text, selected(text, text),
                     target_arrival_id=target, requires=req)

    first = (event("arrival-a", "allowance", "source", "Fictional limit: 25 trays."),
             event("review-a", "review", "decision", "Fictional basis.", req=("arrival-a",)))
    later = (event("arrival-b", "allowance", "revision", "Fictional correction: 15 trays.",
                   target="arrival-a"),)

    def append(path, events):
        with Intake(path, owner) as source:
            for change in events:
                need(source.ingest(change).status == "APPLIED", f"{change.arrival_id} not committed")
            cut = source.store.capture(scope, 2)
            return native.Frontier(cut.committed_seq, cut.head_sha256)

    old = append(writer, first)
    need(append(root / "preflight.sqlite", first) == old, "independent fixture head differs")
    amended = append(root / "preflight.sqlite", later)
    enrolled = {"schema": native.ENROLLMENT_SCHEMA, "scope": asdict(scope), "producer": owner.producer,
                "effective_tick": 2, "roots": ["review"], "query": "", "optional_limit": 0,
                "byte_budget": 16384, "publications": [asdict(old), asdict(amended)]}
    wire = routes.raw_json(enrolled)
    (sub / registry.ENROLLMENT).write_bytes(wire)
    book = "nursery:nursery:" + routes.sha(wire)
    absent = root / "missing"
    absent.mkdir()
    (absent / registry.ENROLLMENT).write_bytes(wire)
    fake_book = "not-ready:missing:" + routes.sha(wire)
    layout_path = root / "layout.json"
    lock = sub / registry.LOCK
    publication = sub / registry.PUBLICATION
    writer_before = routes.sha(writer.read_bytes())
    _ = expect("prepare", ["--layout", layout_path, "--book", book, "--book", fake_book],
               2, "PREPARE_UNAVAILABLE")
    need(not os_path_set(layout_path, lock, absent / registry.WRITER, absent / registry.LOCK),
         "failed preflight created storage or a layout")
    prepared = expect("prepare", ["--layout", layout_path, "--book", book], 0, "PREPARED")
    pinned = prepared["layout_sha256"]
    layout_bytes = layout_path.read_bytes()
    need(prepared["shards"] == 1 and pinned == routes.sha(layout_bytes) and lock.is_file()
         and not publication.exists() and routes.sha(writer.read_bytes()) == writer_before,
         "prepare wrote a database/publication or returned a wrong pin")
    _ = expect("prepare", ["--layout", layout_path, "--book", book], 2, "LAYOUT_EXISTS")
    need(layout_path.read_bytes() == layout_bytes, "layout replaced on retry")
    host_args = ["--layout", layout_path, "--layout-sha256", pinned]
    scoped = host_args + ["--shard", "nursery"]
    _ = expect("verify", host_args, 0, "VERIFIED")
    _ = expect("verify", ["--layout", layout_path, "--layout-sha256", "8" * 64],
               2, "LAYOUT_UNAVAILABLE")
    unknown = cli("mcp", *host_args, "--shard", "unknown")
    need(unknown.returncode == 2 and not unknown.stdout and b"Memory operator" in unknown.stderr,
         "unknown MCP route inherited an stdout fallback")

    missing = expect("health", scoped, 3, "PUBLICATION_UNAVAILABLE")
    need(missing["committed_seq"] == old.committed_seq and missing["published_seq"] is None
         and not publication.exists(), "health implicitly published")
    published = expect("publish", scoped + ["--sequence", old.committed_seq, "--head-sha256", old.head_sha256,
                                             "--initialize"], 0, "PUBLISHED")
    pub_bytes = publication.read_bytes()
    need(routes.sha(pub_bytes) == published["publication_sha256"], "published receipt not exact")
    aligned = expect("health", scoped, 0, "PUBLICATION_ALIGNED")
    need(aligned["committed_seq"] == aligned["published_seq"] == old.committed_seq, "wrong aligned cut")
    need(append(writer, later) == amended, "wrong updated source cut")
    lag = expect("health", scoped, 3, "PUBLICATION_LAG")
    need(lag["committed_seq"] == amended.committed_seq and lag["published_seq"] == old.committed_seq
         and publication.read_bytes() == pub_bytes, "lag was hidden or health republished")
    need(layout_path.read_bytes() == layout_bytes, "manifest changed during operation")
    return {"schema": "og.memory-operator.dev-observation/v1", "prepared_existing_writer": True,
            "created_only_missing_stable_lock_and_new_manifest": True, "wrong_pin_refused": True,
            "no_overwrite": True, "uninitialized_scope_stayed_untouched": True,
            "unknown_mcp_route_no_stdout_fallback": True, "metadata_only": True,
            "publication_states": [missing["status"], aligned["status"], lag["status"]],
            "cut_pairs": [[r["committed_seq"], r["published_seq"]] for r in (missing, aligned, lag)],
            "implicit_publication": False}


def os_path_set(*paths):
    return any(p.exists() or p.is_symlink() for p in paths)


if __name__ == "__main__":
    with tempfile.TemporaryDirectory(prefix="og-operator-cli-") as work:
        print(json.dumps(scenario(Path(work).resolve()), sort_keys=True, indent=2))
