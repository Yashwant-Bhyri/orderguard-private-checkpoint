"""Public-development packet, single-choice seal, and scoped reveal regressions."""
import hashlib
import json
from pathlib import Path
import shutil
import subprocess
import sys

import pytest

ROOT = Path(__file__).resolve().parents[3]
DIR = ROOT / "research/system_one/path2_slice/retrieval_choice"
SCRIPT = DIR / "smoke.py"
PUBLIC = "fixture.json"
PRIVATE = "fixture_records.json"


def _hash(data):
    return hashlib.sha256(data).hexdigest()


def _pin(path):
    return _hash(path.read_bytes())


def _run(directory, mode, *, case="Q17", arm="evidence-only", public_pin=None, extra=()):
    args = [
        sys.executable, str(directory / SCRIPT.name), mode, "--case", case, "--arm", arm,
        "--public-sha256", public_pin or _pin(directory / PUBLIC), *extra,
    ]
    return subprocess.run(args, capture_output=True, check=False, cwd=ROOT)


def _read(process):
    assert process.returncode == 0, process.stderr
    assert not process.stderr
    return json.loads(process.stdout)


def _reject(process, phrase):
    assert process.returncode == 2 and not process.stdout
    assert phrase.encode() in process.stderr


def _canonical(packet):
    return json.dumps(packet, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()


def _stage(tmp_path, *, records=True):
    for name in (SCRIPT.name, PUBLIC, *((PRIVATE,) if records else ())):
        shutil.copyfile(DIR / name, tmp_path / name)
    return tmp_path


def _seal(directory, surface, choice):
    selected = directory / "selection.json"
    selected.write_text(json.dumps({"packet_sha256": surface["packet_sha256"], "choice": choice}), encoding="utf-8")
    return selected, _pin(selected)


def _reveal(directory, blob, *, case="Q17", arm="evidence-only", records_pin=None, public_pin=None):
    path, seal = blob
    return _run(directory, "reveal", case=case, arm=arm, public_pin=public_pin, extra=(
        "--selection", str(path), "--selection-sha256", seal,
        "--records-sha256", records_pin or _pin(directory / PRIVATE),
    ))


@pytest.mark.parametrize("case", ["Q17", "Q42"])
def test_render_isolated_cases_keep_byte_equal_evidence_and_catalog_without_records(tmp_path, case):
    directory = _stage(tmp_path, records=False)
    public = json.loads((directory / PUBLIC).read_text())
    hidden = json.loads((DIR / PRIVATE).read_text())["records"]
    raw_control = _run(directory, "render", case=case)
    raw_advice = _run(directory, "render", case=case, arm="advice")
    left, right = map(_read, (raw_control, raw_advice))
    assert not (directory / PRIVATE).exists()
    assert set(left) == set(right) == {"packet", "packet_sha256", "evidence_packet_sha256"}
    for view in (left, right):
        assert view["packet"]["case_id"] == case
        assert view["packet_sha256"] == _hash(_canonical(view["packet"]))
        assert all(set(item) == {"id", "label", "source"} for item in view["packet"]["catalog"])
    assert left["packet"]["advice"] is None
    assert right["packet"]["advice"] == public["cases"][case]["advice"]
    if case == "Q42":
        assert right["packet"]["advice"] == {"question": None, "citations": ["S47"]}
    assert left["packet_sha256"] != right["packet_sha256"]
    left["packet"].pop("advice")
    right["packet"].pop("advice")
    assert _canonical(left["packet"]) == _canonical(right["packet"])
    assert left["evidence_packet_sha256"] == right["evidence_packet_sha256"] == _hash(_canonical(left["packet"]))
    assert all(value["text"].encode() not in raw_control.stdout + raw_advice.stdout for value in hidden.values())
    assert all(token not in raw_control.stdout + raw_advice.stdout for token in (b"rubric", b"records", b"fixture_records.json"))


def test_staged_null_advice_has_no_treatment_bytes(tmp_path):
    directory = _stage(tmp_path, records=False)
    public = directory / PUBLIC
    data = json.loads(public.read_text())
    data["cases"]["Q17"]["advice"] = None
    public.write_text(json.dumps(data))
    left = _run(directory, "render")
    right = _run(directory, "render", arm="advice")
    assert _read(left)["packet"]["advice"] is None
    assert left.stdout == right.stdout


def test_reveal_only_the_selected_record_after_exact_arm_bound_seal(tmp_path):
    directory = _stage(tmp_path)
    surface = _read(_run(directory, "render", arm="advice"))
    original = (directory / PRIVATE).read_bytes()
    records = json.loads(original)["records"]
    for choice in ("R14", "R32", "R58"):
        sealed = _seal(directory, surface, choice)
        response = _reveal(directory, sealed, arm="advice")
        outcome = _read(response)
        assert outcome == {"status": "revealed", "packet_sha256": surface["packet_sha256"],
                           "choice": choice, "record": records[choice]}
        assert all(row["text"].encode() not in response.stdout for tok, row in records.items() if tok != choice)
    assert (directory / PRIVATE).read_bytes() == original


def test_no_lookup_returns_nothing_and_never_reads_steward_records(tmp_path):
    directory = _stage(tmp_path, records=False)
    surface = _read(_run(directory, "render", case="Q42", arm="advice"))
    outcome = _read(_reveal(directory, _seal(directory, surface, None), case="Q42", arm="advice",
                            records_pin=_pin(DIR / PRIVATE)))
    assert outcome == {"status": "no_lookup", "packet_sha256": surface["packet_sha256"], "choice": None}
    assert not (directory / PRIVATE).exists()


@pytest.mark.parametrize("choice", ["R99", ["R14", "R32"], "R14,R32", False])
def test_foreign_or_multiple_choice_fails_without_loading_steward_file(tmp_path, choice):
    directory = _stage(tmp_path, records=False)
    surface = _read(_run(directory, "render"))
    response = _reveal(directory, _seal(directory, surface, choice), records_pin=_pin(DIR / PRIVATE))
    _reject(response, "lookup choice is foreign to this catalog")


@pytest.mark.parametrize(("case", "arm"), [("Q17", "advice"), ("Q42", "evidence-only")])
def test_selection_cannot_cross_cases_or_card_exposure(tmp_path, case, arm):
    directory = _stage(tmp_path)
    surface = _read(_run(directory, "render"))
    _reject(_reveal(directory, _seal(directory, surface, "R14"), case=case, arm=arm), "exact packet")


@pytest.mark.parametrize(("document", "key"), [
    ("public", "foreign"), ("public", "future"), ("private", "foreign"), ("private", "future")
])
def test_matched_new_pin_does_not_accept_wrong_scope_or_time(tmp_path, document, key):
    directory = _stage(tmp_path)
    if document == "public":
        path = directory / PUBLIC
        data = json.loads(path.read_text())
        row = data["cases"]["Q17"]["packet"]["evidence"][0]
    else:
        path = directory / PRIVATE
        data = json.loads(path.read_text())
        row = data["records"]["R14"]
    if key == "foreign":
        row["scope"]["book"] = "foreign-book"
    else:
        row["known_at"] = "2026-06-10T07:59:59.000001+08:00"
    path.write_text(json.dumps(data))
    if document == "public":
        response = _run(directory, "render")
    else:
        surface = _read(_run(directory, "render"))
        response = _reveal(directory, _seal(directory, surface, "R14"))
    _reject(response, "foreign or post-cut")
    assert b"foreign-book" not in response.stderr


def test_exact_cut_offset_is_available_but_unavailable_record_stays_unresolved(tmp_path):
    directory = _stage(tmp_path)
    surface = _read(_run(directory, "render"))
    records_path = directory / PRIVATE
    records_doc = json.loads(records_path.read_text())
    records_doc["records"]["R14"]["known_at"] = "2026-06-10T07:59:59+08:00"
    records_doc["records"]["R32"] = None
    records_path.write_text(json.dumps(records_doc))
    observed = _read(_reveal(directory, _seal(directory, surface, "R14")))
    assert observed["record"]["known_at"] == "2026-06-10T07:59:59+08:00"
    unavailable = _read(_reveal(directory, _seal(directory, surface, "R32")))
    assert unavailable == {"status": "unavailable", "packet_sha256": surface["packet_sha256"], "choice": "R32"}


@pytest.mark.parametrize("artifact", ["public", "records", "selection"])
def test_all_required_raw_byte_pins_fail_closed_on_whitespace_tampering(tmp_path, artifact):
    directory = _stage(tmp_path)
    public_pin = _pin(directory / PUBLIC)
    records_pin = _pin(directory / PRIVATE)
    surface = _read(_run(directory, "render"))
    sealed = _seal(directory, surface, "R14")
    targets = {"public": directory / PUBLIC, "records": directory / PRIVATE, "selection": sealed[0]}
    path = targets[artifact]
    path.write_bytes(path.read_bytes() + b"\n")
    _reject(_reveal(directory, sealed, public_pin=public_pin, records_pin=records_pin), "frozen artifact digest mismatch")


def test_duplicate_selection_fields_fail_even_with_correct_raw_seal(tmp_path):
    directory = _stage(tmp_path)
    surface = _read(_run(directory, "render"))
    path, _ = _seal(directory, surface, "R14")
    doc = path.read_text()
    raw = doc[:-1] + ',"choice":"R32"}'
    path.write_text(raw)
    _reject(_reveal(directory, (path, _pin(path))), "duplicate JSON field")


def test_frozen_question_cannot_cite_hidden_lookup_id(tmp_path):
    directory = _stage(tmp_path, records=False)
    path = directory / PUBLIC
    data = json.loads(path.read_text())
    data["cases"]["Q17"]["advice"]["citations"] = ["R14"]
    path.write_text(json.dumps(data))
    _reject(_run(directory, "render", arm="advice"), "admitted evidence citations")
