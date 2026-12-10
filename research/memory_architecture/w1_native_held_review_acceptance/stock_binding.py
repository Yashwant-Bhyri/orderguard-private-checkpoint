"""Adapt trusted local stock review stdout to a non-authoritative Memory binding.

This is a parser, not a stock runner, cryptographic verifier, or native gate.
The caller must independently pin the identity and prove capture provenance.
"""

import re

from accept import decode, sha

MAX_REPORT_BYTES = 8192
MAX_SAFE_INTEGER = 2**53 - 1
TOKEN = re.compile(r"[A-Za-z0-9._:-]{1,128}")
OPAQUE = re.compile(r"[a-f0-9]{32}")
HEX = re.compile(r"[a-f0-9]{64}")
# 64-byte Ed25519 signatures encode to 86 base64url characters with no padding.
SIGNATURE = re.compile(r"[A-Za-z0-9_-]{85}[AQgw]")


def _matches(pattern, value):
    return type(value) is str and pattern.fullmatch(value) is not None


def _shape(value, *names):
    return type(value) is dict and value.keys() == set(names)


def _event(value):
    return (
        _shape(value, "seq", "hash")
        and type(value["seq"]) is int
        and 1 <= value["seq"] <= MAX_SAFE_INTEGER
        and _matches(HEX, value["hash"])
    )


def _identity(value):
    """Use the stock identity's full shape, not only tenant/book/order labels."""
    if not _shape(
        value, "scope", "reviewId", "orderId", "clientOrderId", "actionHash",
        "heldEvent", "exactNativeHead",
    ):
        return False
    scope = value["scope"]
    if not _shape(
        scope, "tenantId", "bookId", "ledgerId", "parentId", "mandateId", "sourceKeySha256",
    ):
        return False
    held = value["heldEvent"]
    head = value["exactNativeHead"]
    return (
        all(_matches(TOKEN, scope[k]) for k in ("tenantId", "bookId", "parentId", "mandateId"))
        and _matches(OPAQUE, scope["ledgerId"])
        and _matches(HEX, scope["sourceKeySha256"])
        and _matches(OPAQUE, value["reviewId"])
        and all(_matches(TOKEN, value[k]) for k in ("orderId", "clientOrderId"))
        and _matches(HEX, value["actionHash"])
        and _event(held) and _event(head)
        and (held["seq"] < head["seq"] or held == head)
    )


def _withheld(reason):
    return {
        "status": "STOCK_BINDING_WITHHELD",
        "reason": reason,
        "binding": None,
        "authorizes_action": False,
    }


def adapt_stock_read(*, stdout, exit_code, stdout_sha256, expected_identity):
    """Check exact raw capture + full independent identity; return no proof on refusal.

    `stdout_sha256` must come from the trusted observer of the pinned stock
    invocation, not from a declaration inside stdout. `expected_identity`
    comes from separate trusted enrollment and independent raw-ledger
    observation, not this lookup. A matching digest alone proves no provenance.
    """
    if not _identity(expected_identity) or not _matches(HEX, stdout_sha256):
        return _withheld("INDEPENDENT_STOCK_PINS_REQUIRED")
    if type(stdout) is not bytes or not 0 < len(stdout) <= MAX_REPORT_BYTES:
        return _withheld("STOCK_CAPTURE_UNAVAILABLE")
    if sha(stdout) != stdout_sha256:
        return _withheld("STOCK_CAPTURE_PIN_MISMATCH")
    if type(exit_code) is not int or exit_code not in (0, 1, 2):
        return _withheld("STOCK_PROCESS_STATUS_UNVERIFIED")
    try:
        report = decode(stdout.decode("utf-8"))
    except (ValueError, RecursionError):
        return _withheld("STOCK_REPORT_MALFORMED")
    if (
        exit_code in (1, 2)
        and _shape(report, "status", "identity", "actionAuthority")
        and report["status"] == "unavailable"
        and report["identity"] is None and report["actionAuthority"] is False
    ):
        return _withheld("STOCK_READ_UNAVAILABLE")
    if (
        exit_code != 0
        or not _shape(report, "status", "identity", "signature", "actionAuthority")
        or report["status"] != "verified_historical_hold"
        or report["actionAuthority"] is not False
        or not _identity(report["identity"])
        or not _matches(SIGNATURE, report["signature"])
    ):
        return _withheld("STOCK_REPORT_NOT_VERIFIED_HISTORICAL_HOLD")

    identity = report["identity"]
    if identity["scope"] != expected_identity["scope"]:
        return _withheld("STOCK_SCOPE_PIN_MISMATCH")
    if identity["reviewId"] != expected_identity["reviewId"]:
        return _withheld("STOCK_REVIEW_PIN_MISMATCH")
    if identity["exactNativeHead"] != expected_identity["exactNativeHead"]:
        return _withheld("STOCK_EXACT_HEAD_PIN_MISMATCH")
    if identity != expected_identity:
        return _withheld("STOCK_HELD_ACTION_PIN_MISMATCH")

    scope = identity["scope"]
    event = identity["heldEvent"]
    return {
        "status": "STOCK_HISTORICAL_BINDING_MATCH",
        "source_capture_sha256": stdout_sha256,
        "binding": {
            "identity": {
                "tenant": scope["tenantId"],
                "book": scope["bookId"],
                "ledger_generation": scope["ledgerId"],
                "review_id": identity["reviewId"],
                "order_id": identity["orderId"],
                "client_order_id": identity["clientOrderId"],
                "action_sha256": identity["actionHash"],
                "held_seq": event["seq"],
                "held_hash": event["hash"],
            },
            "stock_enrollment": {
                "parent_id": scope["parentId"],
                "mandate_id": scope["mandateId"],
                "source_key_sha256": scope["sourceKeySha256"],
            },
            "exact_native_head": identity["exactNativeHead"],
        },
        "proves_current_hold_or_economics": False,
        "authorizes_action": False,
    }
