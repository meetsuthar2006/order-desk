"""What staff can do with waiting orders."""
from db import DB_PATH, get_connection

WAITING = ("Needs approval", "On hold")


def waiting_orders(db_path=DB_PATH):
    conn = get_connection(db_path)
    orders = [dict(r) for r in conn.execute(
        "SELECT o.*, c.name AS customer FROM orders o"
        " JOIN customers c ON c.id = o.customer_id"
        " WHERE o.status IN (?,?) ORDER BY o.id", WAITING)]
    for o in orders:
        o["lines"] = [dict(r) for r in conn.execute(
            "SELECT p.name, l.pieces, l.amount_paise FROM order_lines l"
            " JOIN products p ON p.sku = l.sku WHERE l.order_id = ?", (o["id"],))]
    conn.close()
    return orders


def decide(order_id, approve, db_path=DB_PATH):
    """Approve or reject one waiting order. Returns (worked, message)."""
    conn = get_connection(db_path)
    try:
        conn.execute("BEGIN IMMEDIATE")
        order = conn.execute("SELECT * FROM orders WHERE id=?", (order_id,)).fetchone()
        if order is None or order["status"] not in WAITING:
            conn.rollback()
            return False, "This order was already handled"
        if approve:
            lines = conn.execute(
                "SELECT l.sku, l.pieces, p.name, p.stock_pieces FROM order_lines l"
                " JOIN products p ON p.sku = l.sku WHERE l.order_id=?",
                (order_id,)).fetchall()
            for l in lines:       # check stock again
                if l["pieces"] > l["stock_pieces"]:
                    conn.rollback()
                    return False, f"Not enough stock of {l['name']}"
            for l in lines:
                conn.execute("UPDATE products SET stock_pieces = stock_pieces - ?"
                             " WHERE sku=?", (l["pieces"], l["sku"]))
            conn.execute("UPDATE customers SET outstanding_paise ="
                         " outstanding_paise + ? WHERE id=?",
                         (order["total_paise"], order["customer_id"]))
        status = "Approved" if approve else "Rejected"
        conn.execute("UPDATE orders SET status=? WHERE id=?", (status, order_id))
        conn.commit()
        return True, f"Order {order_id} {status.lower()}"
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
