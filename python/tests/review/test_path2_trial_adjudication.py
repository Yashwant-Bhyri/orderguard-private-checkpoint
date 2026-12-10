"""Offline accounting of deliberately fabricated votes, not a trial result."""
from collections import defaultdict
import hashlib
import importlib.util
import json
from pathlib import Path
import subprocess
import sys

import pytest

SLICE = Path(__file__).resolve().parents[3] / "research/system_one/path2_slice"
SCRIPT = SLICE / "trial_adjudication.py"
SPEC = importlib.util.spec_from_file_location("trial_adjudication", SCRIPT)
A = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(A)
ARMS = ("evidence_only", "evidence_plus_card")


def _digest(text):
    return hashlib.sha256(text.encode()).hexdigest()


def _grade(ident, acceptable, miss=False, needless=0):
    return {"grader_id": ident, "acceptable": acceptable, "consequential_miss": miss,
            "needless_contacts": needless}


def _fixtures(n=8, diagnostic=True):
    routes = dict(zip(ARMS, map(_digest, ("fabricated neutral route", "fabricated advice route"))))
    design = {"scope": A.SCOPE, "grader_ids": ["first-example", "second-example"],
              "resolver_id": "third-example", "routes": routes, "cases": []}
    assignment = {"scope": A.SCOPE, "algorithm_version": 1, "seed": 43, "reader_count": 6, "assignments": []}
    observations = {"scope": A.SCOPE, "records": []}
    fake_outcomes = [(False, True), (True, False), (True, True), (False, False),
                     (False, True), (False, True), (True, True), (True, True)]
    positions = defaultdict(int)
    for i in range(n + diagnostic):
        diag = i >= n
        case = {
            "case_id": f"private-case-{i}", "root_id": f"private-root-{0 if diag else i}",
            "kind": "diagnostic" if diag else "primary", "clear": i in {2, 3, 6} or diag,
            "packet_sha256": _digest(f"fabricated common evidence {i}"),
        }
        design["cases"].append(case)
        for j, arm in enumerate(ARMS):
            parcel = f"parcel-{i * 2 + j:024d}"
            reader = f"private-reader-{(i * 2 + j) % 6}"
            positions[reader] += 1
            available = j == 1 and not diag
            assignment["assignments"].append({
                **{key: case[key] for key in ("case_id", "root_id", "kind")},
                "surface": arm, "position": positions[reader], "reader_id": reader,
                "parcel_id": parcel, "advice_available": available,
            })
            timeout = j == 1 and (i == 3 or diag)
            contacts = int(timeout or (i == 2 and j == 0))
            accepted = False if timeout else fake_outcomes[i % 8][j]
            observations["records"].append({
                "parcel_id": parcel, "reader_id": reader, "advice_available": available,
                "packet_sha256": case["packet_sha256"], "route_sha256": routes[arm],
                "status": "timeout" if timeout else "submitted", "owner_contacts": contacts,
                "quarantined": False, "grades": [
                    _grade("first-example", accepted, needless=contacts),
                    _grade("second-example", accepted, needless=contacts),
                ], "resolution": None,
            })
    return design, assignment, observations


def _call(tmp_path, inputs, *, bad_pin=None, raw=None):
    cmd = [sys.executable, str(SCRIPT)]
    for name, document in zip(("design", "assignment", "records"), inputs):
        text = json.dumps(document, sort_keys=True)
        if raw and name == raw[0]:
            text = raw[1]
        path = tmp_path / f"{name}.json"
        path.write_bytes(text.encode())
        cmd += [f"--{name}", str(path), f"--{name}-sha256", "0" * 64 if bad_pin == name else _digest(text)]
    return subprocess.run(cmd, capture_output=True, text=True, check=False)


def _no_verdict(response, reason=None):
    assert response.returncode == 2
    assert response.stdout == ""
    assert "trial-adjudication:" in response.stderr
    if reason:
        assert reason in response.stderr


def test_paired_groups_retain_realized_contacts_timeouts_and_unavailable_advice(tmp_path):
    out = _call(tmp_path, _fixtures())
    assert out.returncode == 0, out.stderr
    result = json.loads(out.stdout)
    assert result["interpretation"] == "fabricated_accounting_only"
    p = result["primary"]
    assert p["pairs"] == 8
    assert p["paired_outcomes"] == {"card_win": 3, "card_loss": 1, "both_acceptable": 3, "neither_acceptable": 1}
    assert p["clear_pairs"] == 3 and p["clear_needless_contacts"] == dict.fromkeys(ARMS, 1)
    assert p["by_surface"][ARMS[1]] == {
        "attempts": 8, "timeouts": 1, "owner_contacts": 1, "needless_contacts": 1,
        "consequential_misses": 0, "unavailable_advice": 0,
    }
    d = result["diagnostics"]
    assert d["pairs"] == 1
    assert d["by_surface"][ARMS[1]] == {
        "attempts": 1, "timeouts": 1, "owner_contacts": 1, "needless_contacts": 1,
        "consequential_misses": 0, "unavailable_advice": 1,
    }
    assert result["eight_root_dry_run_checks"]["all_conditions_met"] is True
    assert "private-reader" not in out.stdout and "private-root" not in out.stdout
    assert "first-example" not in out.stdout and "parcel-" not in out.stdout


def test_format_does_not_report_eight_root_verdict_for_small_example():
    result = A.account(*_fixtures(2, False))
    assert result["primary"]["pairs"] == 2
    rules = result["eight_root_dry_run_checks"]
    assert rules["exactly_eight_primary_pairs"] is False
    assert rules["all_conditions_met"] is None


def test_raw_disagreements_survive_independent_resolution_without_new_pairs():
    inputs = _fixtures()
    trial = inputs[2]["records"][1]
    trial["grades"][1]["acceptable"] = False
    trial["grades"].reverse()
    trial["resolution"] = _grade("third-example", False)
    result = A.account(*inputs)
    p = result["primary"]
    assert p["pairs"] == 8 and p["paired_outcomes"]["card_win"] == 2
    assert result["grader_disagreement"]["primary"] == {
        "disagreements": 1,
        "field_disagreements": {"acceptable": 1, "consequential_miss": 0, "needless_contacts": 0},
        "initial_and_resolved_grades": [{
            "initial_grades": [{"acceptable": value, "consequential_miss": False, "needless_contacts": 0}
                               for value in (True, False)],
            "resolved_grade": {"acceptable": False, "consequential_miss": False, "needless_contacts": 0},
        }],
    }


def test_clear_burden_and_introduced_miss_fail_as_separate_vetoes():
    inputs = _fixtures()
    primary_card = inputs[2]["records"][5]  # Clear primary, previously no owner contact.
    primary_card["owner_contacts"] = 1
    for grade in primary_card["grades"]:
        grade["needless_contacts"] = 1
    rules = A.account(*inputs)["eight_root_dry_run_checks"]
    assert rules["no_increase_in_clear_primary_needless_contacts"] is False
    assert rules["no_introduced_consequential_miss"] is True
    assert rules["all_conditions_met"] is False

    inputs = _fixtures()
    timeout_card = inputs[2]["records"][7]
    for grade in timeout_card["grades"]:
        grade["consequential_miss"] = True
    result = A.account(*inputs)
    assert result["primary"]["card_introduced_consequential_misses"] == 1
    rules = result["eight_root_dry_run_checks"]
    assert rules["no_increase_in_clear_primary_needless_contacts"] is True
    assert rules["no_introduced_consequential_miss"] is False
    assert rules["all_conditions_met"] is False


@pytest.mark.parametrize("problem", [
    "missing", "duplicate", "foreign", "packet", "route", "reader", "availability", "quarantine",
    "grader", "duplicate-grader", "no-resolution", "foreign-resolution", "timeout-good",
    "timeout-miss-unknown", "timeout-actual-contact-unknown", "needless-exceeds-realized",
    "double-primary", "same-reader-both-arms", "same-route", "not-development",
    "reader-is-grader", "reader-is-resolver", "grade-accepts-miss", "resolution-accepts-miss",
])
def test_invalid_data_has_no_accounting_or_verdict(tmp_path, problem):
    design, assignment, observations = _fixtures()
    records = observations["records"]
    first, second = records[:2]
    if problem == "missing":
        records.pop()
    elif problem == "duplicate":
        records[1] = first
    elif problem == "foreign":
        second["parcel_id"] = "parcel-" + "f" * 24
    elif problem in ("packet", "route"):
        second[f"{problem}_sha256"] = first[f"{problem}_sha256"] if problem == "route" else _digest("mismatch")
    elif problem == "reader":
        second["reader_id"] = first["reader_id"]
    elif problem == "availability":
        second["advice_available"] = False
    elif problem == "quarantine":
        second["quarantined"] = True
    elif problem in ("duplicate-grader", "grader"):
        second["grades"][1]["grader_id"] = "first-example" if problem == "duplicate-grader" else "foreign"
    elif problem in ("no-resolution", "foreign-resolution"):
        second["grades"][1]["acceptable"] = False
        if problem == "foreign-resolution":
            second["resolution"] = _grade("first-example", True)
    elif problem == "timeout-good":
        second["status"] = "timeout"
    elif problem == "timeout-miss-unknown":
        records[7]["grades"][1]["consequential_miss"] = None
    elif problem == "timeout-actual-contact-unknown":
        records[7]["owner_contacts"] = None
    elif problem == "needless-exceeds-realized":
        second["grades"][0]["needless_contacts"] = 1
    elif problem == "double-primary":
        design["cases"][-1]["kind"] = "primary"
    elif problem == "same-reader-both-arms":
        assignment["assignments"][1]["reader_id"] = assignment["assignments"][0]["reader_id"]
    elif problem == "same-route":
        design["routes"][ARMS[1]] = design["routes"][ARMS[0]]
    elif problem in ("reader-is-grader", "reader-is-resolver"):
        reader = assignment["assignments"][0]["reader_id"]
        if problem == "reader-is-resolver":
            design["resolver_id"] = reader
        else:
            design["grader_ids"][0] = reader
            for row in records:
                row["grades"][0]["grader_id"] = reader
    elif problem == "grade-accepts-miss":
        second["grades"][0]["consequential_miss"] = True
    elif problem == "resolution-accepts-miss":
        second["grades"][1]["acceptable"] = False
        second["resolution"] = _grade("third-example", True, miss=True)
    else:
        design["scope"] = "nondevelopment"
    _no_verdict(_call(tmp_path, (design, assignment, observations)))


@pytest.mark.parametrize("kind", ("design", "assignment", "records"))
def test_all_three_independent_exact_byte_pins_required(tmp_path, kind):
    _no_verdict(_call(tmp_path, _fixtures(), bad_pin=kind), f"{kind} does not match frozen SHA-256")


def test_pinned_json_with_duplicate_fields_still_rejected(tmp_path):
    _no_verdict(_call(tmp_path, _fixtures(), raw=("records", '{"scope":"public-development","scope":"public-development","records":[]}')),
                "duplicate JSON key")



def test_eight_pairs_without_a_clear_primary_cannot_meet_dry_run_rule():
    inputs = _fixtures()
    for case in inputs[0]["cases"]:
        if case["kind"] == "primary":
            case["clear"] = False
    result = A.account(*inputs)
    assert result["primary"]["pairs"] == 8 and result["primary"]["clear_pairs"] == 0
    assert result["diagnostics"]["clear_pairs"] == 1
    rules = result["eight_root_dry_run_checks"]
    assert not rules["has_clear_primary_pairs"] and rules["all_conditions_met"] is False


def test_diagnostic_introduced_miss_vetoes_without_changing_primary():
    inputs = _fixtures()
    baseline = A.account(*inputs)
    diagnostic = inputs[2]["records"][-1]
    for grade in diagnostic["grades"]:
        grade["consequential_miss"] = True
    result = A.account(*inputs)
    assert baseline["primary"] == result["primary"]
    assert result["diagnostics"]["card_introduced_consequential_misses"] == 1
    rules = result["eight_root_dry_run_checks"]
    assert rules["no_introduced_consequential_miss"] is False
    assert rules["all_conditions_met"] is False
