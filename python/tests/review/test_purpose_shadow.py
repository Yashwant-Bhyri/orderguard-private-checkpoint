from copy import deepcopy
import json
from pathlib import Path

from orderguard_review.cli import main
from orderguard_review.purpose_shadow import make_request, review_card

FIXTURE = Path(__file__).resolve().parents[3] / "research/system_one/path2_slice/dev_cases.json"


def test_purpose_shadow_keeps_evidence_equal_across_variants_and_binds_cut():
    case = json.loads(FIXTURE.read_text())["cases"][0]
    case["evidence"].append({"id": "LATE", "known_at": "2026-01-08T20:01:00+08:00", "text": "Later correction"})
    direct, fork = [make_request(case, variant) for variant in ("direct", "decision-fork")]
    assert direct["packet"] == fork["packet"]
    assert direct["packet_sha256"] == fork["packet_sha256"]
    assert direct["instructions"] != fork["instructions"]
    assert "LATE" not in {record["id"] for record in direct["packet"]["evidence"]}


def test_unavailable_response_never_becomes_advice():
    case = json.loads(FIXTURE.read_text())["cases"][0]
    card = review_card(make_request(case, "direct"), None)
    assert card == {"authority": "advisory_only", "available": False, "reason": "no_model_response"}


def test_render_through_cli_and_reject_invalid_or_authorizing_output(tmp_path, capsys):
    case = json.loads(FIXTURE.read_text())["cases"][0]
    args = ["purpose-shadow", "--cases", str(FIXTURE), "--case-id", case["id"]]
    assert main(args) == 0
    request = json.loads(capsys.readouterr().out)
    answer = {
        "disposition": "ask",
        "readings": ["Dashboard placement may not reflect a charter change."],
        "citations": [{"evidence_id": "E03", "quote": "I moved the panel to match the template"}],
        "uncertainty": "Placement does not settle purpose.",
        "follow_up": "Was this change just for the dashboard?",
    }
    response = tmp_path / "answer.json"
    args += ["--response", str(response)]
    response.write_text(json.dumps(answer))
    assert main(args) == 0
    card = json.loads(capsys.readouterr().out)
    assert card["packet_sha256"] == request["packet_sha256"]
    assert card["authority"] == "advisory_only"
    assert card["response_origin"] == "supplied_unverified"
    assert card["follow_up"] == answer["follow_up"]
    alias = deepcopy(answer)
    alias["citations"][0]["exact_quote"] = alias["citations"][0].pop("quote")
    response.write_text(json.dumps(alias))
    assert main(args) == 0
    assert json.loads(capsys.readouterr().out)["citations"] == answer["citations"]
    for change in ("bad quote", "not admitted", "action key", "ambiguous alias", "two questions"):
        broken = deepcopy(answer)
        if change == "bad quote":
            broken["citations"][0]["quote"] = "I changed the charter"
        elif change == "not admitted":
            broken["citations"][0]["evidence_id"] = "LATE"
        elif change == "ambiguous alias":
            broken["citations"][0]["exact_quote"] = broken["citations"][0]["quote"]
        elif change == "two questions":
            broken["follow_up"] = "Was this just layout? Is the goal different?"
        else:
            broken["execute"] = True
        response.write_text(json.dumps(broken))
        assert main(args) == 2
        assert capsys.readouterr().out == ""


def test_late_correction_refreshes_current_card_but_not_archived_or_sibling_packet():
    ambiguous, sibling = json.loads(FIXTURE.read_text())["cases"]
    initial, control = [make_request(case, "direct") for case in (ambiguous, sibling)]
    corrected = deepcopy(ambiguous)
    corrected["evidence"].append({
        "id": "E06",
        "known_at": "2026-01-09T17:00:00Z",
        "text": "Fictional owner Nora: 'Yesterday I meant to change the chart order, not the rehearsal purpose.'",
    })
    assert make_request(corrected, "direct") == initial
    corrected["as_of"] = "2026-01-09T17:00:00Z"
    current = make_request(corrected, "direct")
    assert current["packet"]["evidence"][-1]["id"] == "E06"
    assert current["packet_sha256"] != initial["packet_sha256"]
    assert make_request(sibling, "direct") == control

    answer = {
        "disposition": "interpret",
        "readings": ["The change applies to chart order only."],
        "citations": [{"evidence_id": "E06", "quote": "change the chart order, not the rehearsal purpose"}],
        "uncertainty": "Low at this cut, because the owner clarified the distinction.",
        "follow_up": None,
    }
    assert review_card(current, answer)["disposition"] == "interpret"
    try:
        review_card(initial, answer)
    except ValueError as e:
        assert "does not match admitted evidence" in str(e)
    else:
        raise AssertionError("historical card accepted a future correction")


def test_evidence_only_uses_same_packet_as_both_arms_and_has_no_interpretation(capsys):
    case = json.loads(FIXTURE.read_text())["cases"][0]
    args = ["purpose-shadow", "--cases", str(FIXTURE), "--case-id", case["id"]]
    assert main(args + ["--evidence-only"]) == 0
    control = json.loads(capsys.readouterr().out)
    assert set(control) == {"view", "authority", "packet_sha256", "packet"}
    assert control["view"] == "evidence_only"
    assert control["authority"] == "advisory_only"
    for variant in ("direct", "decision-fork"):
        assert main(args + ["--variant", variant]) == 0
        arm = json.loads(capsys.readouterr().out)
        assert control["packet"] == arm["packet"]
        assert control["packet_sha256"] == arm["packet_sha256"]
    try:
        main(args + ["--evidence-only", "--response", "unused.json"])
    except SystemExit as error:
        assert error.code == 2
        assert "not allowed with argument" in capsys.readouterr().err
    else:
        raise AssertionError("evidence-only mode accepted a model response")


def test_development_history_preserves_early_cut_and_unrelated_evidence():
    cases = json.loads(FIXTURE.with_name("long_dev_cases.json").read_text())["cases"]
    before, after, sibling = cases
    original = make_request(before, "direct")["packet"]
    updated = make_request(after, "direct")["packet"]
    assert original["question"] == updated["question"]
    assert updated["evidence"][:-1] == original["evidence"]
    assert updated["evidence"][-1]["id"] == "P07"

    # Even if a caller supplies the amended history to a historical request,
    # its later-known clarification is not admitted at the old cut.
    reconstructed = {**before, "evidence": after["evidence"]}
    assert make_request(reconstructed, "direct") == make_request(before, "direct")

    sibling_evidence = make_request(sibling, "direct")["packet"]["evidence"]
    assert {r["id"] for r in sibling_evidence}.isdisjoint(r["id"] for r in updated["evidence"])
