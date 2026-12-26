"""Business rules. Plain Python: no database and no LLM. All money is in paise."""
from decimal import Decimal, ROUND_HALF_UP

SCHEME_CASES = 10      # this many cases of one product earns the scheme
SCHEME_PCT = 2
OVERDUE_DAYS = 45


def to_pieces(qty, unit, pieces_per_case):
    if qty <= 0:
        raise ValueError("Quantity must be more than 0")
    if unit == "case":
        return qty * pieces_per_case
    if unit == "piece":
        return qty
    raise ValueError("Unit must be 'case' or 'piece'")


def available_pieces(requested, stock):
    """Never accept more than the stock."""
    return min(requested, stock)


def line_total(pieces, price_paise, pieces_per_case, discount_pct):
    amount = Decimal(pieces * price_paise) * (100 - discount_pct) / 100
    if pieces >= SCHEME_CASES * pieces_per_case:
        amount = amount * (100 - SCHEME_PCT) / 100    # after customer discount
    return int(amount.quantize(Decimal("1"), ROUND_HALF_UP))


def order_status(total, outstanding, credit_limit, oldest_unpaid_days):
    """Returns (status, reason). Overdue is checked first: it takes priority."""
    if oldest_unpaid_days > OVERDUE_DAYS:
        return "On hold", f"Oldest unpaid bill is {oldest_unpaid_days} days old"
    if outstanding + total > credit_limit:
        return "Needs approval", "Order takes the customer above the credit limit"
    return "Confirmed", None
