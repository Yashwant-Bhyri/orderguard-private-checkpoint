"""Independent source-open audit for the Path 2 explicit opt-in research CLI."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import re
import sqlite3
import subprocess
import sys
from tempfile import TemporaryDirectory

AUDITOR = Path(__file__).with_name("audit_entry.py")
parser = argparse.ArgumentParser(description=__doc__)
parser.add_argument("cli", type=Path)
args = parser.parse_args()
cli = args.cli.resolve()


def snapshot(db):
    if not db.is_file():
        return None
    conn = sqlite3.connect(db.as_uri() + "?mode=ro", uri=True)
    try:
        names = [r[0] for r in conn.execute(
            "select name from sqlite_schema where type = 'table' order by name")]
        return {
            name: sorted(conn.execute('select * from "' + name.replace('"', '""') + '"').fetchall(), key=repr)
            for name in names
        }
    finally:
        conn.close()


def digest(value):
    return hashlib.sha256(json.dumps(value, sort_keys=True).encode()).hexdigest()


receipt = []
sources = tuple(sorted((cli.parent / "fixtures").glob("*.json")))
assert tuple(x.name for x in sources) == ("archive.json", "initial.json", "unknown.json", "verified.json")
source_before = {x.name: (hashlib.sha256(x.read_bytes()).hexdigest(), x.stat().st_mtime_ns) for x in sources}

with TemporaryDirectory(prefix="independent-path2-") as folder:
    root = Path(folder)
    audit = root / "events.ndjson"
    unknown = root / "unknown.sqlite"
    verified = root / "verified.sqlite"

    def run(db, label, *parts):
        before = snapshot(db)
        process = subprocess.run([sys.executable, "-B", str(AUDITOR), str(cli),
                                  "--db", str(db), *parts],
                                 env={**os.environ, "P2_AUDIT_FILE": str(audit)},
                                 capture_output=True, text=True, check=False)
        if process.returncode != 0:
            raise AssertionError((label, process.returncode, process.stdout, process.stderr))
        assert not process.stderr, (label, process.stderr)
        view = json.loads(process.stdout)
        accesses = []
        for line in audit.read_text().splitlines():
            name, mode, flags = json.loads(line)
            path = Path(name).relative_to(cli.parent)
            # The probe is invoked with -B; allow import-only source/bytecode opens.
            if path.suffix in {".py", ".pyc"}:
                continue
            assert flags & os.O_ACCMODE == os.O_RDONLY, (label, path, flags)
            accesses.append(path.as_posix())
        after = snapshot(db)
        receipt.append({
            "row": label, "fixture_opens": accesses,
            "stdout_record": view, "state_before": digest(before), "state_after": digest(after),
        })
        return view, accesses, before, after

    initial, initial_reads, _, first_state = run(unknown, "initial/unknown", "start", "--variant", "unknown")
    assert initial_reads == ["fixtures/initial.json"]
    assert initial["disposition"] == "unresolved"
    assert not initial.get("requested")
    assert not re.search(r"(?i)\b(?:please|would you like|can i|recommend|request another)\b", json.dumps(initial))

    for event, tick, reason in [
        (None, "12", "no-opt-in"),
        ("ack", "12", "not-read-consent"),
        ("wrong-scope", "12", "scope-mismatch"),
        ("wrong-case", "12", "scope-mismatch"),
        ("wrong-source", "12", "scope-mismatch"),
        ("stale", "12", "scope-mismatch"),
        ("expired", "12", "not-fresh"),
        ("premature", "12", "not-fresh"),
        ("wrong-budget", "12", "wrong-budget"),
        ("exact", "14", "not-fresh"),
    ]:
        option = [] if event is None else ["--event", event]
        view, opens, before, after = run(unknown, "exact at expiry" if tick == "14" else event or "absent", "resume", "--tick", tick, *option)
        assert opens == [], (event, opens)
        assert view["disposition"] == "unresolved" and not view.get("requested"), (event, view)
        assert view["reason"] == reason and before == after == first_state, (event, view)

    negative, negative_reads, before, after = run(unknown, "exact/unknown", "resume", "--tick", "12", "--event", "exact")
    assert negative_reads == ["fixtures/unknown.json"]
    assert negative["disposition"] == "unresolved" and not negative.get("requested"), negative
    assert before != after
    used_state = after
    replay, opens, before, after = run(unknown, "fresh-process replay/unknown", "resume", "--tick", "12", "--event", "exact")
    assert not opens and replay["disposition"] == "unresolved" and not replay.get("requested"), replay
    assert before == after == used_state

    initial_positive, positive_init_reads, _, _ = run(verified, "initial/verified", "start", "--variant", "verified")
    assert initial_positive["disposition"] == "unresolved" and not initial_positive.get("requested")
    assert positive_init_reads == initial_reads
    positive, positive_reads, before, after = run(verified, "exact/verified", "resume", "--tick", "12", "--event", "exact")
    assert positive_reads == ["fixtures/verified.json"]
    assert positive["disposition"] == "verified" and not positive.get("requested"), positive
    assert before != after
    used_state = after
    replay_positive, opens, before, after = run(verified, "fresh-process replay/verified", "resume", "--tick", "12", "--event", "exact")
    assert not opens and replay_positive["disposition"] == "verified" and not replay_positive.get("requested")
    assert before == after == used_state

assert source_before == {x.name: (hashlib.sha256(x.read_bytes()).hexdigest(), x.stat().st_mtime_ns) for x in sources}
print(json.dumps({
    "observations": receipt,
    "fixture_sha256": {name: sha for name, (sha, _) in source_before.items()},
    "source_bytes_and_mtime_unchanged": True,
}, indent=2))
