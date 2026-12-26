import pytest

from rules import available_pieces, line_total, order_status, to_pieces


def test_cases_and_pieces():
    assert to_pieces(5, "case", 40) == 200
    assert to_pieces(5, "piece", 40) == 5


@pytest.mark.parametrize("qty, unit", [(0, "case"), (-1, "piece"), (1, "box")])
def test_bad_quantity_or_unit(qty, unit):
    with pytest.raises(ValueError):
        to_pieces(qty, unit, 12)


def test_customer_discount():
    assert line_total(200, 9000, 40, 5) == 1_710_000


def test_scheme_at_10_cases():
    assert line_total(120, 14000, 12, 5) == 1_564_080


def test_no_scheme_below_10_cases():
    assert line_total(108, 14000, 12, 5) == 1_436_400


@pytest.mark.parametrize("requested, stock, expected",
                         [(120, 96, 96), (50, 96, 50), (24, 0, 0)])
def test_stock(requested, stock, expected):
    assert available_pieces(requested, stock) == expected


@pytest.mark.parametrize("total, outstanding, limit, days, status", [
    (400_000, 4_600_000, 5_000_000, 30, "Confirmed"),       # exactly at limit
    (400_001, 4_600_000, 5_000_000, 30, "Needs approval"),  # 1 paisa over
    (100, 0, 5_000_000, 45, "Confirmed"),                   # 45 days is allowed
    (100, 0, 5_000_000, 46, "On hold"),
    (9_000_000, 0, 5_000_000, 52, "On hold"),               # hold beats approval
])
def test_order_status(total, outstanding, limit, days, status):
    assert order_status(total, outstanding, limit, days)[0] == status
