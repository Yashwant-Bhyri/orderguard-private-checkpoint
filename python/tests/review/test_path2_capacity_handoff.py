"""Actual public-fiction CLI boundary checks; neither route authorizes anything."""
import hashlib
import importlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / "research/system_one/path2_slice/long_coverage"
SCRIPT = "review_handoff.py"
NARROW = "reported-scorecard-scope"
NARROW_MANIFEST = "case-reported-scorecard-scope.json"
SHARED_BUDGET = 2000


def _run(route, budget, directory=DIR):
    return subprocess.run([sys.executable, str(directory / SCRIPT), "--route", route, "--budget-bytes", str(budget)],
                          cwd=ROOT, capture_output=True, check=False)


def _result(process):
    assert process.returncode == 0, process.stderr
    assert not process.stderr
    output = json.loads(process.stdout)
    assert output["grants_authority"] is False and output["new_effect"] is False
    if "packet" in output:
        canonical = json.dumps(output["packet"], ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        assert hashlib.sha256(canonical).hexdigest() == output["packet_sha256"]
        assert len(canonical) == output["capacity"]["published_packet_bytes"]
    else:
        assert "packet_sha256" not in output
    return output


def _stage(tmp_path):
    for file in (SCRIPT, "compile_review.py"):
        shutil.copyfile(DIR / file, tmp_path / file)
    shutil.copytree(DIR / "fixture", tmp_path / "fixture")
    return tmp_path


def test_same_budget_broad_blocks_and_explicit_narrow_has_different_question_and_exact_rows():
    broad = _result(_run("broad", SHARED_BUDGET))
    assert broad["route"] == "broad" and broad["status"] == "blocked_required_context_budget"
    assert broad["capacity"]["required_packet_bytes"] == 4127
    assert set(broad) == {
        "mode", "route", "grants_authority", "new_effect", "status", "reason", "locator", "capacity", "selection_suggestion",
    }
    suggestion = broad["selection_suggestion"]
    assert suggestion["route"] == NARROW and suggestion["requires_explicit_selection"] is True
    assert "not evaluated" in suggestion["scope_note"]

    broad_complete = _result(_run("broad", 4127))
    prior = subprocess.check_output([
        sys.executable, str(DIR / "compile_review.py"), "--case", "case-027", "--budget-bytes", "4127",
    ])
    assert {name: value for name, value in broad_complete.items() if name != "route"} == json.loads(prior)
    narrow_process = _run(NARROW, SHARED_BUDGET)
    narrow = _result(narrow_process)
    assert narrow["route"] == NARROW and narrow["status"] == "complete_for_declared_sources"
    assert narrow["broad_question_status"] == "not_evaluated_by_this_route"
    assert narrow["capacity"]["published_packet_bytes"] == 1361
    assert narrow["packet_sha256"] != broad_complete["packet_sha256"]
    packet, broad_packet = narrow["packet"], broad_complete["packet"]
    assert packet["question"] != broad_packet["question"]
    assert packet["scope"] == broad_packet["scope"] and packet["as_of"] == broad_packet["as_of"]
    assert packet["case_id"] != broad_packet["case_id"]
    assert [row["id"] for row in packet["evidence"]] == ["P04", "P06"]
    assert packet["evidence"][-1]["requires"] == ["P04"]
    assert {row["source"]["path"] for row in packet["evidence"]} == {"chapter-b.txt"}
    assert packet["evidence"] == [row for row in broad_packet["evidence"] if row["id"] in {"P04", "P06"}]
    p05 = next(row for row in broad_packet["evidence"] if row["id"] == "P05")
    assert b'"P05"' not in narrow_process.stdout and p05["text"].encode() not in narrow_process.stdout
    assert "coordinator reports" in narrow["scope_note"] and "reported application" in narrow["scope_note"]
    assert "not independent corroboration" in narrow["scope_note"]
    assert "owner's purpose, an actual result, or permission" in narrow["scope_note"]


def test_broad_does_not_read_narrow_manifest_or_fall_back_even_below_narrow_capacity(tmp_path):
    directory = _stage(tmp_path)
    (directory / "fixture" / NARROW_MANIFEST).unlink()
    for cap in (0, SHARED_BUDGET, 4127):
        result = _run("broad", cap, directory)
        assert result.stdout == _run("broad", cap).stdout
        assert result.returncode == 0 and not result.stderr
    assert "packet" not in _result(_run("broad", 0, directory))


def test_narrow_does_not_consult_broad_manifests_or_chapters(tmp_path, monkeypatch):
    directory = _stage(tmp_path)
    fixture = directory / "fixture"
    for file in fixture.iterdir():
        if file.name not in (NARROW_MANIFEST, "chapter-b.txt"):
            file.unlink()
    assert _run(NARROW, SHARED_BUDGET, directory).stdout == _run(NARROW, SHARED_BUDGET).stdout

    monkeypatch.syspath_prepend(str(DIR))
    handoff = importlib.import_module("review_handoff")
    visited = []
    read = handoff.coverage._read_pinned

    def watched(relative, expected):
        visited.append(relative)
        return read(relative, expected)

    monkeypatch.setattr(handoff.coverage, "_read_pinned", watched)
    assert handoff.review(NARROW, SHARED_BUDGET)["status"] == "complete_for_declared_sources"
    assert visited == [NARROW_MANIFEST, "chapter-b.txt"]
    visited.clear()
    assert handoff.review("broad", SHARED_BUDGET)["status"] == "blocked_required_context_budget"
    assert visited == ["case-027.json", "chapter-a.txt", "chapter-b.txt", "chapter-c.txt"]


def test_narrow_one_byte_below_own_boundary_cannot_emit_partial_or_suggest_success():
    healthy = _result(_run(NARROW, SHARED_BUDGET))
    limit = healthy["capacity"]["required_packet_bytes"]
    exact = _result(_run(NARROW, limit))
    assert exact["packet"] == healthy["packet"] and exact["packet_sha256"] == healthy["packet_sha256"]
    short = _run(NARROW, limit - 1)
    data = _result(short)
    assert data["status"] == "blocked_required_context_budget"
    assert data["capacity"]["required_packet_bytes"] == limit
    assert data["broad_question_status"] == "not_evaluated_by_this_route"
    assert set(data) == {"mode", "route", "broad_question_status", "grants_authority",
                         "new_effect", "status", "reason", "locator", "capacity"}
    assert b"P04" not in short.stdout and b"P06" not in short.stdout


@pytest.mark.parametrize("damage", ["missing", "bad_pin"])
def test_required_narrow_source_damage_never_yields_a_packet_or_capacity_estimate(tmp_path, damage):
    directory = _stage(tmp_path)
    chapter = directory / "fixture/chapter-b.txt"
    if damage == "missing":
        chapter.unlink()
    else:
        chapter.write_bytes(chapter.read_bytes() + b"\n")
    process = _run(NARROW, 0, directory)
    outcome = _result(process)
    assert outcome["status"] == "unavailable"
    assert outcome["broad_question_status"] == "not_evaluated_by_this_route"
    assert outcome["required_source_ids"] == ["P04", "P06"]
    assert "packet" not in outcome and "capacity" not in outcome
    assert b"chapter-b.txt" not in process.stdout and b"selection_suggestion" not in process.stdout


def test_narrow_manifest_raw_pin_is_independent_and_fails_closed(tmp_path):
    directory = _stage(tmp_path)
    path = directory / "fixture" / NARROW_MANIFEST
    frozen = path.read_bytes()
    assert hashlib.sha256(frozen).hexdigest() == "43754788e6afb06424db3a4877716e06e45608207cdce5aae4230236fe11b905"
    path.write_bytes(frozen + b"\n")
    bad = _run(NARROW, SHARED_BUDGET, directory)
    assert bad.returncode == 2 and not bad.stdout
    assert bad.stderr == b"review-handoff: pinned synthetic route unavailable\n"
    assert _run("broad", SHARED_BUDGET, directory).stdout == _run("broad", SHARED_BUDGET).stdout


@pytest.mark.parametrize("args", [
    ["--budget-bytes", "2000"], ["--route", NARROW], ["--route", NARROW, "--budget-bytes", "-1"],
    ["--route", "unknown-private-marker", "--budget-bytes", "2000"],
])
def test_route_and_valid_bounded_budget_are_both_required(args):
    result = subprocess.run([sys.executable, str(DIR / SCRIPT), *args], capture_output=True, check=False, cwd=ROOT)
    assert result.returncode == 2 and not result.stdout and b"unknown-private-marker" not in result.stderr
