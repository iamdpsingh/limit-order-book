import copy

import pytest

from platform_book.engine import analyze


def new(i, side="buy", price=99, qty=5):
    return {
        "id": "new" + i,
        "action": "new",
        "order": {
            "order_id": i,
            "owner": "owner" + i,
            "side": side,
            "price_ticks": price,
            "quantity_lots": qty,
        },
    }


def test_levels_reductions_priority_replay_and_restart(example):
    analyze(example)
    one = new("a")
    r = analyze(one)
    assert r["result"]["levels"]["bids"] == [{"price_ticks": 99, "quantity_lots": 5}]
    analyze(new("b"))
    analyze(new("c", "sell", 101, 3))
    assert analyze({"action": "snapshot"})["levels"]["bids"][0]["quantity_lots"] == 10
    priority = analyze({"action": "snapshot"})["state"]["orders"]["a"]["priority"]
    analyze({"id": "reduce", "action": "reduce", "order_id": "a", "remaining_lots": 2})
    assert analyze({"action": "snapshot"})["state"]["orders"]["a"]["priority"] == priority
    assert analyze(one)["duplicate"]
    analyze({"id": "cancel", "action": "cancel", "order_id": "b"})
    assert analyze({"action": "snapshot"})["levels"]["bids"][0]["quantity_lots"] == 2
    with pytest.raises(ValueError):
        analyze({"id": "again", "action": "cancel", "order_id": "b"})
    with pytest.raises(ValueError):
        analyze({**new("a"), "id": "reused-order"})
    bad = copy.deepcopy(example)
    bad["id"] = "different_config"
    bad["config"]["tick_size"] = "2"
    with pytest.raises(ValueError):
        analyze(bad)


def test_configure_and_bad_orders(example):
    with pytest.raises(ValueError):
        analyze(new("x"))
    bad = copy.deepcopy(example)
    bad["config"]["lot_size"] = "0"
    with pytest.raises(ValueError):
        analyze(bad)
    analyze(example)
    for change in [
        {"side": "bad"},
        {"price_ticks": 0},
        {"quantity_lots": True},
        {"type": "market", "price_ticks": None, "tif": "IOC"},
        {"tif": "IOC"},
    ]:
        c = new("bad")
        c["order"].update(change)
        with pytest.raises(ValueError):
            analyze(c)
    analyze(new("a"))
    with pytest.raises(ValueError):
        analyze({"id": "increase", "action": "reduce", "order_id": "a", "remaining_lots": 6})
    with pytest.raises(ValueError):
        analyze({"id": "bad", "action": "bad"})
