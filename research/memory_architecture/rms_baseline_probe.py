"""Report-only W1 probe of the legacy Memory projection, using invented data.

From this checkout's root:
    PYTHONPATH=python python3 -B research/memory_architecture/rms_baseline_probe.py

Uses the legacy Memory public API and an in-memory SQLite database. An exit
code of zero means the probe emitted a report, not that W1 passed.
"""
from __future__ import annotations

import inspect
import json

from orderguard_memory import Memory


_VENDOR = "Fictional Zephermint Paperworks"
_ORIGINAL_ID = "fictional-invoice-1"
_CORRECTION_ID = "fictional-date-correction-1"
_CUT = "2026-08-20T23:30:00Z"
_AMOUNT_QUOTE = "USD 12,740"
_ORIGINAL_DUE = "2026-09-02"
_CORRECTED_DUE = "2026-09-18"
_QUERY = "SELECT source, amount_usd, due FROM obligations ORDER BY row_id"
_SCHEMA = {
    "op": "add_table",
    "table": "obligations",
    "key": ["vendor"],
    "columns": [
        {"name": "vendor", "type": "text"},
        {"name": "amount_usd", "type": "number"},
        {"name": "due", "type": "date"},
    ],
}


def _cell(value: str | int, quote: str) -> dict:
    return {"value": value, "quote": quote}


def _projected_row(mem: Memory) -> dict:
    result = mem.query(_QUERY, as_of=_CUT)
    if len(result.get("rows", [])) != 1:
        raise RuntimeError(f"expected one synthetic projected row, got {result!r}")
    cols, row = result["columns"], result["rows"][0]
    if len(cols) != len(row):
        raise RuntimeError("projected columns and values do not align")
    return dict(zip(cols, row))


def run_probe() -> dict:
    mem = Memory(":memory:")
    mem.apply([_SCHEMA])
    mem.add(
        _ORIGINAL_ID, "2026-08-04T09:00:00Z", "memo", "fictional-record",
        "Initial payable", f"{_VENDOR} is owed {_AMOUNT_QUOTE}, due {_ORIGINAL_DUE}.",
    )
    mem.add(
        _CORRECTION_ID, "2026-08-14T09:00:00Z", "memo", "fictional-record",
        "Corrected due date", f"{_VENDOR} moved the due date to {_CORRECTED_DUE}.",
    )
    mem.file(_ORIGINAL_ID, "obligations", {
        "vendor": _cell(_VENDOR, _VENDOR),
        "amount_usd": _cell(12740, _AMOUNT_QUOTE),
        "due": _cell(_ORIGINAL_DUE, _ORIGINAL_DUE),
    })
    raw_ids = [sid for sid in (_ORIGINAL_ID, _CORRECTION_ID) if mem.get(sid) is not None]
    raw_valid_before = mem.verify()
    before = _projected_row(mem)

    # Publish a projection for the already present raw correction, without
    # adding any raw record or changing which raw sources were visible.
    correction_row = mem.file(_CORRECTION_ID, "obligations", {
        "vendor": _cell(_VENDOR, _VENDOR),
        "due": _cell(_CORRECTED_DUE, _CORRECTED_DUE),
    })
    after = _projected_row(mem)
    explanation = mem.why(correction_row)
    amount_quote = explanation["quotes"]["amount_usd"]
    row_source = explanation["row"]["source"]
    signatures = list(inspect.signature(Memory.query).parameters)[2:]

    return {
        "probe": "w1_legacy_memory_baseline_v1",
        "status": "report_only",
        "w1_certified": False,
        "scope": {
            "target": "legacy orderguard_memory.Memory public API only",
            "data": "synthetic fixture; in-memory SQLite; no external data or calls",
            "not_tested": [
                "new W1 implementation", "OpenCode compaction", "paper or live broker integration",
            ],
        },
        "raw_chain": {
            "source_ids_present_before_both_queries": raw_ids,
            "verify_before_correction_filed": raw_valid_before,
            "verify_after_correction_filed": mem.verify(),
            "scope": "Validates raw log integrity, not the stability or provenance of projected cells.",
        },
        "source_visible_projection": {
            "same_as_of_cut": _CUT,
            "before_correction_filed": before,
            "after_correction_filed": after,
            "changed_at_same_cut": before != after,
            "scope": "Re-queries the present projection using the same source-time cut.",
        },
        "as_known_and_as_reported": {
            "legacy_query_optional_parameters": signatures,
            "as_known_at_commit_interface_present": callable(getattr(mem, "as_known_at", None)),
            "as_reported_snapshot_interface_present": callable(getattr(mem, "as_reported", None)),
            "scope": "No independent commit-cut query or archived report lookup was exercised. "
                     "The first answer was captured by the test harness, not archived by Memory.",
            "harness_captured_first_answer": before,
        },
        "field_origin": {
            "field": "amount_usd",
            "carried_quote": amount_quote,
            "fixture_original_source_id": _ORIGINAL_ID,
            "reported_row_source_id": row_source,
            "quote_in_fixture_original_source": amount_quote in mem.get(_ORIGINAL_ID)["body"],
            "quote_in_reported_row_source": amount_quote in mem.get(row_source)["body"],
            "reported_dependency_count": len(explanation["rests_on"]),
            "scope": "The expected origin comes from the fixture. A quote plus the row-level source "
                     "does not attest per-field origin.",
        },
    }


if __name__ == "__main__":
    print(json.dumps(run_probe(), indent=2, sort_keys=True, allow_nan=False))
