"""Development-only checks of the offline Path 2 reader presentation boundary."""
from copy import deepcopy
import json
import os
from pathlib import Path
import re
import subprocess
import sys

import pytest

from orderguard_review.purpose_shadow import make_request, review_card

ROOT = Path(__file__).resolve().parents[3]
SLICE = ROOT / "research/system_one/path2_slice"
CASES = SLICE / "long_dev_cases.json"


def _case_list():
    return json.loads(CASES.read_text(encoding="utf-8"))["cases"]


def _run(case, *, cases=CASES, card=None, expected_variant="direct"):
    command = [
        sys.executable, str(SLICE / "trial_export.py"),
        "--cases", str(cases), "--case-id", case["id"],
    ]
    if card is not None:
        command += ["--card", str(card), "--expect-variant", expected_variant]
    return subprocess.run(
        command, cwd=ROOT, env={**os.environ, "PYTHONPATH": str(ROOT / "python")},
        capture_output=True, text=True, check=False,
    )


def _card(case, variant="direct", *, evidence_index=0):
    evidence = case["evidence"][evidence_index]
    ident = evidence["id"]
    return review_card(make_request(case, variant), {
        "disposition": "ask",
        "readings": [f"The deliberation turns on {ident}."],
        "citations": [{"evidence_id": ident, "quote": evidence["text"]}],
        "uncertainty": f"The scope described by {ident} is the issue.",
        "follow_up": f"Which review does {ident} apply to?",
    })


def _put(tmp_path, record, name="private-card.json"):
    path = tmp_path / name
    path.write_text(json.dumps(record), encoding="utf-8")
    return path


def _visible(process):
    assert process.returncode == 0, process.stderr
    assert not process.stderr
    return json.loads(process.stdout)


def _reject(process):
    assert process.returncode == 2
    assert not process.stdout
    assert "trial-export:" in process.stderr


def test_export_equal_evidence_opaque_ids_and_linkable_advice(tmp_path):
    case, _, sibling = _case_list()
    control_process = _run(case)
    control = _visible(control_process)
    card = _card(case, variant="decision-fork")
    helped_process = _run(case, card=_put(tmp_path, card), expected_variant="decision-fork")
    helped = _visible(helped_process)
    another = _visible(_run(case))
    sibling_view = _visible(_run(sibling))
    assert len({control["case_id"], helped["case_id"], another["case_id"]}) == 3
    assert re.fullmatch(r"case-[\w-]{24}", helped["case_id"], re.ASCII)
    assert set(control) == set(helped) == {"case_id", "as_of", "question", "evidence", "review_card"}
    assert {key: control[key] for key in ("as_of", "question", "evidence")} == {
        key: helped[key] for key in ("as_of", "question", "evidence")
    }
    assert control["review_card"] is None
    assert [row["id"] for row in helped["evidence"]] == [row["id"] for row in sibling_view["evidence"]]
    source = make_request(case, "direct")["packet"]["evidence"]
    assert [{"known_at": row["known_at"], "text": row["text"]} for row in source] == [
        {"known_at": row["known_at"], "text": row["text"]} for row in helped["evidence"]
    ]
    advice = helped["review_card"]
    label = helped["evidence"][0]["id"]
    assert advice["citations"] == [{"evidence_id": label, "quote": source[0]["text"]}]
    assert label in advice["readings"][0] and label in advice["follow_up"] and label in advice["uncertainty"]
    visible_text = control_process.stdout + helped_process.stdout
    for private in [case["id"], card["packet_sha256"], "decision-fork", "request_variant",
                    "response_origin", "packet_sha256", "supplied_unverified",
                    *(row["id"] for row in source)]:
        assert private not in visible_text


def test_late_correction_cannot_enter_early_view_or_card(tmp_path):
    early, late, _ = _case_list()
    amended = {**early, "evidence": late["evidence"]}
    cases = _put(tmp_path, {"cases": [amended, late]}, "amended.json")
    original = _visible(_run(early))["evidence"]
    rebuilt = _visible(_run(early, cases=cases))["evidence"]
    now = _visible(_run(late, cases=cases))["evidence"]
    assert original == rebuilt == now[:-1]
    assert now[-1]["text"] == late["evidence"][-1]["text"]

    late_card = _card(late, evidence_index=-1)
    _reject(_run(early, cases=cases, card=_put(tmp_path, late_card)))
    late_card["packet_sha256"] = make_request(early, "direct")["packet_sha256"]
    _reject(_run(early, cases=cases, card=_put(tmp_path, late_card)))

    early_card = _card(early)
    early_card["readings"].append(f"Check {late['evidence'][-1]['id']} for more detail.")
    _reject(_run(early, cases=cases, card=_put(tmp_path, early_card)))


@pytest.mark.parametrize("change", ["variant", "origin", "authority", "extra", "wrong_quote", "unavailable"])
def test_reject_invalid_card_provenance_or_citations(tmp_path, change):
    case = _case_list()[0]
    card = _card(case)
    if change == "variant":
        card["request_variant"] = "decision-fork"
    elif change == "origin":
        card["response_origin"] = "verified"
    elif change == "authority":
        card["authority"] = "execute"
    elif change == "extra":
        card["instructions"] = "hidden method label"
    elif change == "wrong_quote":
        card["citations"][0]["quote"] = "not an admitted quote"
    else:
        card["available"] = False
    _reject(_run(case, card=_put(tmp_path, card)))


@pytest.mark.parametrize("kind", [
    "case", "method", "hash", "model", "control name",
    "direct parentheses", "fork slash", "reviewer signature", "foreign hash",
])
def test_reject_explicit_labels_in_candidate_prose_without_echo(tmp_path, kind):
    case = _case_list()[0]
    card = _card(case)
    secret = {
        "case": case["id"], "method": "Decision Fork", "hash": card["packet_sha256"],
        "model": "GPT-6.2 Astra", "control name": "evidence-only",
        "direct parentheses": "Arm (direct)", "fork slash": "Decision/fork",
        "reviewer signature": "Reviewed by Astra",
        "foreign hash": "fa" * 32,
    }[kind]
    card["uncertainty"] = f"Disclosure: {secret}."
    process = _run(case, card=_put(tmp_path, card))
    _reject(process)
    assert secret not in process.stderr


def test_reject_source_label_in_evidence_rather_than_change_a_quote(tmp_path):
    case = deepcopy(_case_list()[0])
    case["evidence"][0]["text"] += f" Source case label: {case['id']}."
    modified = _put(tmp_path, {"cases": [case]}, "unblinded.json")
    process = _run(case, cases=modified)
    _reject(process)
    assert case["id"] not in process.stderr


def test_ordinary_use_of_direct_is_not_a_method_label(tmp_path):
    case = _case_list()[0]
    card = _card(case)
    card["uncertainty"] = "There is no direct confirmation of how wide the change was."
    result = _visible(_run(case, card=_put(tmp_path, card)))
    assert result["review_card"]["uncertainty"] == card["uncertainty"]
