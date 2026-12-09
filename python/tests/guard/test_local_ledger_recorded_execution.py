"""Forward-only migration: a simulated fill must be authored, never reconstructed."""
import pytest

from orderguard_guard.broker import Fill, ReceiverPaperBroker, SnapshotUnavailable
from orderguard_guard.receiver_client import LocalLedger


ORIGIN = "local-paper-simulator/full-at-limit.v1"


def test_simulator_records_execution_economics_at_creation_and_sdk_reads_them():
    local = LocalLedger()
    broker = ReceiverPaperBroker(local, starting_cash=1000)
    # Use the public SDK path, then inspect the retained ACK for that exact key.
    fill = broker.submit({"symbol": "SYN", "side": "buy", "quantity": 7, "limit_price": 10}, "sim-1")
    assert isinstance(fill, Fill)
    row, = local.snapshot()["orders"]
    assert row == {"orderId": fill.order_id, "clientOrderId": "sim-1", "symbol": "SYN", "side": "buy",
                   "status": "filled", "quantity": 7, "limitPrice": 10, "fillPrice": 10, "reason": ORIGIN}
    replay = local.propose_once("SYN", "buy", 7, 10, client_order_id="sim-1")
    assert (replay["orderId"], replay["executedUnits"], replay["fillPrice"], replay["executionOrigin"]) == (
        row["orderId"], 7, 10, ORIGIN)
    assert replay["replay"] and not replay["ledgerEffect"]
    assert broker.positions() == {"SYN": 7} and broker.cash() == 930
    # The two public records are detached from the simulator; mutation cannot change a later read.
    row["fillPrice"] = 12
    replay["executedUnits"] = 70
    assert len(local.orders) == 1 and broker.cash() == 930 and broker.positions() == {"SYN": 7}
    conflict = local.propose_once("SYN", "buy", 9, 10, client_order_id="sim-1")
    assert conflict["decision"] == "denied" and not conflict["ledgerEffect"] and len(local.orders) == 1


@pytest.mark.parametrize("add_typed_neighbor", [False, True])
def test_legacy_request_identical_in_size_and_price_is_not_a_fill(add_typed_neighbor):
    legacy = {"orderId": "L-00001", "clientOrderId": "old", "symbol": "SYN", "side": "buy",
              "quantity": 7, "limitPrice": 10}
    local = LocalLedger()
    local.orders.append(dict(legacy))
    broker = ReceiverPaperBroker(local, starting_cash=1000)
    if add_typed_neighbor:
        result = local.propose("SYN", "buy", 7, 10, "new")
        assert result["executionOrigin"] == ORIGIN and result["orderId"] != legacy["orderId"]
    for read in (broker.positions, broker.cash):
        with pytest.raises(SnapshotUnavailable) as err:
            read()
        assert err.value.code == "unrepresented_order_status"
    assert local.snapshot()["orders"][0] == legacy


def test_no_limit_to_fill_read_repair_even_on_current_origin():
    local = LocalLedger()
    local.propose("SYN", "sell", 7, 10, "local-sell")
    broker = ReceiverPaperBroker(local, starting_cash=1000)
    assert broker.cash() == 1070 and broker.positions() == {"SYN": -7}
    del local.orders[0]["fillPrice"]  # synthetic damaged-source control
    assert local.snapshot()["orders"][0]["limitPrice"] == 10 and broker.positions() == {"SYN": -7}
    with pytest.raises(SnapshotUnavailable) as err:
        broker.cash()
    assert err.value.code == "missing_execution_value"


@pytest.mark.parametrize("qty,px", [(True, 10), (0, 10), (7, float("nan")), (7, True)])
def test_invalid_inputs_do_not_author_a_simulated_fill(qty, px):
    local = LocalLedger()
    assert local.propose("SYN", "buy", qty, px, "bad")["decision"] == "denied"
    assert local.snapshot()["orders"] == []
