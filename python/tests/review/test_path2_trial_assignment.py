"""Public-development mechanics only; no operator evidence or sealed cases."""
from collections import Counter, defaultdict
from copy import deepcopy
import importlib.util
import json
from pathlib import Path
import re
import stat
import subprocess
import sys

import pytest

SLICE = Path(__file__).resolve().parents[3] / "research/system_one/path2_slice"
SCRIPT = SLICE / "trial_assignment.py"
SPEC = importlib.util.spec_from_file_location("trial_assignment", SCRIPT)
A = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(A)
ARMS = ("evidence_only", "evidence_plus_card")


def _manifest(n=8, readers=4):
    def view(case, variant):
        return {
            "case_id": f"case-{2 * case + variant:024d}",
            "as_of": "2026-01-08T12:00:00Z",
            "question": "Which review criterion applies?",
            "evidence": [
                {"id": "evidence-01", "known_at": "2026-01-08T09:00:00Z",
                 "text": f"Fictional desk note {case}: compare the two summaries."},
            ],
            "review_card": None if variant == 0 else {
                "disposition": "interpret", "readings": ["Open both summaries."],
                "citations": [{"evidence_id": "evidence-01", "quote": "compare the two summaries."}],
                "uncertainty": "The comparison may not resolve the question.", "follow_up": None,
            },
        }

    return {
        "scope": "public-development",
        "readers": [f"reader-{i}" for i in range(readers)],
        "cases": [
            {
                "case_id": f"source-{i}", "root_id": f"root-{i}",
                **{arm: view(i, variant) for variant, arm in enumerate(ARMS)},
            }
            for i in range(n)
        ],
    }


def _rows(receipt):
    return receipt["assignments"]


def _schedule(receipt):
    return [{k: v for k, v in row.items() if k != "parcel_id"} for row in _rows(receipt)]


def _run(tmp_path, manifest, *, nested=False):
    manifest_file = tmp_path / "input.json"
    manifest_file.write_text(json.dumps(manifest), encoding="utf-8")
    parcels = tmp_path / "new-parcels"
    registry = (parcels if nested else tmp_path) / "private-assignment.json"
    process = subprocess.run(
        [sys.executable, str(SCRIPT), "--manifest", str(manifest_file), "--parcels-dir", str(parcels),
         "--private-map", str(registry), "--seed", "43"], capture_output=True, text=True, check=False,
    )
    return process, parcels, registry


@pytest.mark.parametrize("seed", [0, 43, 121])
def test_full_eight_root_design_balances_reader_and_each_position(seed):
    manifest = _manifest()
    receipt, _ = A.make_assignment(manifest, seed)
    by_reader, by_position, by_case = defaultdict(Counter), defaultdict(Counter), defaultdict(Counter)
    by_root = defaultdict(set)
    for row in _rows(receipt):
        assert row["reader_id"] not in by_root[row["root_id"]]
        by_root[row["root_id"]].add(row["reader_id"])
        by_reader[row["reader_id"]][row["surface"]] += 1
        by_position[row["position"]][row["surface"]] += 1
        by_case[row["case_id"]][row["surface"]] += 1
    assert set(by_reader) == set(manifest["readers"])
    assert set(by_position) == {1, 2, 3, 4}
    assert len(by_case) == 8
    expected = Counter(dict.fromkeys(ARMS, 2))
    assert all(counts == expected for counts in by_reader.values())
    assert all(counts == expected for counts in by_position.values())
    assert all(counts == Counter(dict.fromkeys(ARMS, 1)) for counts in by_case.values())


def test_sibling_and_prior_exposure_never_repeat_a_root():
    manifest = _manifest(5, 6)
    cases = manifest["cases"]
    cases[1].update(root_id=cases[0]["root_id"], kind="diagnostic")
    cases[0]["eligible_readers"] = ["reader-0", "reader-1", "reader-2"]
    manifest["prior_exposure"] = {"reader-2": [cases[0]["root_id"]]}
    receipt, _ = A.make_assignment(manifest, 43)
    shared = [r for r in _rows(receipt) if r["root_id"] == cases[0]["root_id"]]
    assert len(shared) == len({r["reader_id"] for r in shared}) == 4
    assert all(r["reader_id"] != "reader-2" for r in shared)
    assert {r["reader_id"] for r in shared if r["kind"] == "primary"} == {"reader-0", "reader-1"}


def test_seed_reproduces_only_schedule_and_null_advice_stays_assigned():
    manifest = _manifest(3, 5)
    manifest["cases"][1][ARMS[1]]["review_card"] = None
    first, a = A.make_assignment(manifest, 43)
    second, b = A.make_assignment(manifest, 43)
    assert _schedule(first) == _schedule(second)
    assert set(a).isdisjoint(b)
    row, = [r for r in _rows(first) if r["case_id"] == "source-1" and r["surface"] == ARMS[1]]
    assert not row["advice_available"]
    assert a[row["parcel_id"]]["review_card"] is None


def test_cli_separates_private_registry_and_opaque_presentation_files(tmp_path):
    manifest = _manifest()
    process, parcels, registry = _run(tmp_path, manifest)
    assert process.returncode == 0, process.stderr
    assert "16 anonymous public-development parcels" in process.stdout
    receipt = json.loads(registry.read_text())
    assert receipt["seed"] == 43
    assert stat.S_IMODE(registry.stat().st_mode) == 0o600
    assert stat.S_IMODE(parcels.stat().st_mode) == 0o700
    visible = list(parcels.iterdir())
    assert len(visible) == 16
    assert all(re.fullmatch(r"parcel-[A-Za-z0-9_-]{24}\.json", p.name) for p in visible)
    assert {p.stem for p in visible} == {row["parcel_id"] for row in _rows(receipt)}
    for path in visible:
        record = json.loads(path.read_text())
        assignment, = [r for r in _rows(receipt) if r["parcel_id"] == path.stem]
        case, = [c for c in manifest["cases"] if c["case_id"] == assignment["case_id"]]
        assert record == case[assignment["surface"]]
        assert set(record).isdisjoint({"seed", "root_id", "surface", "reader_id", "position", "kind", "parcel_id"})
        assert all(label not in path.read_text() + process.stdout for label in
                   (assignment["case_id"], assignment["root_id"], assignment["reader_id"], assignment["surface"]))


@pytest.mark.parametrize("problem", ["insufficient_capacity", "prior_exposure", "duplicate_primary", "evidence_mismatch",
                                    "review_label", "not_development", "over_limit", "nested_output"])
def test_cli_rejects_without_any_partial_outputs(tmp_path, problem):
    manifest = _manifest(4, 4)
    cases = manifest["cases"]
    if problem == "insufficient_capacity":
        for row in cases[:3]:
            row["eligible_readers"] = ["reader-0", "reader-1"]
        manifest["reader_capacity"] = {"reader-0": 2, "reader-1": 2}
    elif problem == "prior_exposure":
        manifest["prior_exposure"] = {r: ["root-0"] for r in manifest["readers"][:3]}
    elif problem == "duplicate_primary":
        cases[1]["root_id"] = cases[0]["root_id"]
    elif problem == "evidence_mismatch":
        cases[0][ARMS[1]]["evidence"][0]["known_at"] = "2026-01-07T09:00:00Z"
    elif problem == "review_label":
        cases[0][ARMS[1]]["review_card"]["request_variant"] = "direct"
    elif problem == "not_development":
        manifest["scope"] = "confirmed-holdout"
    elif problem == "over_limit":
        manifest = _manifest(17)
    before = deepcopy(manifest)
    process, parcels, registry = _run(tmp_path, manifest, nested=problem == "nested_output")
    assert process.returncode == 2 and "trial-assignment:" in process.stderr
    assert not process.stdout
    assert not parcels.exists() and not registry.exists()
    assert manifest == before


def test_search_budget_has_own_failure_reason(monkeypatch):
    monkeypatch.setattr(A, "MAX_SEARCH_NODES", 1)
    with pytest.raises(A.AssignmentError, match="bounded search exhausted"):
        A.make_assignment(_manifest(), 43)


@pytest.mark.parametrize(("cut", "known", "error"), [
    ("2026-01-08T12:00:00Z", "2099-01-08T12:00:00Z", "evidence is later than the review cut"),
    ("2026-01-08T12:00:00Z", "2026-01-08T20:00:00.000001+08:00", "evidence is later than the review cut"),
    ("2026-01-08T12:00:00", "2026-01-08T20:00:00+08:00", "timezone-aware ISO timestamps"),
    ("2026-01-08T12:00:00Z", "2026-01-08", "timezone-aware ISO timestamps"),
    ("2026-02-30T12:00:00Z", "2026-01-08T20:00:00+08:00", "timezone-aware ISO timestamps"),
])
def test_matching_bad_timestamps_are_rejected_before_any_output(tmp_path, cut, known, error):
    manifest = _manifest(1, 2)
    for arm in ARMS:
        view = manifest["cases"][0][arm]
        view["as_of"] = cut
        view["evidence"][0]["known_at"] = known
    process, parcels, registry = _run(tmp_path, manifest)
    assert process.returncode == 2 and error in process.stderr
    assert not process.stdout
    assert not parcels.exists() and not registry.exists()


def test_nonzero_offset_at_cut_is_admitted_without_rewriting_timestamp(tmp_path):
    manifest = _manifest(1, 2)
    for arm in ARMS:
        manifest["cases"][0][arm]["evidence"][0]["known_at"] = "2026-01-08T20:00:00+08:00"
    process, parcels, _ = _run(tmp_path, manifest)
    assert process.returncode == 0, process.stderr
    timestamps = {json.loads(path.read_text())["evidence"][0]["known_at"] for path in parcels.iterdir()}
    assert timestamps == {"2026-01-08T20:00:00+08:00"}
