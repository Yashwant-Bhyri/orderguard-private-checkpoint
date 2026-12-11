"""Fresh-process author fixture. Run python -B -m research...author_check."""
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import tempfile

MODULE = "research.system_one_first_source_qualification.read"
AUDIT = """
import json, os, runpy, sys
from pathlib import Path
name = sys.argv.pop(1)
root = Path(sys.argv[sys.argv.index('--sources')+1])
original = os.open
def wrapped(path, flags, *args, **kw):
    observe = Path(path).parent == root if isinstance(path, (str, os.PathLike)) else False
    if observe:
        assert flags & os.O_ACCMODE == os.O_RDONLY
    try:
        fd = original(path, flags, *args, **kw)
    except OSError:
        if observe:
            print(json.dumps([Path(path).name, False]), file=sys.stderr)
        raise
    if observe:
        print(json.dumps([Path(path).name, True]), file=sys.stderr)
    return fd
os.open = wrapped
runpy.run_module(name, run_name='__main__', alter_sys=True)
"""

def wire(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(",", ":")) + "\n"


def main():
    with tempfile.TemporaryDirectory() as scratch:
        root = Path(scratch)
        sources = root / "sources"
        sources.mkdir()
        catalog_path, request_path = root / "catalog.json", root / "review.json"
        common = {"scene": "K27", "revision": 4}
        rows = []
        originals = {}
        for source, rev, fmt, label in (
            ("I9", 4, "ink", "cue: cobalt."),
            ("P6", 4, "projection", "cue: amber."),
            ("H3", 3, "projection", "cue: archived-amber."),
            ("J2", 4, "projection", "cue: another-sheet."),
        ):
            file = source + ".txt"
            original = f"Archive: éclair\n{label}\n".encode()
            (sources / file).write_bytes(original)
            originals[source] = original
            rows.append({**common, "revision": rev, "format": fmt, "source": source,
                         "file": file, "sha256": hashlib.sha256(original).hexdigest()})
        output = []
        request = {**common, "field": "cue"}

        def invoke(case, req, catalog, opens, disposition):
            catalog_path.write_text(wire(catalog))
            request_path.write_text(wire(req))
            def snapshot():
                return {str(p.relative_to(root)): (p.read_bytes(), p.stat().st_mtime_ns)
                        for p in root.rglob("*") if p.is_file()}
            before = snapshot()
            flags = ["--request", str(request_path), "--catalog", str(catalog_path),
                     "--sources", str(sources)]
            normal = subprocess.run([sys.executable, "-B", "-m", MODULE, *flags],
                                    capture_output=True, text=True, check=True)
            traced = subprocess.run([sys.executable, "-B", "-c", AUDIT, MODULE, *flags],
                                    capture_output=True, text=True, check=True)
            trace = [json.loads(line) for line in traced.stderr.splitlines()]
            assert trace == opens, (case, trace)
            assert not normal.stderr and normal.stdout == traced.stdout == wire(disposition), (case, normal, traced)
            assert before == snapshot(), case
            output.append({"case": case, "attempts": len(trace), "opens": sum(v[1] for v in trace),
                           "trace": trace, "stdout": normal.stdout, "exit": normal.returncode})

        for perm in (rows[:3], list(reversed(rows[:3]))):
            for fmt, src, val in (("ink", "I9", "cue: cobalt."), ("projection", "P6", "cue: amber.")):
                prefix = len("Archive: éclair\n".encode())
                invoke(fmt + ("-reversed" if perm[0]["source"] == "H3" else ""),
                       {**request, "format": fmt}, perm, [[src + ".txt", True]],
                       {"status": "verified", "source": src, "revision": 4, "excerpt": val,
                        "range": [prefix, prefix + len(val.encode())]})
        withheld = {"status": "withheld", "reason": "scope_unbound"}
        invoke("unbound", request, rows[:3], [], withheld)
        proj = {**request, "format": "projection"}
        invoke("ambiguous", proj, rows, [], withheld)
        (sources / "P6.txt").unlink()
        invoke("absent", proj, rows[:3], [["P6.txt", False]],
               {"status": "unavailable", "reason": "selected_source_unavailable"})
        no_field = b"Archive: no current cue.\n"
        (sources / "P6.txt").write_bytes(no_field)
        altered = [{**v, "sha256": hashlib.sha256(no_field).hexdigest()} if v["source"] == "P6" else v
                   for v in rows[:3]]
        invoke("missing-field", proj, altered, [["P6.txt", True]],
               {"status": "withheld", "reason": "required_evidence_missing"})
        invoke("wrong-original", proj, rows[:3], [["P6.txt", True]],
               {"status": "withheld", "reason": "source_integrity_unverified"})
        invoke("seeded-choice", {**proj, "choice": "P6"}, rows[:3], [],
               {"status": "withheld", "reason": "invalid_input"})
        print(json.dumps(output, ensure_ascii=False, indent=2, sort_keys=True))

if __name__ == "__main__":
    main()
