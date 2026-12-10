"""Portable contract audit, without local inference or used model replies."""
import json

from research.memory_optional_compact_coverage import backend, coverage
from research.memory_optional_context import router
from research.memory_optional_local_ranking import ranking


def must_refuse(body, ids):
    try:
        coverage.parse_compact(json.dumps(body), ids)
    except (ValueError, TypeError, KeyError):
        return
    raise AssertionError("accepted invalid review")


def main():
    rows = []
    for n in range(1, ranking.MAX_CARDS + 1):
        ids = [f"card-{i:02d}" for i in range(n)]
        shape = backend.response_schema(ids)
        eligibility = shape["properties"]["eligibility"]
        ranked = shape["properties"]["ranked_ids"]
        assert eligibility["required"] == ids
        assert list(eligibility["properties"]) == ids
        assert ranked["items"]["enum"] == ids and ranked["maxItems"] == n
        valid = {"v": 1, "eligibility": dict.fromkeys(ids, "N00"), "ranked_ids": []}
        assert not coverage.parse_compact(json.dumps(valid), ids)
        valid["eligibility"][ids[-1]] = "D11"
        valid["ranked_ids"] = ids[-1:]
        assert list(coverage.parse_compact(json.dumps(valid), ids)) == ids[-1:]
        must_refuse({**valid, "ranked_ids": []}, ids)
        must_refuse({**valid, "ranked_ids": ["excluded-card"]}, ids)
        must_refuse({**valid, "eligibility": {k: v for k, v in valid["eligibility"].items()
                                            if k != ids[0]}}, ids)
        must_refuse({**valid, "eligibility": {**valid["eligibility"], "excluded-card": "N00"}}, ids)
        rows.append({"candidate_count": n, "valid_controls": 2, "refused_controls": 4})
    print(router.raw_json({"schema": "og.memory-optional-cardinality.portable/v1",
                           "cases": rows, "model_calls": 0, "sends": 0}).decode())


if __name__ == "__main__":
    main()
