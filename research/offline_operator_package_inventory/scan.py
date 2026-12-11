"""Read Git blobs, never import a bundled module. Output is NOT import closure."""
import argparse
import ast
from collections import deque
import hashlib
import importlib.util
import json
from pathlib import PurePosixPath
import re
import subprocess
import sys

ROOTS = (
    "research/offline_operator_wire/runner.py",
    "research/offline_operator_wire/callback/bridge.py",
    "research/offline_operator_wire/callback/tool.py",
    "research/offline_operator_wire/lineage.py",
    "research/system_one_recipient_stdio/recipient.py",
)
# Existing static source contract. The transport prepends this local directory
# before importing a bare name. Report the edit even though its target is known.
PINNED_BARE = {
    ("research/system_one_recipient_opencode/run.py", "probe"):
        "research/memory_architecture/native_compaction_next_request_v1/probe.py",
}
EXEC_PRIMITIVES = {"exec", "eval", "__import__", "import_module", "run_module", "run_path",
                   "spec_from_file_location", "SourceFileLoader", "Popen", "run", "copyfile"}
MODULE_TOKEN = re.compile(r"research(?:\.[A-Za-z0-9_]+)+")
REFERENCE_VERSION = (3, 12, 12, "final", 0)
RUNTIME_REQUIRED = "static inventory requires final CPython 3.12.12"
STDLIB_SOURCE = "sys.stdlib_module_names"


class UnsupportedInterpreter(ValueError):
    pass


def classification_input(runtime):
    version = tuple(runtime.version_info)
    implementation = runtime.implementation.name
    if implementation != "cpython" or version != REFERENCE_VERSION:
        raise UnsupportedInterpreter(RUNTIME_REQUIRED)
    names = getattr(runtime, "stdlib_module_names", None)
    if type(names) is not frozenset or not names or not all(
            type(n) is str and n.isascii() and n.isidentifier() for n in names):
        raise UnsupportedInterpreter(RUNTIME_REQUIRED + " with a valid " + STDLIB_SOURCE)
    ordered = sorted(names)
    canonical = json.dumps(ordered, ensure_ascii=True, separators=(",", ":")).encode("ascii")
    return ({"implementation": implementation, "version": ".".join(map(str, version[:3]))},
            {"source": STDLIB_SOURCE, "module_names": ordered,
             "module_names_sha256": hashlib.sha256(canonical).hexdigest()}, names)


def git(*args):
    return subprocess.check_output(["git", *args])


def graph(ref, read=git):
    if not re.fullmatch("[a-f0-9]{40}", ref):
        raise ValueError("exact Git pin required")
    interpreter, classification, stdlib_names = classification_input(sys)
    names = set(read("ls-tree", "-rz", "--name-only", ref, "--", "research", "python").decode().split("\0"))
    directories = {str(parent) for path in names if path for parent in PurePosixPath(path).parents}
    pending = deque(ROOTS)
    scanned = {}
    external, boundary, assets = set(), set(), set()

    def module(path, qualified, line, *, literal=False):
        mapped = PINNED_BARE.get((path, qualified))
        stem = qualified.replace(".", "/")
        candidates = [p for p in (stem + ".py", stem + "/__init__.py") if p in names]
        if mapped:
            candidates.append(mapped)
            boundary.add((path, line, "bare import resolved by checked-in path edit: " + qualified))
        for sub in range(1, len(qualified.split("."))):
            init = "/".join(qualified.split(".")[:sub]) + "/__init__.py"
            if init in names:
                pending.append(init)
        if candidates:
            pending.extend(candidates)
        else:
            top = qualified.split(".")[0]
            if not literal and top not in stdlib_names and stem not in directories:
                external.add((path, line, qualified))

    while pending:
        path = pending.popleft()
        if path in scanned:
            continue
        if len(scanned) >= 200 or path not in names:
            raise ValueError("scan bound or absent root")
        source = read("show", ref + ":" + path)
        if len(source) > 512 * 1024:
            raise ValueError("source too large for census")
        scanned[path] = {"path": path, "sha256": hashlib.sha256(source).hexdigest()}
        for parent in PurePosixPath(path).parents:
            init = str(parent / "__init__.py")
            if init in names:
                pending.append(init)
        package = ".".join(PurePosixPath(path).parts[:-1])
        for node in ast.walk(ast.parse(source, filename=path)):
            if isinstance(node, ast.Import):
                for row in node.names:
                    module(path, row.name, node.lineno)
            elif isinstance(node, ast.ImportFrom):
                root = node.module or ""
                if node.level:
                    root = importlib.util.resolve_name("." * node.level + root, package)
                module(path, root, node.lineno)
                for row in node.names:
                    module(path, root + "." + row.name, node.lineno, literal=True)
            elif isinstance(node, ast.Call):
                fn = node.func
                if isinstance(fn, ast.Attribute):
                    called = fn.attr
                    # A .run method on an arbitrary object is not necessarily
                    # a subprocess, so retain it as an inspection point.
                    if called in EXEC_PRIMITIVES or ast.unparse(fn.value) == "sys.path":
                        boundary.add((path, node.lineno, ast.unparse(fn)))
                elif isinstance(fn, ast.Name) and fn.id in EXEC_PRIMITIVES - {"run"}:
                    boundary.add((path, node.lineno, fn.id))
            elif isinstance(node, ast.Constant) and isinstance(node.value, str):
                value = node.value
                if MODULE_TOKEN.fullmatch(value):
                    module(path, value, node.lineno, literal=True)
                elif len(value) <= 128 and value.endswith((".mjs", ".py")):
                    assets.add((path, node.lineno, value))

    def rows(source, name):
        return [{"path": path, "line": line, name: value} for path, line, value in sorted(source)]

    return {"schema": "og.static-python-source-inventory/v2", "base": ref, "roots": list(ROOTS),
            "interpreter": interpreter, "stdlib_classification": classification,
            "status": "STATIC_ONLY_NOT_CLOSURE", "python_modules": sorted(scanned.values(), key=lambda x:x["path"]),
            "third_party_or_unresolved": rows(external, "import"), "review_edges": rows(boundary, "call"),
            "asset_literals_to_bind_separately": rows(assets, "literal")}


def main(argv=None):
    parser = argparse.ArgumentParser()
    parser.add_argument("--base", required=True)
    args = parser.parse_args(argv)
    try:
        result = graph(args.base)
    except UnsupportedInterpreter as exc:
        parser.error(str(exc))
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
