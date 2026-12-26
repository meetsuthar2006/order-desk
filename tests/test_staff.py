import pytest

from seed import seed
from staff import decide, waiting_orders
from tools import Session, query, run_tool


@pytest.fixture
def waiting(tmp_path):
    """A database with one Patel Kirana order waiting for approval."""
    path = tmp_path / "test.db"
    seed(path)
    s = Session("C02", path)
    s.add_message("2 case PureDrop oil 5 L")
    run_tool(s, "set_item", {"sku": "S08", "qty": 2, "unit": "case"})
    run_tool(s, "show_draft", {})
    s.add_message("confirm")
    run_tool(s, "confirm_order", {})
    return s


def stock(s):
    return query(s, "SELECT stock_pieces FROM products WHERE sku='S08'")[0][0]


def test_approve_reduces_stock_once(waiting):
    order_id = waiting_orders(waiting.db_path)[0]["id"]
    assert decide(order_id, True, waiting.db_path)[0] is True
    assert decide(order_id, True, waiting.db_path)[0] is False
    assert stock(waiting) == 32


def test_reject_keeps_stock(waiting):
    order_id = waiting_orders(waiting.db_path)[0]["id"]
    assert decide(order_id, False, waiting.db_path)[0] is True
    assert stock(waiting) == 40


def test_stock_is_checked_again(waiting):
    from db import get_connection
    conn = get_connection(waiting.db_path)
    with conn:
        conn.execute("UPDATE products SET stock_pieces = 4 WHERE sku='S08'")
    conn.close()
    order_id = waiting_orders(waiting.db_path)[0]["id"]
    assert decide(order_id, True, waiting.db_path)[0] is False
    assert stock(waiting) == 4
