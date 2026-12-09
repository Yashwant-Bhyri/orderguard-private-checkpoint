"""Brokers and the order router.

No real-money broker adapter is shipped. `ReceiverPaperBroker` talks to the L8 bridge, whose SQLite ledger is the only
path to any effect; `SimBroker` is in-memory for tests. A real broker must be added behind the same `Broker` Protocol and
must still be reached through L8 (the receiver stays the final authority); nothing here bypasses it.

`OrderRouter` is the single entry point: gate decision -> broker. It submits only when the gate said `allow`, and it is
idempotent on the order's idempotency key (a repeat returns the first result and never reaches the broker again).
"""
from __future__ import annotations

import hashlib
import json
import math
import sys
import threading
from dataclasses import dataclass, field, replace
from typing import Protocol, runtime_checkable

from .receiver_client import Receiver, ReceiverError


@dataclass(frozen=True)
class Fill:
    order_id: str
    symbol: str
    side: str
    quantity: int
    price: float
    idempotency_key: str
    replay: bool = False


@dataclass(frozen=True)
class Reject:
    reason: str
    idempotency_key: str
    held: bool = False          # true: not refused, waiting for human approval
    replay: bool = False
    transient: bool = False     # true: nothing final happened (receiver down, slow or racing); the same key may be retried and is NOT remembered


@dataclass(frozen=True)
class OutcomeUnconfirmed:
    """No usable receipt after handoff. This is neither a rejection nor a retryable event.

    idempotency_key is the original to reconcile, even when a matching alias is blocked.
    The fingerprint binds local command data only; it does not authenticate a venue or prove intent.
    """
    reason: str
    idempotency_key: str
    request_fingerprint: str
    replay: bool = False


Result = Fill | Reject | OutcomeUnconfirmed


@runtime_checkable
class Broker(Protocol):
    def submit(self, order: dict, idempotency_key: str) -> Result: ...
    def cancel(self, order_id: str) -> bool: ...
    def positions(self) -> dict[str, int]: ...
    def cash(self) -> float: ...


def _fingerprint(order: dict) -> str:
    return hashlib.sha256(json.dumps(order, sort_keys=True, default=str).encode()).hexdigest()


# Receiver denials that say "not now", not "never": the order was not recorded and the same key may be tried again.
TRANSIENT_REASONS = frozenset({"anchor_unavailable", "mandate_changed"})


def _valid(order: dict) -> str | None:
    if not isinstance(order, dict):
        return "the order must be a mapping with symbol, side, quantity and limit_price"
    if order.get("side") not in ("buy", "sell"):
        return "side must be buy or sell"
    q = order.get("quantity")
    if not isinstance(q, int) or isinstance(q, bool) or q <= 0:
        return "quantity must be a positive integer"
    p = order.get("limit_price", order.get("limitPrice"))
    if not isinstance(p, (int, float)) or isinstance(p, bool) or p <= 0 or p > sys.float_info.max or not math.isfinite(p):
        return "limit price must be a positive, finite number"
    if not isinstance(order.get("symbol"), str) or not order["symbol"].strip():
        return "symbol is required"
    return None


class SimBroker:
    """In-memory broker for tests. Fills at the order's limit price; refuses to oversell or overspend."""

    def __init__(self, cash: float = 100_000.0):
        self._cash = float(cash)
        self._pos: dict[str, int] = {}
        self._fills: dict[str, Fill] = {}
        self._seen: dict[str, str] = {}
        self._lock = threading.Lock()
        self._n = 0

    def submit(self, order: dict, idempotency_key: str) -> Result:
        with self._lock:
            fp = _fingerprint(order)
            if idempotency_key in self._seen:
                if self._seen[idempotency_key] != fp:
                    return Reject("idempotency key reused with a different order", idempotency_key)
                f = self._fills.get(idempotency_key)
                return Fill(**{**f.__dict__, "replay": True}) if f else Reject("duplicate of a rejected order", idempotency_key, replay=True)
            bad = _valid(order)
            if bad:
                return Reject(bad, idempotency_key)
            self._seen[idempotency_key] = fp
            price = float(order.get("limit_price", order.get("limitPrice")))
            qty, sym, side = order["quantity"], order["symbol"], order["side"]
            if side == "buy" and price * qty > self._cash:
                return Reject("insufficient cash", idempotency_key)
            if side == "sell" and self._pos.get(sym, 0) < qty:
                return Reject("insufficient position", idempotency_key)
            self._n += 1
            self._cash += -price * qty if side == "buy" else price * qty
            self._pos[sym] = self._pos.get(sym, 0) + (qty if side == "buy" else -qty)
            fill = Fill(f"S-{self._n:05d}", sym, side, qty, price, idempotency_key)
            self._fills[idempotency_key] = fill
            return fill

    def cancel(self, order_id: str) -> bool:
        return False            # every simulated order fills immediately

    def positions(self) -> dict[str, int]:
        return {k: v for k, v in self._pos.items() if v}

    def cash(self) -> float:
        return self._cash


class SnapshotUnavailable(RuntimeError):
    """A complete native paper read for the requested balance/holdings cannot be established.

    No value or partial portfolio accompanies this error. Callers must not convert it to zero.
    """
    def __init__(self, code: str):
        self.code = code
        super().__init__(f"Paper snapshot unavailable ({code}); no complete value was established.")


def _valid_paper_amount(value: object) -> bool:
    return type(value) in (int, float) and 0 < value <= 2**53 - 1 and math.isfinite(value)


def _paper_fill_cents(row: dict) -> int:
    # Only a recorded fill notional or actual fill price, never an order limit or quote.
    declared, px = row.get("notionalUsd"), row.get("fillPrice")
    if declared is None and px is None:
        raise SnapshotUnavailable("missing_execution_value")
    if ("notionalUsd" in row and not _valid_paper_amount(declared)
            or "fillPrice" in row and not _valid_paper_amount(px)):
        raise SnapshotUnavailable("invalid_execution_value")
    calculated = None
    if px is not None:
        scaled = row["quantity"] * px * 100
        if not _valid_paper_amount(scaled):
            raise SnapshotUnavailable("invalid_execution_value")
        # The native owner rounds positive notional to whole cents via JS Math.round.
        whole = math.floor(scaled)
        calculated = whole + (scaled - whole >= 0.5)
    if declared is not None:
        from decimal import Decimal
        cents = Decimal(str(declared)) * 100
        if cents != cents.to_integral_value() or cents > 2**53 - 1:
            raise SnapshotUnavailable("invalid_recorded_cents")
        amount = int(cents)
        if calculated is not None and calculated != amount:
            raise SnapshotUnavailable("inconsistent_execution_value")
    else:
        amount = calculated
    if amount is None or amount <= 0:
        raise SnapshotUnavailable("invalid_execution_value")
    return amount


class ReceiverPaperBroker:
    """Paper broker with a single-attempt receiver interface; unresolved outcomes require reconciliation.

    Same-instance protection covers concurrent repeats and new IDs with identical material fields.
    It is not a durable journal, receipt lookup or semantic detector for modified/rephrased intents.
    Third-party receivers must explicitly implement propose_once; a legacy propose may retry internally.
    """

    def __init__(self, receiver: Receiver, starting_cash: float = 100_000.0):
        self.receiver = receiver
        self._start = float(starting_cash)

        # Process-local only. A second instance/process or crash requires a durable owner.
        self._changed = threading.Condition()
        self._inflight_keys: set[str] = set()
        self._inflight_shapes: set[str] = set()
        self._uncertain: dict[str, OutcomeUnconfirmed] = {}
        self._uncertain_by_shape: dict[str, str] = {}

    def submit(self, order: dict, idempotency_key: str) -> Result:
        if not isinstance(idempotency_key, str) or not idempotency_key.strip():
            return Reject("No stable client order id; this attempt was not sent.", "")
        bad = _valid(order)
        if bad:
            return Reject(f"{bad}; this attempt was not sent.", idempotency_key)
        sym, side, qty = order["symbol"], order["side"], order["quantity"]
        price = float(order.get("limit_price", order.get("limitPrice")))
        fp = _fingerprint({"symbol": sym.strip().upper(), "side": side, "quantity": qty, "limit_price": price})
        submit_once = getattr(self.receiver, "propose_once", None)
        if not callable(submit_once):
            return Reject("Receiver has no single-attempt proposal interface; this attempt was not sent.", idempotency_key)
        with self._changed:
            while idempotency_key in self._inflight_keys or fp in self._inflight_shapes:
                self._changed.wait()
            prior = self._uncertain.get(idempotency_key)
            if prior is not None:
                if fp != prior.request_fingerprint:
                    return Reject("Changed request not sent: the original key is unresolved; reconcile the original.", idempotency_key)
                return replace(prior, replay=True)
            original = self._uncertain_by_shape.get(fp)
            if original is not None:
                return replace(self._uncertain[original], reason="Matching request already unconfirmed. No new request dispatched; reconcile the original key.", replay=True)
            self._inflight_keys.add(idempotency_key)
            self._inflight_shapes.add(fp)
        try:
            try:
                r = submit_once(sym, side, qty, price, client_order_id=idempotency_key)
                if not isinstance(r, dict) or r.get("decision") not in ("filled", "held", "denied"):
                    raise ValueError("missing confirmed outcome")
                replay = r.get("replay", False)
                if not isinstance(replay, bool):
                    raise ValueError("invalid replay assertion")
                if r["decision"] == "filled":
                    if not isinstance(r.get("orderId"), str) or not r["orderId"].strip():
                        raise ValueError("fill missing order identity")
                    px = r.get("trustedPrice", price)
                    if isinstance(px, bool) or not isinstance(px, (int, float)) or not math.isfinite(px) or px <= 0:
                        raise ValueError("invalid fill price")
                    return Fill(r["orderId"], sym, side, qty, float(px), idempotency_key, replay=replay)
                reason = str(r.get("reason") or r["decision"])
                return Reject(reason, idempotency_key, held=r["decision"]=="held", replay=replay,
                              transient=r["decision"]=="denied" and reason in TRANSIENT_REASONS)
            except Exception:
                # Even a false/default ReceiverError.outcome_unknown or a malformed reply is not
                # positive pre-dispatch evidence. Do not return transport text, release or retry.
                result = OutcomeUnconfirmed("Order outcome unconfirmed. Reconcile the original client order id; do not resubmit.",
                                            idempotency_key, fp)
                with self._changed:
                    self._uncertain[idempotency_key] = result
                    self._uncertain_by_shape[fp] = idempotency_key
                return result
        finally:
            with self._changed:
                self._inflight_keys.remove(idempotency_key)
                self._inflight_shapes.remove(fp)
                self._changed.notify_all()

    def cancel(self, order_id: str) -> bool:
        return False            # the bridge has no per-order cancel; `Receiver.revoke()` ends the whole mandate

    def _filled(self) -> list[dict]:
        """All explicitly filled rows in one integrity-positive native snapshot, or a typed gap.

        This is local paper state, not venue evidence, settlement, authority or proof of latest.
        A partial or unknown order prevents a whole-book scalar; don't drop it silently.
        """
        try:
            snapshot = self.receiver.snapshot()
        except Exception:
            raise SnapshotUnavailable("receiver_read_failed") from None
        if not isinstance(snapshot, dict) or not isinstance(snapshot.get("orders"), list):
            raise SnapshotUnavailable("missing_order_list")
        if snapshot.get("ledgerIntegrity") is not True:
            raise SnapshotUnavailable("ledger_integrity_unconfirmed")
        filled, seen = [], set()
        for row in snapshot["orders"]:
            if not isinstance(row, dict):
                raise SnapshotUnavailable("malformed_order_row")
            status = row.get("status")
            if status not in ("filled", "held", "cancelled", "denied", "rejected"):
                raise SnapshotUnavailable("unrepresented_order_status")
            oid = row.get("orderId")
            if not isinstance(oid, str) or not oid.strip() or oid in seen:
                raise SnapshotUnavailable("missing_or_duplicate_order_identity")
            seen.add(oid)
            # This legacy receiver models all-or-none fills; never reinterpret a richer
            # adapter's execution/correction quantities as a complete fill or an empty cancel.
            native_fields = {"orderId", "clientOrderId", "symbol", "side", "quantity", "limitPrice",
                             "trustedPrice", "notionalUsd", "status", "fillPrice", "seq", "reason"}
            if not set(row) <= native_fields:
                raise SnapshotUnavailable("unsupported_execution_schema")
            if status != "filled":
                if row.get("fillPrice") is not None:
                    raise SnapshotUnavailable("conflicting_order_status")
                continue
            sym, qty = row.get("symbol"), row.get("quantity")
            if (not isinstance(sym, str) or not sym.strip() or sym != sym.strip()
                    or row.get("side") not in ("buy", "sell") or type(qty) is not int or not 0 < qty <= 2**53-1):
                raise SnapshotUnavailable("malformed_fill_quantity_or_side")
            filled.append(row)
        return filled

    def positions(self) -> dict[str, int]:
        """Native paper net filled quantities or SnapshotUnavailable; never a partial dictionary."""
        pos: dict[str, int] = {}
        for row in self._filled():
            sym = row["symbol"]; qty = row["quantity"]
            pos[sym] = pos.get(sym, 0) + (qty if row["side"] == "buy" else -qty)
        return {sym: qty for sym, qty in pos.items() if qty}

    def cash(self) -> float:
        """Starting paper cash adjusted for verified local fills; not available buying power.

        Holds, fees and venue settlements are not modelled. Raises SnapshotUnavailable for an
        unreadable snapshot or if the complete local fill principal cannot be reconstructed.
        """
        if not math.isfinite(self._start):
            raise SnapshotUnavailable("invalid_starting_cash")
        delta_cents = 0
        for row in self._filled():
            n = _paper_fill_cents(row)
            delta_cents += -n if row["side"] == "buy" else n
        from decimal import Decimal
        total = Decimal(str(self._start)) + Decimal(delta_cents) / 100
        if abs(total) * 100 > 2**53 - 1 or Decimal(str(float(total))) != total:
            raise SnapshotUnavailable("cash_not_representable")
        return float(total)


@dataclass
class OrderRouter:
    """gate decision -> broker. Refuses anything that is not an explicit `allow`; idempotent per key."""
    broker: Broker
    _results: dict = field(default_factory=dict)
    _lock: threading.Lock = field(default_factory=threading.Lock)       # guards the two dicts only; never held across a broker call
    _key_locks: dict = field(default_factory=dict)

    def route(self, order: dict, decision: dict, idempotency_key: str) -> Result:
        if not idempotency_key or not isinstance(idempotency_key, str):
            return Reject("an idempotency key is required", "")
        if not isinstance(order, dict):
            return Reject("the order must be a mapping with symbol, side, quantity and limit_price", idempotency_key)
        fp = _fingerprint(order)
        with self._lock:
            key_lock = self._key_locks.setdefault(idempotency_key, threading.Lock())
        # One key is serialised (a duplicate waits for the first and gets its result); different keys do not block each other,
        # so a slow receiver delays only the order that is waiting on it.
        with key_lock:
            with self._lock:
                prior = self._results.get(idempotency_key)
            if prior is not None:
                if prior[0] != fp:
                    return Reject("changed attempt not sent; original key remains unconfirmed" if isinstance(prior[1], OutcomeUnconfirmed) else "idempotency key reused with a different order", idempotency_key)
                r = prior[1]
                return type(r)(**{**r.__dict__, "replay": True})
            if not isinstance(decision, dict) or decision.get("decision") != "allow":
                d = decision.get("decision") if isinstance(decision, dict) else None
                reasons = decision.get("reasons") if isinstance(decision, dict) else None
                why = " ".join(map(str, reasons)) if reasons else f"gate decision was {d!r}, not allow"
                return Reject(f"not sent to the broker: {why}", idempotency_key, held=(d == "hold"))
            result = self.broker.submit(order, idempotency_key)
            # Remember unconfirmed results. A typed, explicit retryable denial is different from a lost receipt.
            if not getattr(result, "transient", False):
                with self._lock:
                    self._results[idempotency_key] = (fp, result)
            return result
