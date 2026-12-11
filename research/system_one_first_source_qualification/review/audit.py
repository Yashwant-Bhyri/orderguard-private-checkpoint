"""Independent frozen oracle for the public-synthetic first-source qualifier."""
import hashlib
import json
import os
from pathlib import Path
import runpy
import subprocess
import sys

HERE = Path(__file__).resolve().parent
MODULE = "research.system_one_first_source_qualification.read"
SCENE = "quartz-raft"
REV = 38
FIELD = "cue"

# Deliberately unequal character/byte offsets and lengths; decoys are explicit.
BODIES = {
    "brass.txt": "color: blå\ncue: Téa 🪶\nanchor: north\n".encode(),
    "prism.txt": "color: 霜\ncue: Écho λ\nanchor: south\n".encode(),
    "double.txt": "cue: graphite alternate\n".encode(),
    "unmarked.txt": "color: 青\npre_cue: do not treat as cue\nanchor: east\n".encode(),
    "retired.txt": "cue: wrong revision\n".encode(),
    "neighbor.txt": "cue: wrong scene\n".encode(),
}

def sha(data):
    return hashlib.sha256(data).hexdigest()

def canonical(obj):
    return (json.dumps(obj, ensure_ascii=False, separators=(",", ":"), sort_keys=True) + "\n").encode()

def row(source, file, fmt, scene=SCENE, revision=REV):
    return {
        "source": source, "file": file, "format": fmt, "scene": scene,
        "revision": revision, "sha256": sha(BODIES[file]),
    }

INK = row("F17", "brass.txt", "ink")
PROJ = row("J53", "prism.txt", "projection")
OLD = row("X22", "retired.txt", "ink", revision=37)
OTHER = row("R16", "neighbor.txt", "projection", scene="obsidian-raft")
EXTRA = row("C19", "double.txt", "ink")
NOFIELD = row("T22", "unmarked.txt", "ink")
CAT = [OLD, OTHER, PROJ, INK]

def denied(status, reason):
    return {"status": status, "reason": reason}

def verified(source, offsets, excerpt):
    return {"status": "verified", "source": source, "revision": REV,
            "range": offsets, "excerpt": excerpt}

# Exact ranges are not computed via the parser or searched dynamically.
INK_OUT = verified("F17", [12, 26], "cue: Téa 🪶")
PROJ_OUT = verified("J53", [11, 24], "cue: Écho λ")
UNBOUND = denied("withheld", "scope_unbound")
ABSENT = denied("unavailable", "selected_source_unavailable")
MISSING = denied("withheld", "required_evidence_missing")

# name, format, catalog, withheld filenames, output, expected body opens (filename, success)
CASES = [
    ("ink", "ink", CAT, [], INK_OUT, [("brass.txt", True)]),
    ("projection", "projection", CAT, [], PROJ_OUT, [("prism.txt", True)]),
    ("reversed-ink", "ink", list(reversed(CAT)), [], INK_OUT, [("brass.txt", True)]),
    ("reversed-projection", "projection", list(reversed(CAT)), [], PROJ_OUT, [("prism.txt", True)]),
    ("unbound", None, CAT, [], UNBOUND, []),
    ("ambiguous", "ink", [EXTRA, *CAT], [], UNBOUND, []),
    ("absent", "ink", CAT, ["brass.txt"], ABSENT, [("brass.txt", False)]),
    ("missing-field", "ink", [NOFIELD, PROJ, OLD, OTHER], [], MISSING, [("unmarked.txt", True)]),
]

def freeze():
    root = HERE / "fixtures"
    root.mkdir(exist_ok=True)
    for name, fmt, catalog, excluded, expected, opened in CASES:
        case = root / name
        case.mkdir(exist_ok=True)
        sources = case / "sources"
        sources.mkdir(exist_ok=True)
        request = {"scene": SCENE, "revision": REV, "field": FIELD}
        if fmt is not None:
            request["format"] = fmt
        expected_files = {f"sources/{filename}": value for filename, value in BODIES.items()
                          if filename not in excluded}
        expected_files.update({"request.json": canonical(request), "catalog.json": canonical(catalog),
                               "expected.json": canonical(expected), "opens.json": canonical(opened)})
        for filename, data in expected_files.items():
            (case / filename).write_bytes(data)
        existing = {p.relative_to(case).as_posix(): p.read_bytes()
                    for p in case.rglob("*") if p.is_file()}
        assert existing == expected_files, name
    for out, row_ in [(INK_OUT, INK), (PROJ_OUT, PROJ)]:
        start, end = out["range"]
        assert BODIES[row_["file"]][start:end].decode() == out["excerpt"]
    lines = []
    for p in sorted(root.rglob("*")):
        if p.is_file():
            lines.append(f"{sha(p.read_bytes())}  {p.relative_to(HERE)}")
    lines.append(f"{sha(Path(__file__).read_bytes())}  audit.py")
    (HERE / "prefreeze.sha256").write_text("\n".join(lines) + "\n")
    print(sha((HERE / "prefreeze.sha256").read_bytes()), "prefreeze.sha256")

def check_frozen():
    manifest = HERE / "prefreeze.sha256"
    for line in manifest.read_text().splitlines():
        expected, key = line.split("  ", 1)
        assert sha((HERE / key).read_bytes()) == expected, key
    return sha(manifest.read_bytes())

def snapshot(root):
    return {p.relative_to(root).as_posix():
            (("link", os.readlink(p)) if p.is_symlink() else
             ("dir", p.stat().st_mode) if p.is_dir() else
             ("file", p.stat().st_mode, p.stat().st_mtime_ns, sha(p.read_bytes())))
            for p in root.rglob("*")}

def execute(case, trace):
    root = (case / "sources").resolve()
    source_names = set(BODIES)
    opens = []
    events = []
    original = os.open

    def body_name(path, dir_fd=None):
        if isinstance(path, int):
            return None
        path = Path(os.fsdecode(path))
        if not path.is_absolute() and dir_fd is not None:
            try:
                path = Path(os.readlink(f"/proc/self/fd/{dir_fd}")) / path
            except OSError:
                return None
        if path.is_absolute() or len(path.parts) > 1:
            try:
                candidate = path.absolute().relative_to(root)
            except ValueError:
                return None
            return candidate.as_posix()
        if path.name in source_names:
            # CPython's 'open' audit event does not include dir_fd.
            return path.name
        return None

    def hook(event, args):
        if event == "open":
            name = body_name(args[0])
            if name is not None:
                events.append(name)

    def counted(path, flags, mode=0o777, *, dir_fd=None):
        name = body_name(path, dir_fd=dir_fd)
        try:
            result = original(path, flags, mode, dir_fd=dir_fd)
        except OSError:
            if name is not None:
                opens.append([name, False])
            raise
        if name is not None:
            opens.append([name, True])
        return result

    sys.addaudithook(hook)
    os.open = counted
    sys.argv[:] = [MODULE, "--request", str(case / "request.json"),
                   "--catalog", str(case / "catalog.json"), "--sources", str(root)]
    try:
        runpy.run_module(MODULE, run_name="__main__", alter_sys=True)
    finally:
        os.open = original
        trace.write_bytes(canonical({"os_open": opens, "audit_open": events}))

def verify(repo, pin):
    manifest = check_frozen()
    before = snapshot(HERE / "fixtures")
    rows = []
    for name, *_ in CASES:
        case = HERE / "fixtures" / name
        trace = HERE / f"trace-{name}.json"
        if trace.exists():
            trace.unlink()
        p = subprocess.run([sys.executable, "-B", "-E", str(Path(__file__).resolve()), "exec",
                            str(case), str(trace)], cwd=repo, capture_output=True, timeout=10,
                           env={**os.environ, "PYTHONHASHSEED": "0"})
        observed_trace = json.loads(trace.read_bytes()) if trace.exists() else None
        expected = (case / "expected.json").read_bytes()
        expected_opens = json.loads((case / "opens.json").read_bytes())
        expected_trace = {"os_open": expected_opens, "audit_open": [x[0] for x in expected_opens]}
        this = {"case": name, "exit": p.returncode, "stdout": p.stdout.decode(errors="replace"),
                "stderr": p.stderr.decode(errors="replace"), "trace": observed_trace,
                "pass": p.returncode == 0 and p.stdout == expected and p.stderr == b""
                        and observed_trace == expected_trace}
        rows.append(this)
    after = snapshot(HERE / "fixtures")
    receipt = {"prefreeze_sha256": manifest, "pin": pin, "cases": rows,
               "fixture_snapshot_unchanged": before == after}
    path = HERE / "receipt.json"
    path.write_bytes(canonical(receipt))
    print(sha(path.read_bytes()), path)
    for row_ in rows:
        print(row_["case"], "PASS" if row_["pass"] else "FAIL", row_["trace"])
    print("fixture_snapshot_unchanged", before == after)
    return 0 if all(row_["pass"] for row_ in rows) and before == after else 1

if __name__ == "__main__":
    if sys.argv[1] == "freeze":
        freeze()
    elif sys.argv[1] == "verify":
        raise SystemExit(verify(Path(sys.argv[2]).resolve(), sys.argv[3]))
    elif sys.argv[1] == "exec":
        sys.path.insert(0, os.getcwd())
        execute(Path(sys.argv[2]), Path(sys.argv[3]))
