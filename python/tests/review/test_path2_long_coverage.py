"""Real CLI checks for the pinned public-fiction multi-file coverage closure."""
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
DIR = ROOT / "research/system_one/path2_slice/long_coverage"
SCRIPT = DIR / "compile_review.py"
OLD_CASES = DIR.parent / "long_dev_cases.json"
SPEC = importlib.util.spec_from_file_location("long_coverage_compile_review", SCRIPT)
C = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(C)
EARLY, LATE, SIBLING = ("case-014", "case-027", "case-051")


def _run(case, directory=DIR, *extra):
    return subprocess.run([sys.executable, str(directory / SCRIPT.name), "--case", case, *extra],
                          cwd=ROOT, capture_output=True, check=False)


def _sha(data):
    return hashlib.sha256(data).hexdigest()


def _read(process):
    assert process.returncode == 0 and not process.stderr
    result = json.loads(process.stdout)
    assert result["grants_authority"] is False and result["new_effect"] is False
    if "packet" in result:
        encoded = json.dumps(result["packet"], ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
        assert _sha(encoded) == result["packet_sha256"]
    return result


def _stage(tmp_path):
    shutil.copyfile(SCRIPT, tmp_path / SCRIPT.name)
    shutil.copytree(DIR / "fixture", tmp_path / "fixture")
    return tmp_path


@pytest.mark.parametrize(("case", "span_days", "files"), [
    (EARLY, 142, {"chapter-a.txt", "chapter-b.txt"}),
    (LATE, 145, {"chapter-a.txt", "chapter-b.txt", "chapter-c.txt"}),
    (SIBLING, 143, {"chapter-d.txt"}),
])
def test_actual_cli_exact_declared_closure_and_all_source_spans(case, span_days, files):
    result = _read(_run(case))
    assert result["status"] == "complete_for_declared_sources"
    packet = result["packet"]
    old = {row["id"]: row for row in json.loads(OLD_CASES.read_bytes())["cases"]}[case]
    assert packet["case_id"] == case and packet["as_of"] == old["as_of"]
    assert packet["as_of_clock"] == "knowledge_only"
    assert packet["question"] == old["question"]
    assert [{key: row[key] for key in ("id", "text", "known_at")} for row in packet["evidence"]] == old["evidence"]
    time = datetime.fromisoformat
    assert (time(packet["as_of"]) - min(time(row["known_at"]) for row in packet["evidence"])).days == span_days
    locators = {row["source"]["path"] for row in packet["evidence"]}
    assert locators == files
    for row in packet["evidence"]:
        pointer = row["source"]
        source_bytes = (DIR / "fixture" / pointer["path"]).read_bytes()
        span = pointer["span"]
        literal = source_bytes[span["start"]:span["end"]]
        assert _sha(source_bytes) == pointer["sha256"]
        assert _sha(literal) == span["sha256"] and literal == row["text"].encode("utf-8")
    if case == LATE:
        assert packet["evidence"][-1]["requires"] == ["P05"]


@pytest.mark.parametrize("case,expected", [
    (EARLY, [EARLY + ".json", "chapter-a.txt", "chapter-b.txt"]),
    (SIBLING, [SIBLING + ".json", "chapter-d.txt"]),
])
def test_earlier_and_sibling_open_only_their_own_manifest_and_source_files(monkeypatch, case, expected):
    opened = []
    real = Path.open

    def watched(path, *args, **kwargs):
        opened.append(path.name)
        return real(path, *args, **kwargs)

    monkeypatch.setattr(Path, "open", watched)
    result = C.compile_review(case)
    assert result["status"] == "complete_for_declared_sources"
    assert opened == expected


@pytest.mark.parametrize("damage", ["missing", "changed_bytes", "symlink"])
def test_late_file_unavailable_only_for_later_cut_no_partial_or_path(tmp_path, damage):
    directory = _stage(tmp_path)
    before_early = _run(EARLY, directory).stdout
    before_sibling = _run(SIBLING, directory).stdout
    assert b'"P07"' not in before_early and b"chapter-c.txt" not in before_early
    assert b"2026-11-23T09:15:00Z" not in before_early
    chapter = directory / "fixture/chapter-c.txt"
    frozen_bytes = chapter.read_bytes()
    if damage == "changed_bytes":
        chapter.write_bytes(frozen_bytes + b"\n")
    else:
        chapter.unlink()
        if damage == "symlink":
            external = directory / "nonfixture-same-bytes.txt"
            external.write_bytes(frozen_bytes)
            chapter.symlink_to(external)
    late = _run(LATE, directory)
    assert _read(late) == {
        "mode": "public_development_long_coverage", "grants_authority": False, "new_effect": False,
        "status": "unavailable", "reason": "declared_evidence_coverage_unverified",
        "locator": {"case_id": LATE, "scope": "mina-incident-review", "as_of": "2026-11-23T12:00:00Z"},
        "required_source_ids": ["P07"],
    }
    assert b"chapter-c" not in late.stdout and b"2026-11-23T09:15:00Z" not in late.stdout
    assert b'"packet"' not in late.stdout and b'"packet_sha256"' not in late.stdout
    assert _run(EARLY, directory).stdout == before_early
    assert _run(SIBLING, directory).stdout == before_sibling


@pytest.mark.parametrize("damage", ["foreign_scope", "after_cut", "hidden_late_span", "missing_link", "future_link",
                                    "missing_required_id", "bad_path"])
def test_preflight_errors_expose_only_locator_and_open_no_source(tmp_path, monkeypatch, damage):
    directory = _stage(tmp_path) / "fixture"
    path = directory / f"{LATE}.json"
    doc = json.loads(path.read_bytes())
    last = doc["sources"][-1]
    if damage == "foreign_scope":
        last["scope"] = "leena-handoff-review"
    elif damage == "after_cut":
        last["known_at"] = last["spans"][0]["known_at"] = "2026-11-23T20:00:00.000001+08:00"
    elif damage == "hidden_late_span":
        last["spans"][0]["known_at"] = "2026-11-23T20:00:00.000001+08:00"
    elif damage == "missing_link":
        last["spans"][0]["requires"] = ["C05"]
    elif damage == "future_link":
        doc["sources"][0]["spans"][0]["requires"] = ["P07"]
    elif damage == "missing_required_id":
        doc["cut"]["required_ids"].remove("P05")
    else:
        last["path"] = "../external-file"
    path.write_text(json.dumps(doc))
    monkeypatch.setattr(C, "FIXTURE", directory)
    monkeypatch.setitem(C.PINS, LATE, _sha(path.read_bytes()))
    preflight = []
    real = C._read_pinned

    def watched(relative, expected):
        preflight.append(relative)
        return real(relative, expected)

    monkeypatch.setattr(C, "_read_pinned", watched)
    value = C.compile_review(LATE)
    assert preflight == [f"{LATE}.json"]
    assert value["status"] == "unavailable"
    assert set(value) == {"mode", "grants_authority", "new_effect", "status", "reason", "locator"}


def test_exact_file_hash_cannot_substitute_for_invalid_span_pin(tmp_path, monkeypatch):
    directory = _stage(tmp_path) / "fixture"
    path = directory / f"{LATE}.json"
    doc = json.loads(path.read_bytes())
    last = doc["sources"][-1]["spans"][0]
    last["sha256"] = "0" * 64
    path.write_text(json.dumps(doc))
    monkeypatch.setattr(C, "FIXTURE", directory)
    monkeypatch.setitem(C.PINS, LATE, _sha(path.read_bytes()))
    value = C.compile_review(LATE)
    assert value["status"] == "unavailable" and value["required_source_ids"] == ["P07"]
    assert "packet" not in value and "packet_sha256" not in value


def test_raw_manifest_pin_and_unbounded_cli_args_fail_without_output(tmp_path):
    directory = _stage(tmp_path)
    manifest = directory / f"fixture/{EARLY}.json"
    manifest.write_bytes(manifest.read_bytes() + b"\n")
    failed = _run(EARLY, directory)
    assert failed.returncode == 2 and not failed.stdout
    assert failed.stderr == b"long-coverage: pinned synthetic case manifest unavailable\n"
    options = _run(EARLY, DIR, "--fixture", "private-marker")
    assert options.returncode == 2 and not options.stdout and b"private-marker" not in options.stderr
