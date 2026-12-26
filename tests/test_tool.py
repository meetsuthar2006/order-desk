import pytest

from seed import seed
from tools import Session, query, run_tool


@pytest.fixture
def db(tmp_path):
    path = tmp_path / "test.db"   # a throwaway database for each test
    seed(path)
    return path


def chat(db, customer, message):
    s = Session(customer, db)
    s.add_message(message)
    return s


def add(s, sku, qty, unit="case"):
    return run_tool(s, "set_item", {"sku": sku, "qty": qty, "unit": unit})


def confirm(s, word="Confirm"):
    s.add_message(word)
    return run_tool(s, "confirm_order", {})


def test_order_is_saved_only_once(db):
    s = chat(db, "C01", "2 case GlowWash 5 kg")
    add(s, "S04", 2)
    run_tool(s, "show_draft", {})
    first, second = confirm(s), confirm(s)
    assert first["total_paise"] == 395_200
    assert second["order_id"] == first["order_id"]
    assert query(s, "SELECT COUNT(*) FROM orders")[0][0] == 1
    assert query(s, "SELECT stock_pieces FROM products WHERE sku='S04'")[0][0] == 52


def test_cannot_confirm_without_seeing_draft(db):
    s = chat(db, "C01", "2 case GlowWash 5 kg")
    add(s, "S04", 2)
    assert confirm(s)["ok"] is False


def test_does_not_guess_size(db):
    s = chat(db, "C01", "Bhai 4 peti chai bhej do")
    assert len(run_tool(s, "find_product", {"text": "chai"})["matches"]) == 2
    assert add(s, "S01", 4)["ok"] is False
    s.add_message("250 wali")
    assert add(s, "S01", 4)["ok"] is True


def test_not_enough_stock(db):
    s = chat(db, "C01", "Send 10 case GlowWash 1 kg")
    assert add(s, "S03", 10)["available_pieces"] == 96


@pytest.mark.parametrize("customer, message, sku, qty, status", [
    ("C02", "2 case PureDrop oil 5 L", "S08", 2, "Needs approval"),
    ("C03", "3 case Crispo 100 g", "S05", 3, "On hold"),
])
def test_waiting_orders_keep_stock(db, customer, message, sku, qty, status):
    s = chat(db, customer, message)
    before = query(s, "SELECT stock_pieces FROM products WHERE sku=?", (sku,))[0][0]
    add(s, sku, qty)
    run_tool(s, "show_draft", {})
    assert confirm(s)["status"] == status
    assert query(s, "SELECT stock_pieces FROM products WHERE sku=?",
                 (sku,))[0][0] == before
