"""Offline scope/known-time controls; no model judgment or native observation."""
from copy import deepcopy
from datetime import datetime
import hashlib
import importlib.util
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
SCRIPT = ROOT / "research/system_one/path2_slice/owner_source_sandbox.py"
SPEC = importlib.util.spec_from_file_location("owner_source_sandbox", SCRIPT)
S = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(S)


def _run(*args, script=SCRIPT):
    return subprocess.run(
        [sys.executable, str(script), *args], capture_output=True, check=False, cwd=ROOT,
    )


def _read(process):
    assert process.returncode == 0, process.stderr
    assert not process.stderr
    result = json.loads(process.stdout)
    packet = result["packet"]
    independent_bytes = json.dumps(packet, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
    assert hashlib.sha256(independent_bytes).hexdigest() == result["packet_sha256"]
    assert result["grants_authority"] is False and result["new_effect"] is False
    return result


def _fixture():
    return json.loads(S.FIXTURE.read_bytes())


def test_positive_admits_exact_applicable_scope_and_offset_boundary():
    fixture = _fixture()
    data = _read(_run())
    packet, owner = data["packet"], fixture["owner_sources"]["A"]
    assert data["owner_evidence_status"] == "admitted"
    assert datetime.fromisoformat(owner["known_at"]) == datetime.fromisoformat(packet["as_of"])
    paper, admitted = packet["evidence"]
    assert paper["kind"] == "fictional_paper_observation"
    assert paper["observed_at"] == fixture["paper"]["observed_at"] and "known_at" not in paper
    assert packet["scope"] == admitted["scope"] == owner["scope"] == paper["scope"]
    assert packet["id"] == admitted["applicable_review_id"] == owner["applicable_review_id"]
    assert admitted["kind"] == "fictional_owner_source"
    assert admitted["text"].encode() == owner["quote"].encode()
    assert all(admitted[key] == owner[key] for key in ("source_id", "known_at", "version"))
    assert set(data) == {"mode", "owner_evidence_status", "reason", "packet", "packet_sha256",
                         "grants_authority", "new_effect"}


def test_wrong_book_and_future_note_withhold_identical_wrapper_and_no_owner_material():
    alternatives = _fixture()["owner_sources"]
    a, b, c = (alternatives[label] for label in "ABC")
    assert a == {**b, "scope": a["scope"]} and a["scope"]["book"] != b["scope"]["book"]
    assert a == {**c, "known_at": a["known_at"]}
    wrong = _run("--source", "B")
    future = _run("--source", "C")
    left, right = map(_read, (wrong, future))
    assert wrong.stdout == future.stdout
    assert left == right and left["owner_evidence_status"] == "withheld"
    assert left["reason"] == "no_admissible_owner_evidence"
    assert len(left["packet"]["evidence"]) == 1
    for invisible in (a["quote"], a["version"], a["source_id"], a["known_at"], c["known_at"], b["scope"]["book"]):
        assert invisible.encode("utf-8") not in wrong.stdout + future.stdout
    assert _read(_run("--source", "B", "--owner-cut", "late"))["owner_evidence_status"] == "withheld"


def test_later_owner_cut_admits_same_row_without_rewriting_earlier_output_or_paper():
    original = S.FIXTURE.read_bytes()
    before = _run("--source", "C")
    after = _run("--source", "C", "--owner-cut", "late")
    before_again = _run("--source", "C", "--owner-cut", "early")
    a = _read(_run())["packet"]
    b, c = _read(before)["packet"], _read(after)["packet"]
    assert before.stdout == before_again.stdout and S.FIXTURE.read_bytes() == original
    assert hashlib.sha256(original).hexdigest() == S.FIXTURE_PIN
    assert b["evidence"] == c["evidence"][:-1] == a["evidence"][:-1]
    assert b["as_of"] != c["as_of"] and b["as_of_clock"] == c["as_of_clock"] == "owner_knowledge_cut_only"
    assert {**c, "as_of": b["as_of"], "evidence": c["evidence"][:-1]} == b
    note = _fixture()["owner_sources"]["C"]
    row = c["evidence"][-1]
    assert c["evidence"][-1] == {**a["evidence"][-1], "known_at": note["known_at"]}
    assert datetime.fromisoformat(row["known_at"]) == datetime.fromisoformat(c["as_of"])
    assert datetime.fromisoformat(row["known_at"]) > datetime.fromisoformat(b["as_of"])
    assert row["text"] == note["quote"] and row["version"] == note["version"]


@pytest.mark.parametrize("boundary", ["tenant", "book", "mandate_id", "applicable_review_id"])
def test_exact_applicability_includes_every_scope_component(boundary):
    data = _fixture()
    paper, source = data["paper"], deepcopy(data["owner_sources"]["A"])
    if boundary in source["scope"]:
        source["scope"][boundary] = "different-fictional-scope"
    else:
        source[boundary] = "different-fictional-review"
    cut = datetime.fromisoformat(data["owner_cuts"]["late"])
    assert S._admit_owner(source, paper, cut) is None


def test_raw_fixture_pin_rejects_tamper_in_disposable_cli_copy(tmp_path):
    script = tmp_path / SCRIPT.name
    fixture = tmp_path / S.FIXTURE.name
    shutil.copyfile(SCRIPT, script)
    shutil.copyfile(S.FIXTURE, fixture)
    pinned_bytes = fixture.read_bytes()
    assert _read(_run(script=script))["owner_evidence_status"] == "admitted"
    # Exact public JSON bytes, not only the apparent scope/semantic content, are pinned.
    fixture.write_bytes(pinned_bytes + b"\n")
    assert json.loads(fixture.read_bytes()) == json.loads(pinned_bytes)
    failed = _run(script=script)
    assert failed.returncode == 2 and not failed.stdout
    assert failed.stderr == b"owner-source-sandbox: pinned synthetic review unavailable\n"
    assert S.FIXTURE.read_bytes() == pinned_bytes


@pytest.mark.parametrize("args", [
    ("--fixture", "/private-marker.json"), ("--source", "private-marker"),
    ("--owner-cut", "2026-04-18T13:00:00Z"),
])
def test_cli_has_no_caller_fixture_or_generic_query_input(args):
    failed = _run(*args)
    assert failed.returncode == 2 and not failed.stdout
    assert b"private-marker" not in failed.stderr
