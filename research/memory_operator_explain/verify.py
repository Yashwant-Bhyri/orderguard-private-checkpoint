"""Independent-process author smoke on disposable synthetic #20 books. Run from a compatible checkout."""
from contextlib import contextmanager
from concurrent.futures import ThreadPoolExecutor
from hashlib import sha256
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

from ..decision_memory_routes import routes
from ..memory_book_shards import registry as r
from ..memory_native_tool import server as native
from ..memory_source_intake.intake import Enrollment, Event, Intake, Span

MODULE = "research.memory_operator_explain.inspect_layout"
VALID = "PHYSICAL_ROUTES_MATCH"
A = "SELECTED_WRITER_DISPLACED"
B = "OTHER_WRITER_DISPLACED"
GLOBAL = "GLOBAL_OR_UNCLASSIFIED"


def need(test, msg):
    if not test:
        raise ValueError(msg)


def make(root, name):
    directory = root / name
    directory.mkdir()
    scope = routes.Scope("fictional", name, "g1")
    producer = "fixture-" + name
    with Intake(directory / r.WRITER, Enrollment(scope, producer)) as writer:
        note = "Fictional shelf."
        span = Span(0, len(note.encode()), sha256(note.encode()).hexdigest())
        need(writer.ingest(Event(scope, producer, "source", "item", "source", note, span)).status == "APPLIED", "source intake")
        cut = writer.store.capture(scope, 1)
    (directory / r.LOCK).touch()
    settings = routes.raw_json({"schema": native.ENROLLMENT_SCHEMA, "scope": scope.__dict__,
                "producer": producer, "effective_tick": 1, "roots": ["item"], "query": "",
                "byte_budget": 4096, "optional_limit": 0, "publications":
                [{"committed_seq": cut.committed_seq, "head_sha256": cut.head_sha256}]})
    (directory / r.ENROLLMENT).write_bytes(settings)
    return name, routes.sha(settings)


def snapshot(root):
    result = {}
    for p in sorted(root.rglob("*")):
        s = p.lstat()
        h = os.readlink(p) if p.is_symlink() else routes.sha(p.read_bytes()) if p.is_file() else None
        result[str(p.relative_to(root))] = (s.st_dev, s.st_ino, s.st_mode, s.st_nlink, s.st_mtime_ns, h)
    return result


def run(root):
    names = ("first", "second")
    specs = {n: make(root, n) for n in names}
    raw = routes.raw_json(r.make_layout(root, specs))
    path = root / "layout.json"
    path.write_bytes(raw)
    pin = routes.sha(raw)
    orig_files = {n: (root / n / r.WRITER).read_bytes() for n in names}
    phases = []
    commands = 0

    def observe(phase, expected, *, digest=pin, requested=names):
        nonlocal commands
        pre = snapshot(root)
        def command(args):
            n, want = args
            proc = subprocess.run([sys.executable, "-B", "-m", MODULE, "--layout", str(path),
                                   "--layout-sha256", digest, "--shard", n], capture_output=True,
                                   timeout=45, check=False)
            need(proc.returncode == (0 if want == VALID else 2) and not proc.stderr, "CLI exit/diagnostics: " + phase)
            result = json.loads(proc.stdout)
            need(result == {"schema": "og.memory-operator.explain/v1", "status": want,
                            "authorizes_action": False, "evidence_verified": False}, "unexpected disclosure/status: " + phase)
            return want
        with ThreadPoolExecutor(max_workers=2) as pool:
            seen = list(pool.map(command, zip(requested, expected, strict=True)))
        commands += len(seen)
        need(pre == snapshot(root), "operator changed fixture: " + phase)
        phases.append([phase, seen])

    @contextmanager
    def away(file):
        hold = file.with_name(file.name + ".held")
        file.rename(hold)
        try:
            yield hold
        finally:
            if file.exists() or file.is_symlink():
                file.unlink()
            hold.rename(file)

    first, second = [root / n / r.WRITER for n in names]
    observe("baseline", [VALID, VALID])
    with away(first) as held:
        observe("one_writer_missing", [A, B])
        shutil.copyfile(held, first)
        need(first.stat().st_ino != held.stat().st_ino and first.read_bytes()==held.read_bytes(), "copy identity")
        observe("same_bytes_other_file", [A, B])
        with away(second):
            observe("two_changed_writers", [GLOBAL, GLOBAL])
        observe("untrusted_layout_pin", [GLOBAL, GLOBAL], digest="f"*64)
        observe("unknown_member", [GLOBAL], requested=("not-enrolled",))
    with away(first):
        first.symlink_to(second)
        observe("linked_writer", [GLOBAL, GLOBAL])
    with away(root / names[0] / r.LOCK) as lock:
        shutil.copyfile(lock, root / names[0] / r.LOCK)
        observe("changed_stable_lock", [GLOBAL, GLOBAL])
    with away(root / names[0] / r.ENROLLMENT):
        (root / names[0] / r.ENROLLMENT).write_bytes(b"{}")
        observe("changed_enrollment", [GLOBAL, GLOBAL])
    observe("originals_returned", [VALID, VALID])
    need(all((root/n/r.WRITER).read_bytes() == data for n,data in orig_files.items()), "original bytes")
    return {"schema":"og.memory-operator.explain.author-smoke/v1","cli_subprocesses":commands,
            "checkouts":{"operator":"f5f2149658b0d03a0744b11f0784250c69ac53bc"},
            "phases":phases, "fixture_unchanged_across_each_cli_call_group":True,
            "no_authority_or_evidence_claim":True}

if __name__ == "__main__":
    with tempfile.TemporaryDirectory() as tmp:
        print(json.dumps(run(Path(tmp)), indent=2, sort_keys=True))
