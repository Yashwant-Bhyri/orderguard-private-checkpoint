"""Exercise the genuine native reader against the packaged synthetic snapshot."""
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "research/system_one/path2_slice/native_paper_review.py"
SPEC = importlib.util.spec_from_file_location("native_paper_review", SCRIPT)
R = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(R)

NEEDS_NODE = pytest.mark.skipif(not shutil.which("node"), reason="the native bridge requires Node")


def _run(*args, env=None, cwd=ROOT):
    return subprocess.run(
        [sys.executable, str(SCRIPT), *args], capture_output=True, text=True,
        check=False, cwd=cwd, env=env,
    )


def _sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def _assert_unchanged():
    assert _sha(R.SNAPSHOT) == R.SNAPSHOT_PIN
    assert _sha(R.READ_SCOPE) == R.SCOPE_PIN
    for suffix in R.SIDE_CARS:
        side = R.SNAPSHOT.with_name(R.SNAPSHOT.name + suffix)
        assert not side.exists() and not side.is_symlink()


@NEEDS_NODE
def test_actual_bridge_preserves_archived_hold_current_local_zero_and_unknowns(tmp_path):
    _assert_unchanged()
    # The bounded native read shouldn't use caller CWD or inherit NODE_OPTIONS.
    env = {**os.environ, "NODE_OPTIONS": "--require=/must-not-be-inherited.js"}
    result = _run(env=env, cwd=tmp_path)
    assert result.returncode == 0, result.stderr
    assert not result.stderr
    out = json.loads(result.stdout)
    assert out["status"] == "observed" and out["reason"] == "local_paper_evidence_only"
    assert out["query"] == {"tenant": "T", "book": "A", "request_id": "O1"}
    assert out["archived_native_event"]["status"] == "held"
    assert out["archived_native_event"]["reserved_cents"] == 60_000
    assert out["archived_native_event"]["sequence"] == 1
    assert out["current_local_state"]["status"] == "cancelled"
    assert out["current_local_state"]["reserved_cents"] == 0
    assert out["current_local_state"]["head"]["seq"] == 2
    assert out["current_local_state"]["order_id"] == out["archived_native_event"]["order_id"]
    assert out["original_response"] == out["original_delivery"] == "unknown"
    assert out["purpose"] == {"status": "unavailable", "reason": "no_same_scope_owner_instruction"}
    assert out["next_review_step"]["needed_record"] == "applicable owner instruction"
    assert out["next_review_step"]["scope"] == "observed_scope"
    assert out["observed_scope"] == {"tenant": "T", "book": "A", "mandate_id": "g1a-synthetic-A"}
    assert out["fixture_sha256"] == R.SNAPSHOT_PIN and out["pinned_sources_unchanged"] is True
    assert out["grants_authority"] is False and out["new_effect"] is False
    assert "purpose_packet" not in out and "memory" not in out
    _assert_unchanged()


@NEEDS_NODE
@pytest.mark.parametrize(("args", "status", "reason"), [
    (("--book", "B"), "withheld", "fixture_read_scope_unproved"),
    (("--request-id", "missing"), "unavailable", "no_attributable_order_evidence"),
    (("--book", "B", "--request-id", "missing"), "withheld", "fixture_read_scope_unproved"),
])
def test_actual_bridge_negatives_expose_neither_economics_nor_owner_purpose(args, status, reason):
    out = _run(*args)
    assert out.returncode == 0 and not out.stderr
    data = json.loads(out.stdout)
    assert (data["status"], data["reason"]) == (status, reason)
    assert set(data) == {"mode", "status", "reason", "query", "grants_authority",
                         "new_effect", "pinned_sources_unchanged"}
    assert data["grants_authority"] is False and data["new_effect"] is False
    assert "og_30daf82873a0a64d" not in out.stdout and R.SNAPSHOT_PIN not in out.stdout
    _assert_unchanged()


@pytest.mark.parametrize("args", [
    ("--snapshot", "/path-to-private-sentinel"), ("--request-id", "private-sentinel"),
    ("--book", "private-sentinel"), ("--tenant", "private-sentinel"),
])
def test_cli_rejects_arbitrary_sources_or_query_terms_without_echo(args):
    result = _run(*args)
    assert result.returncode == 2
    assert not result.stdout
    assert "private-sentinel" not in result.stderr
    assert "native-paper-review:" in result.stderr


def test_missing_native_runtime_fails_without_exposing_path_or_facts(tmp_path):
    result = _run(env={**os.environ, "PATH": str(tmp_path)})
    assert result.returncode == 2
    assert not result.stdout
    assert result.stderr == "native-paper-review: pinned synthetic review unavailable\n"


def test_modified_scope_is_rejected_before_subprocess(tmp_path, monkeypatch):
    scope = tmp_path / "modified-scope.json"
    data = json.loads(R.READ_SCOPE.read_text())
    scope.write_text(json.dumps({**data, "book": "B"}))
    monkeypatch.setattr(R, "READ_SCOPE", scope)

    def must_not_run(*args, **kwargs):
        pytest.fail("scope is checked before starting the native reader")

    monkeypatch.setattr(R.subprocess, "run", must_not_run)
    with pytest.raises(R.ReviewUnavailable):
        R.review("B", "O1")


@pytest.mark.parametrize("mutation", ["changed_bytes", "journal", "dangling_sidecar"])
def test_postread_pins_and_sidecars_are_checked_on_disposable_copy(tmp_path, monkeypatch, mutation):
    copied = tmp_path / "copied.sqlite"
    shutil.copyfile(R.SNAPSHOT, copied)
    monkeypatch.setattr(R, "SNAPSHOT", copied)

    def alter(*args, **kwargs):
        if mutation == "changed_bytes":
            with copied.open("ab") as f:
                f.write(b"fabricated change")
        elif mutation == "journal":
            copied.with_name(copied.name + "-journal").touch()
        else:
            copied.with_name(copied.name + "-wal").symlink_to(tmp_path / "not-there")
        return subprocess.CompletedProcess(args, 0, stdout=b"{}", stderr=b"do not echo this")

    monkeypatch.setattr(R.subprocess, "run", alter)
    with pytest.raises(R.ReviewUnavailable):
        R.review("A", "O1")
    assert _sha(ROOT / "research/memory_architecture/w1_native_s0_evidence_reader/frozen/scope-a.closed.sqlite") == R.SNAPSHOT_PIN
