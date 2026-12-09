"""Replay the original frozen witness or read its scenario through the new native CLI; offline."""
import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import subprocess
import sys
from tempfile import TemporaryDirectory
from types import ModuleType
from unittest.mock import patch

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[2]
FROZEN = HERE.parent / "c16_scope_coverage"
BASE = "28714a04d755740e80d2ffd954a5454ef9a927d9"
sys.path.insert(0, str(ROOT / "python"))
from orderguard_review import cli, evaluate


def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


def before():
    # Select the exact pre-migration evaluator/formatter. Never rewrite the legacy witness or its pins.
    w = load("frozen_scope_witness", FROZEN / "report.py")
    expected = (FROZEN / "observed.json").read_bytes()
    if hashlib.sha256(expected).hexdigest() != "22199ab255f822709190a775b4eac14103f41b1be288182805926cb72e09f746":
        raise RuntimeError("historical observation changed")
    with TemporaryDirectory() as directory:
        w.ROOT = Path(directory)
        for rel, pin in json.loads(expected)["source_pins"].items():
            raw = ((ROOT / rel).read_bytes() if rel.endswith(("/scope.py", "/labelled_scope.py")) else
                   subprocess.check_output(["git", "-C", str(ROOT), "show", f"{BASE}:{rel}"]))
            if hashlib.sha256(raw).hexdigest() != pin:
                raise RuntimeError(f"historical input unavailable: {rel}")
            dest = w.ROOT / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(raw)
        w.CASES = w.ROOT / "python/orderguard_review/labelled_scope.py"
        w.PUBLISHER = w.ROOT / "scripts/build_site_data.py"
        py = w.ROOT / "python/orderguard_review/evaluate.py"
        w.E = ModuleType("orderguard_review._scope_before_coverage")
        w.E.__package__ = "orderguard_review"
        exec(compile(py.read_bytes(), str(py), "exec"), w.E.__dict__)
        got = (json.dumps(w.witness(), sort_keys=True, indent=2) + "\n").encode()
        if got != expected:
            raise RuntimeError("predecessor witness did not reproduce")
        print("Historical witness reproduced byte-for-byte:", hashlib.sha256(got).hexdigest())


def after():
    w = load("frozen_scope_witness", FROZEN / "report.py")
    with TemporaryDirectory() as d, patch.dict(os.environ, {"OG_REVIEW_MODEL": "paper-c16-display-config-not-a-model"}):
        report = Path(d) / "scope.json"
        holdout_free = evaluate.evaluate_scope(decisions=w.LocalAvailabilityDouble())
        report.write_text(json.dumps(holdout_free))
        print("Scripted availability on the public development set; not model performance.")
        return cli.main(["scope-report", str(report)])


if __name__ == "__main__":
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("version", choices=("before", "after"))
    raise SystemExit(before() if ap.parse_args().version == "before" else after())
