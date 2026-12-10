"""Development-only checks of the offline scorer parcel boundary."""
from __future__ import annotations

import json
import os
from pathlib import Path
import subprocess
import sys

import pytest


from orderguard_review.purpose_shadow import make_request, review_card


ROOT = Path(__file__).resolve().parents[3]
SLICE = ROOT / "research/system_one/path2_slice"
HELPER = SLICE / "scorer_parcel.py"


def _presentation(*, advice=False):
    return {
        "case_id": "case-" + ("B" if advice else "A") * 24,
        "as_of": "2026-06-02T10:00:00Z",
        "question": "What should the fictional archive desk check next?",
        "evidence": [{
            "id": "evidence-01", "known_at": "2026-06-01T10:00:00Z",
            "text": "The duplicate shelf list has not yet been reconciled.",
        }],
        "review_card": {
            "readings": ["review-card-only-sentinel"],
            "request_variant": "decision-fork",
            "packet_sha256": "b" * 64,
        } if advice else None,
    }


def _decision():
    return {
        "action": "inspect_record",
        "affected_decision": "Whether to close the shelf review.",
        "next_step": "Compare evidence-01 with the accession ledger before closing the review.",
        "evidence_ids": ["evidence-01"],
        "unresolved_fact": "The lists may contain duplicates.",
    }


def _run(tmp_path, presentation, decision):
    inputs = []
    for arg, obj in (("presentation", presentation), ("decision", decision)):
        path = tmp_path / (arg + ".json")
        path.write_text(json.dumps(obj), encoding="utf-8")
        inputs.extend([f"--{arg}", str(path)])
    return subprocess.run([sys.executable, str(HELPER), *inputs], text=True, capture_output=True, check=False)


def _rejected(process):
    assert process.returncode == 2
    assert not process.stdout
    assert process.stderr.startswith("scorer-parcel:")


def test_opposite_assignments_produce_identical_scorer_bytes(tmp_path):
    control = _presentation()
    treatment = _presentation(advice=True)
    outputs = [_run(tmp_path, presentation, _decision()) for presentation in (control, treatment)]
    assert all(result.returncode == 0 and not result.stderr for result in outputs), outputs
    assert outputs[0].stdout == outputs[1].stdout
    parcel = json.loads(outputs[0].stdout)
    assert set(parcel) == {"as_of", "question", "evidence", "operator_decision"}
    assert parcel["operator_decision"] == {**_decision(), "answer_branches": None}
    assert all(parcel[key] == control[key] for key in ("as_of", "question", "evidence"))
    excluded = (control["case_id"], treatment["case_id"], "review_card", "review-card-only-sentinel",
                "decision-fork", "packet_sha256", "b" * 64)
    assert not any(value in result.stdout for value in excluded for result in outputs)


@pytest.mark.parametrize("cue", [
    "Decision Fork", "evidence-only", "request_variant", "GPT-6.2 Astra",
    "review card", "control arm", "direct baseline", "Arm (direct)", "Decision/fork", "Reviewed by Astra", "a" * 64, "case-" + "A" * 24,
])
def test_explicit_cue_fails_closed_without_echo(tmp_path, cue):
    decision = _decision()
    decision["next_step"] = f"I selected this because of {cue}."
    result = _run(tmp_path, _presentation(), decision)
    _rejected(result)
    assert cue.casefold() not in result.stderr.casefold()


@pytest.mark.parametrize("bad_ref", ["evidence-02", "private-source-id"])
def test_unknown_structured_source_reference_is_rejected(tmp_path, bad_ref):
    decision = _decision()
    decision["evidence_ids"] = [bad_ref]
    _rejected(_run(tmp_path, _presentation(), decision))


def test_unknown_prose_alias_is_rejected_even_with_valid_structured_citation(tmp_path):
    decision = _decision()
    decision["affected_decision"] = "Whether to accept Evidence-08."
    _rejected(_run(tmp_path, _presentation(), decision))


@pytest.mark.parametrize("extra_field", ["method", "timing_ms", "authority", "unrecognized"])
def test_no_extra_operator_fields(tmp_path, extra_field):
    decision = {**_decision(), extra_field: "a field the scorer need not receive"}
    _rejected(_run(tmp_path, _presentation(), decision))


def test_non_neutral_source_extra_or_future_record_is_rejected(tmp_path):
    future = _presentation()
    future["evidence"][0]["known_at"] = "2026-06-03T10:00:00Z"
    _rejected(_run(tmp_path, future, _decision()))
    labeled = _presentation()
    labeled["evidence"][0]["source_id"] = "private-source-id"
    _rejected(_run(tmp_path, labeled, _decision()))


def test_owner_question_preserves_branches_but_rejects_method_cue_in_branch(tmp_path):
    decision = {
        **_decision(),
        "action": "ask_person",
        "next_step": "Ask the archivist which document should govern reconciliation.",
        "answer_branches": ["If the signed ledger governs, compare against it.",
                            "If the inventory printout governs, request a corrected copy."],
    }
    result = _run(tmp_path, _presentation(), decision)
    assert result.returncode == 0, result.stderr
    assert json.loads(result.stdout)["operator_decision"] == decision
    decision["answer_branches"][1] = "If the evidence-only arm governs, retry."
    _rejected(_run(tmp_path, _presentation(), decision))


def test_case_051_real_export_and_scorer_keep_legitimate_card_reference(tmp_path):
    source = SLICE / "long_dev_cases.json"
    case = next(row for row in json.loads(source.read_text(encoding="utf-8"))["cases"] if row["id"] == "case-051")
    rendered = review_card(make_request(case, "direct"), {
        "disposition": "interpret",
        "readings": ["Reconstruction remains the measure of success; the note count gives workload context."],
        "citations": [
            {"evidence_id": "C04", "quote": "The written success criterion on the review card is unchanged."},
            {"evidence_id": "C05", "quote": "Keep using the unresolved-items reconstruction question as the success measure."},
        ],
        "uncertainty": "The owner has not specified a particular banner layout.",
        "follow_up": None,
    })
    card = tmp_path / "rendered.json"
    card.write_text(json.dumps(rendered), encoding="utf-8")
    command = [sys.executable, str(SLICE / "trial_export.py"), "--cases", str(source), "--case-id", case["id"]]
    environment = {**os.environ, "PYTHONPATH": os.pathsep.join(
        filter(None, (str(ROOT / "python"), os.environ.get("PYTHONPATH")))
    )}
    presentations = []
    for extra in ([], ["--card", str(card), "--expect-variant", "direct"]):
        result = subprocess.run(command + extra, cwd=ROOT, env=environment, text=True, capture_output=True, check=False)
        assert result.returncode == 0, result.stderr
        presentations.append(json.loads(result.stdout))
    control, advice = presentations
    assert control["review_card"] is None
    assert advice["review_card"] is not None
    assert control["case_id"] != advice["case_id"]
    decision = {
        "action": "continue_review",
        "affected_decision": "Which measure should guide the paper rehearsal review.",
        "next_step": "Use unresolved-items reconstruction as the measure and note count as workload context.",
        "evidence_ids": ["evidence-04", "evidence-05"],
        "unresolved_fact": None,
    }
    results = [_run(tmp_path, presentation, decision) for presentation in presentations]
    assert all(result.returncode == 0 and not result.stderr for result in results), results
    assert results[0].stdout == results[1].stdout
    scorer = json.loads(results[0].stdout)
    assert scorer["evidence"] == control["evidence"] == advice["evidence"]
    assert scorer["evidence"][3]["text"] == case["evidence"][3]["text"]
    assert "review card" in scorer["evidence"][3]["text"]


@pytest.mark.parametrize("field", ["question", "evidence"])
@pytest.mark.parametrize("cue", ["Decision/fork", "Reviewed by Astra", "b" * 64])
def test_explicit_method_or_digest_still_rejected_in_evidence_and_question(tmp_path, field, cue):
    presentation = _presentation()
    if field == "question":
        presentation["question"] += " Marker: " + cue
    else:
        presentation["evidence"][0]["text"] += " Marker: " + cue
    result = _run(tmp_path, presentation, _decision())
    _rejected(result)
    assert cue.casefold() not in result.stderr.casefold()
