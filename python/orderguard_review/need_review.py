"""Opt-in second question at the scope-review boundary. Never an action or an owner verifier."""
from __future__ import annotations

import hashlib
import json
import re
from datetime import datetime, timezone

from .scope import scope_check

_SCHEMA = "og.documented-additional-quantity/v1"
_FIELDS = {"schema", "book_id", "period_id", "as_of", "ticker", "side", "unit",
           "additional_units_needed", "source_ref", "declared_author_role"}


def _utc(s):
    if not isinstance(s, str) or not re.fullmatch(r"[0-9]{4}-[0-9]{2}-[0-9]{2}T[0-9]{2}:[0-9]{2}:[0-9]{2}Z", s):
        return False
    try:
        return datetime.fromisoformat(s[:-1]).replace(tzinfo=timezone.utc) is not None
    except ValueError:
        return False


def _unique(pairs):
    result = {}
    for k, v in pairs:
        if k in result:
            raise ValueError("duplicate field")
        result[k] = v
    return result


def _text(value):
    return isinstance(value, str) and bool(value.strip()) and len(value) <= 180


def _read_need(order, period_id, as_of, record, expected_sha256):
    base = {"record_supplied": record is not None, "documented_quantity_fit": None,
            "owner_authorship": "not_verified", "owner_purpose_fit": "not_established",
            "execution_authority": "not_assessed", "source": None}
    def skip(reason):
        return {**base, "status": "not_checked", "reason": reason}

    if record is None:
        return skip("record_absent")
    if not isinstance(record, bytes) or not (0 < len(record) <= 8192):
        return skip("unsupported_record")
    if not isinstance(expected_sha256, str) or not re.fullmatch("[0-9a-f]{64}", expected_sha256):
        return skip("separate_source_pin_required")
    if hashlib.sha256(record).hexdigest() != expected_sha256:
        return skip("source_bytes_do_not_match_pin")
    try:
        r = json.loads(record.decode("utf-8"), object_pairs_hook=_unique)
    except (ValueError, RecursionError):
        return skip("malformed_record")
    if not isinstance(r, dict) or set(r) != _FIELDS or r["schema"] != _SCHEMA:
        return skip("unsupported_record")
    if not all(_text(r[k]) for k in ("book_id", "period_id", "ticker", "source_ref")):
        return skip("unsupported_record")
    if r["declared_author_role"] not in ("owner", "planner", "unspecified"):
        return skip("unsupported_record")
    if not _utc(as_of) or not _text(period_id) or not _text(order.get("book_id")):
        return skip("review_scope_missing")
    if (r["book_id"], r["period_id"], r["as_of"], r["ticker"], r["side"]) != (
        order["book_id"], period_id, as_of, order.get("ticker"), order.get("side")
    ):
        return skip("record_not_bound_to_review_scope")
    if r["side"] != "buy" or r["unit"] != "whole_units" or order.get("quantity_unit") != r["unit"]:
        return skip("unsupported_operation_or_units")
    need, qty = r["additional_units_needed"], order.get("quantity")
    if not all(type(x) is int and 0 <= x <= 10**12 for x in (need, qty)) or qty == 0:
        return skip("unsupported_quantities")
    return {**base, "status": "documented_quantity_checked", "reason": None,
            "source": {"ref": r["source_ref"], "sha256": expected_sha256,
                       "declared_author_role": r["declared_author_role"],
                       "book_id": r["book_id"], "period_id": period_id, "as_of": as_of},
            "documented_quantity_fit": {"proposed_units": qty, "documented_additional_units": need,
                "difference_units": qty - need, "unit": r["unit"],
                "relation": "exceeds_document" if qty > need else "meets_document" if qty == need else "below_document"}}


def review_scope_and_need(mandate, order, agent_stated_intent, *, period_id=None, as_of=None,
                          need_record=None, expected_need_sha256=None, **scope_options):
    """Return the unchanged native agent-intent advice and a separate, finite quantity check.

    The caller selects the book/period/cut and supplies an independently enrolled digest
    for the documented *additional* units needed at that cut. Hash agreement identifies
    exact bytes, not a signer, complete/correct economic state, or permission to act.
    No need record (or its contents) is sent to the model. No record is fetched.
    """
    return {"schema": "og.scope-and-documented-need/v1",
            "agent_intent_advice": scope_check(mandate, order, agent_stated_intent, **scope_options),
            "documented_need": _read_need(order, period_id, as_of, need_record, expected_need_sha256)}
