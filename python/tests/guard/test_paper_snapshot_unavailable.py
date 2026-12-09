"""Pure fake snapshots: no network, receiver calls other than snapshot, or ledger mutations."""
import copy
import socket
import pytest
from orderguard_guard.broker import ReceiverPaperBroker, SnapshotUnavailable
from orderguard_guard.receiver_client import ReceiverError


class Snap:
    def __init__(self, value):
        self.value=value; self.reads=0
    def snapshot(self):
        self.reads+=1
        if isinstance(self.value, Exception):raise self.value
        return copy.deepcopy(self.value)


def snap(*rows):return {"ledgerIntegrity": True, "orders": list(rows)}
def fill(**kw):return {"orderId":"f1","symbol":"SYN","side":"buy","quantity":7,"status":"filled","fillPrice":10.0,**kw}


@pytest.fixture(autouse=True)
def no_network(monkeypatch):
    attempts=[]
    def deny(*a,**k):
        attempts.append(1);raise AssertionError("network forbidden")
    monkeypatch.setattr(socket.socket,"connect",deny);monkeypatch.setattr(socket.socket,"connect_ex",deny)
    monkeypatch.setattr(socket,"getaddrinfo",deny)
    yield
    assert not attempts


@pytest.mark.parametrize("value, reason", [
    (ReceiverError("offline test"),"receiver_read_failed"),({},"missing_order_list"),
    ({"ledgerIntegrity":True,"orders":None},"missing_order_list"),
    ({"orders":[]},"ledger_integrity_unconfirmed"),({"ledgerIntegrity":False,"orders":[]},"ledger_integrity_unconfirmed"),
    (snap({"orderId":"x","symbol":"SYN","quantity":7,"side":"buy","fillPrice":10}),"unrepresented_order_status"),
    (snap(fill(status="unknown")),"unrepresented_order_status"),
    (snap(fill(),fill(orderId="x",status="partially_filled")),"unrepresented_order_status"),
    (snap(fill(side="unexpected")),"malformed_fill_quantity_or_side"),
    (snap(fill(quantity=True)),"malformed_fill_quantity_or_side"),(snap(fill(quantity="7")),"malformed_fill_quantity_or_side"),
    (snap(fill(quantity=2.5)),"malformed_fill_quantity_or_side"),(snap(fill(symbol="")),"malformed_fill_quantity_or_side"),
    (snap(fill(),fill()),"missing_or_duplicate_order_identity"),(snap(fill(status="cancelled")),"conflicting_order_status"),
    (snap(fill(status="cancelled",fillPrice=None,filledQuantity=3)),"unsupported_execution_schema"),
])
def test_bad_snapshot_never_exposes_a_scalar_or_partial_positions(value, reason):
    r=Snap(value);b=ReceiverPaperBroker(r,1000)
    for read in (b.positions,b.cash):
        with pytest.raises(SnapshotUnavailable) as x:read()
        assert x.value.code==reason
    assert r.reads==2


def test_confirmed_empty_versus_real_paper_fills_and_nonfill_controls():
    b=ReceiverPaperBroker(Snap(snap()),1000)
    assert b.positions()=={} and b.cash()==1000
    b=ReceiverPaperBroker(Snap(snap(fill(),fill(orderId="sell",side="sell",quantity=2,fillPrice=12,notionalUsd=24),
        {"orderId":"h","status":"held","notionalUsd":700}, {"orderId":"d","status":"denied"},
        {"orderId":"c","status":"cancelled"})),1000)
    assert b.positions()=={"SYN":5} and b.cash()==954


@pytest.mark.parametrize("valuation",[{"limitPrice":10},{"trustedPrice":10},{"notionalUsd":False},{"notionalUsd":0},
                                     {"fillPrice":float("nan")},{"fillPrice":10,"notionalUsd":69.99},
                                     {"notionalUsd":float("inf")},{"notionalUsd":70.003}])
def test_incomplete_or_contradictory_cash_value_does_not_erase_known_quantity(valuation):
    row=fill();row.pop("fillPrice");row.update(valuation)
    b=ReceiverPaperBroker(Snap(snap(row)),1000)
    assert b.positions()=={"SYN":7}
    with pytest.raises(SnapshotUnavailable):b.cash()


def test_native_recorded_positive_cent_rounding_and_filled_notional_only():
    b=ReceiverPaperBroker(Snap(snap(fill(quantity=3,fillPrice=1.05,notionalUsd=3.15))),1000)
    assert b.cash()==996.85
    row=fill(notionalUsd=70);del row["fillPrice"]
    assert ReceiverPaperBroker(Snap(snap(row)),1000).cash()==930
