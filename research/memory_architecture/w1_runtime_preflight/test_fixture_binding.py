import copy

from check_fixture_binding import load_contract, verify_binding


def test_existing_replay_fixture_hash_and_known_prefix_order_are_stable():
    result = verify_binding(load_contract())
    assert result["accepted"] is True
    assert result["fixture_hash_matches"] is True
    assert result["ordered_ids_match_known_prefix"] is True
    assert result["capture_status_is_not_observed"] is True
    assert result["actual_visible_ordered_ids"] == ["fact-old", "fact-late-correction"]
    assert result["authority"] == "NONE"


def test_reordered_duplicate_control_is_rejected():
    contract = copy.deepcopy(load_contract())
    contract["intended_hook_input"]["ordered_source_ids"] = ["fact-late-correction", "fact-old"]
    result = verify_binding(contract)
    assert result["fixture_hash_matches"] is True
    assert result["ordered_ids_match_known_prefix"] is False
    assert result["accepted"] is False


def test_prepared_input_cannot_be_relabelled_as_observed_runtime_input():
    contract = copy.deepcopy(load_contract())
    contract["intended_hook_input"]["capture_status"] = "OBSERVED_RUNTIME_INPUT"
    result = verify_binding(contract)
    assert result["capture_status_is_not_observed"] is False
    assert result["accepted"] is False
