"""Pinned public fixture tests of exact provenance and retrospective recheck."""
from datetime import datetime
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / "research/system_one/path2_slice"
SCRIPT = DIR / "correction_review_delta.py"
FIXTURE = DIR / "correction_review_delta_fixture.json"
PIN = "c80ed8f32a6340e71e6b0dbe315e848a29611a6335bbaf8efa5d4745f338f5a2"
NEGATIVES = ["missing", "foreign", "post-cut", "unverifiable", "future-effective"]


def _run(view, *, review="target", candidate="correction", script=SCRIPT):
    return subprocess.run(
        [sys.executable, str(script), "--view", view, "--review", review, "--candidate", candidate],
        capture_output=True, check=False, cwd=ROOT,
    )


def _read(process):
    assert process.returncode == 0, process.stderr
    assert not process.stderr
    data = json.loads(process.stdout)
    assert data["grants_authority"] is False and data["new_effect"] is False
    if "packet" in data:
        canonical = json.dumps(data["packet"], ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")
        assert hashlib.sha256(canonical).hexdigest() == data["packet_sha256"]
    return data


def _fixture():
    return json.loads(FIXTURE.read_bytes())


def test_archive_and_current_share_effective_review_point_but_not_knowledge_or_version():
    fixture = _fixture()
    archive_output = _run("archived")
    observed_a = _read(archive_output)
    observed_b = _read(_run("current"))
    archive, current = (r["packet"] for r in (observed_a, observed_b))
    assert observed_a["status"] == observed_b["status"] == "observed"
    assert archive["recorded_effective_at"] == current["recorded_effective_at"]
    assert (archive["known_as_of"], current["known_as_of"]) == (
        fixture["reviews"]["target"]["recorded_known_cut"], fixture["current_known_cut"]
    )
    a, b = (row["source_excerpt"] for row in (archive, current))
    assert (a["version"], b["version"]) == ("v1", "v2")
    assert a["source_id"] == b["source_id"]
    assert a["effective_at"] == b["effective_at"] != b["known_at"]
    assert archive["scope"] == current["scope"] == fixture["reviews"]["target"]["scope"]
    delta = _read(_run("delta"))
    assert delta["status"] == "scoped_recheck_required"
    assert delta["dependency_delta"] == {"previous": a, "successor": b}
    assert delta["archived"]["available"] is True
    assert delta["archived"]["packet_sha256"] == observed_a["packet_sha256"]
    assert delta["current"]["packet_sha256"] == observed_b["packet_sha256"]
    assert delta["archived"]["packet_sha256"] != delta["current"]["packet_sha256"]
    assert _run("archived").stdout == archive_output.stdout


def test_literal_quotes_are_true_byte_spans_and_late_source_is_admitted_at_offset_boundary():
    fixture = _fixture()
    for evidence, source in [
        (_read(_run("archived"))["packet"], fixture["originals"]["target"]),
        (_read(_run("current"))["packet"], fixture["candidates"]["correction"]),
    ]:
        shown = evidence["source_excerpt"]
        encoded = source["text"].encode("utf-8")
        span = shown["literal_span"]
        assert span["start_byte"] != source["text"].find(span["quote"])  # multibyte prefix
        assert encoded[span["start_byte"]:span["end_byte"]] == span["quote"].encode("utf-8")
        assert shown["source_sha256"] == hashlib.sha256(encoded).hexdigest()
        assert shown["literal_span"] == source["literal_span"]
        assert source["text"] != span["quote"]
    row = fixture["candidates"]["correction"]
    assert datetime.fromisoformat(row["known_at"]) == datetime.fromisoformat(fixture["current_known_cut"])
    assert datetime.fromisoformat(row["known_at"]) > datetime.fromisoformat(fixture["reviews"]["target"]["recorded_known_cut"])


@pytest.mark.parametrize("candidate", NEGATIVES)
def test_unproved_successors_never_rewrite_archive_or_produce_no_change_assurance(candidate):
    archived = _run("archived")
    expected = _read(archived)
    assert _run("archived", candidate=candidate).stdout == archived.stdout
    for method in ("current", "delta"):
        result = _run(method, candidate=candidate)
        data = _read(result)
        assert data["status"] == "unavailable" and data["reason"] == "no_verified_applicable_successor"
        assert data["archived"] == {"known_as_of": expected["packet"]["known_as_of"],
                                    "packet_sha256": expected["packet_sha256"], "available": True}
        assert data["requested_known_cut"] != data["archived"]["known_as_of"]
        assert "dependency_delta" not in data and "current" not in data and "packet" not in data
        assert b'"quote"' not in result.stdout and b"unchanged" not in result.stdout


def test_negative_controls_change_only_scope_timing_or_proof():
    doc = _fixture()
    actual = doc["candidates"]["correction"]
    foreign, late, future, bad = (doc["candidates"][name] for name in
                                  ("foreign", "post-cut", "future-effective", "unverifiable"))
    assert foreign == {**actual, "scope": {**actual["scope"], "book": "other-book"}}
    assert late == {**actual, "known_at": late["known_at"]}
    assert future == {**actual, "effective_at": future["effective_at"]}
    assert bad == {**actual, "literal_span": {**actual["literal_span"],
                                               "start_byte": actual["literal_span"]["start_byte"] + 1}}
    assert datetime.fromisoformat(late["known_at"]) > datetime.fromisoformat(doc["current_known_cut"])
    point = doc["reviews"]["target"]["recorded_effective_at"]
    assert datetime.fromisoformat(future["effective_at"]) > datetime.fromisoformat(point)


def test_genuinely_disjoint_sibling_bytes_and_digest_do_not_change_after_target_recheck():
    original = _run("archived", review="sibling")
    archived = _read(original)
    delta = _read(_run("delta"))
    assert delta["status"] == "scoped_recheck_required"
    sibling_delta = _read(_run("delta", review="sibling"))
    assert sibling_delta["status"] == "outside_bound_dependency"
    assert sibling_delta["archived"]["packet_sha256"] == archived["packet_sha256"]
    assert "current" not in sibling_delta and "dependency_delta" not in sibling_delta
    assert delta["scope"] != archived["packet"]["scope"]
    assert delta["dependency_delta"]["previous"]["source_id"] != archived["packet"]["source_excerpt"]["source_id"]
    for candidate in ("correction", *NEGATIVES):
        current = _run("current", review="sibling", candidate=candidate)
        data = _read(current)
        assert current.stdout != original.stdout
        assert data == {
            **archived, "status": "archival_only", "view": "archival_only", "coverage": "later_cut_not_checked",
            "requested_known_cut": _fixture()["current_known_cut"],
            "verified_archival_known_cut": archived["packet"]["known_as_of"],
            "scope_note": (
                "Showing only the archived sibling review. It uses a different scope and source; "
                "no later check was made for this sibling."
            ),
        }
        assert datetime.fromisoformat(data["requested_known_cut"]) > datetime.fromisoformat(
            data["verified_archival_known_cut"])
        assert data["packet"] == archived["packet"]
        assert data["packet_sha256"] == archived["packet_sha256"]
        assert "unchanged" not in data["scope_note"] and "dependency_delta" not in data


def test_pinned_raw_bytes_fail_closed_on_disposable_tamper(tmp_path):
    path = tmp_path / FIXTURE.name
    script = tmp_path / SCRIPT.name
    shutil.copyfile(FIXTURE, path)
    shutil.copyfile(SCRIPT, script)
    before = path.read_bytes()
    assert hashlib.sha256(before).hexdigest() == PIN
    assert _read(_run("current", script=script))["status"] == "observed"
    path.write_bytes(before + b"\n")
    assert json.loads(path.read_bytes()) == json.loads(before)
    result = _run("current", script=script)
    assert result.returncode == 2 and not result.stdout
    assert result.stderr == b"correction-review-delta: pinned synthetic review unavailable\n"
    assert FIXTURE.read_bytes() == before


def test_cli_options_cannot_name_an_arbitrary_fixture():
    result = subprocess.run(
        [sys.executable, str(SCRIPT), "--view", "current", "--fixture", "private-sentinel-file"],
        capture_output=True, check=False, cwd=ROOT,
    )
    assert result.returncode == 2 and not result.stdout
    assert b"private-sentinel-file" not in result.stderr
