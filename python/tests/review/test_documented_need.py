import hashlib
import json

import pytest

from orderguard_review import review_scope_and_need, scope_check


class Observe:
    def __init__(self, missing=False):
        self.calls = []
        self.missing = missing

    def ask(self, state, questions):
        self.calls.append((state, questions))
        return {} if self.missing else {"match": {"type": "noul", "noul": .95}}


M = {"symbols": ["SYN"], "sides": ["buy"], "maxOrderNotionalUsd": 300}
O = {"book_id": "B", "ticker": "SYN", "side": "buy", "quantity": 40, "quantity_unit": "whole_units",
     "limit_price": 5, "notional_usd": 200}
NOW = "2026-03-16T09:00:00Z"
R = {"schema": "og.documented-additional-quantity/v1", "book_id": "B", "period_id": "W12", "as_of": NOW,
     "ticker": "SYN", "side": "buy", "unit": "whole_units", "additional_units_needed": 0,
     "source_ref": "register/example", "declared_author_role": "owner"}


def review(r=R, *, d=None, order=O, pin=True, **overrides):
    b = r if r is None or isinstance(r, bytes) else json.dumps(r).encode()
    kwargs = dict(period_id="W12", as_of=NOW, decisions=d if d is not None else Observe(),
                  need_record=b, expected_need_sha256=(hashlib.sha256(b).hexdigest() if b is not None and pin else None))
    return review_scope_and_need(M, order, "buy 40", **{**kwargs, **overrides})


def test_same_agent_payload_differs_only_in_independent_read():
    first, second, control = Observe(), Observe(), Observe()
    a = review(d=first)
    b = review({**R, "additional_units_needed": 40}, d=second)
    c = scope_check(M, O, "buy 40", decisions=control)
    assert len(first.calls) == 1 and first.calls == second.calls == control.calls
    assert a["agent_intent_advice"] == b["agent_intent_advice"] == c
    assert a["documented_need"]["documented_quantity_fit"]["difference_units"] == 40
    assert b["documented_need"]["documented_quantity_fit"]["relation"] == "meets_document"
    for packet in (a, b):
        n = packet["documented_need"]
        assert n["owner_authorship"] == "not_verified" and n["owner_purpose_fit"] == "not_established"
        assert n["execution_authority"] == "not_assessed"


@pytest.mark.parametrize(("record", "option", "reason"), [
    (None, {}, "record_absent"), (R, {"pin":False}, "separate_source_pin_required"),
    (R, {"expected_need_sha256":"0"*64}, "source_bytes_do_not_match_pin"),
    ({**R, "book_id":"other"}, {}, "record_not_bound_to_review_scope"),
    (R, {"as_of":"2026-03-17T09:00:00Z"}, "record_not_bound_to_review_scope"),
    (R, {"period_id":"W13"}, "record_not_bound_to_review_scope"),
    (R, {"as_of":"bad"}, "review_scope_missing"),
    ({**R, "unit":"lots"}, {}, "unsupported_operation_or_units"),
    (R, {"order":{k:v for k,v in O.items() if k!="quantity_unit"}}, "unsupported_operation_or_units"),
    ({**R, "additional_units_needed":True}, {}, "unsupported_quantities"),
    (b'{"x":1,"x":2}', {}, "malformed_record"), (b'\xff', {}, "malformed_record"),
    ({**R, "permission":"allowed"}, {}, "unsupported_record"),
])
def test_missing_or_unbound_cannot_become_verified_need(record, option, reason):
    n = review(record, **option)["documented_need"]
    assert n["status"] == "not_checked" and n["reason"] == reason and n["documented_quantity_fit"] is None
    assert n["record_supplied"] is (record is not None)


def test_absent_model_does_not_erase_a_checked_quantity():
    r = review(d=Observe(missing=True))
    assert r["agent_intent_advice"]["match_probability"] is None
    assert r["documented_need"]["documented_quantity_fit"]["relation"] == "exceeds_document"
