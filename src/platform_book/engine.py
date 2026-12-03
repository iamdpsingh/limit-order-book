import os

from .common import integer, obj, precision
from .core import config, levels, order
from .store import Store

INITIAL = {"config": None, "orders": {}, "sequence": 0}


def transition(state, c):
    action = c["action"]
    if action == "configure":
        value = config(c["config"])
        if state["config"] is not None and state["config"] != value:
            raise ValueError("Immutable book configuration")
        state["config"] = value
        return {"config": value}
    if state["config"] is None:
        raise ValueError("Configure book first")
    orders = state["orders"]
    if action == "new":
        value = order(c["order"], state["sequence"] + 1)
        if (
            value["type"] != "limit"
            or value["tif"] != "GTC"
            or value["order_id"] in orders
            or len(orders) >= 10000
        ):
            raise ValueError("Unique resting GTC limit order required")
        state["sequence"] += 1
        orders[value["order_id"]] = value
    elif action in {"reduce", "cancel"}:
        value = orders[c["order_id"]]
        if value["remaining_lots"] <= 0:
            raise ValueError("Order is no longer open")
        quantity = (
            0
            if action == "cancel"
            else integer(c["remaining_lots"], 1, value["remaining_lots"] - 1)
        )
        value["remaining_lots"] = quantity
        value["status"] = "cancelled" if quantity == 0 else "open"
    else:
        raise ValueError("Unknown book action")
    return {"order": value, "levels": levels(orders)}


@precision
def analyze(request):
    obj(
        request,
        ["action"],
        ["id", "expected_revision", "config", "order", "order_id", "remaining_lots"],
    )
    store = Store(os.environ.get("BOOK_ROOT", ".local/book"), 42, INITIAL)
    if request["action"] == "snapshot":
        snap = store.snapshot()
        return {**snap, "contract": "book-state-v1", "levels": levels(snap["state"]["orders"])}
    return store.apply(request, transition)
