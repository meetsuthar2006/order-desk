"""The only actions the AI may take. Every rule is enforced here, in code."""
import json
import re
import uuid

from db import DB_PATH, get_connection
from rules import available_pieces, line_total, order_status, to_pieces

# Words customers use -> words in our product names
ALIASES = {"chai": "tea", "tel": "oil", "biscuits": "biscuit", "biskut": "biscuit"}
KEYWORDS = {"sunrise", "tea", "glowwash", "detergent", "crispo", "biscuit",
            "puredrop", "oil"}
UNIT_WORDS = {"g": r"(g|gm|gms|gram|grams)", "kg": r"(kg|kgs|kilo)",
              "L": r"(l|ltr|litre|liter)"}
YES = r"(yes|ok|okay|haan|ha|confirm|confirmed|yes confirm|haan confirm|confirm karo|confirm kar do)[\s.!]*"


class Session:
    """One chat. The customer comes from the dropdown, never from the AI."""

    def __init__(self, customer_id, db_path=DB_PATH):
        self.customer_id = customer_id
        self.db_path = db_path
        self.messages = []          # what the customer typed
        self.new_draft()

    def new_draft(self):
        self.draft_id = str(uuid.uuid4())
        self.items = {}             # sku -> pieces
        self.shown_at = None        # message number when the draft was shown
        self.saved_order = None

    def add_message(self, text):
        self.messages.append(text)


def query(session, sql, args=()):
    conn = get_connection(session.db_path)
    try:
        return conn.execute(sql, args).fetchall()
    finally:
        conn.close()


def size_mentioned(product_name, text):
    number, unit = product_name.split()[-2:]
    if unit == "g":   # "250 g" or "250 wali", but not "250 pieces"
        pattern = rf"\b{number}(?!\d)(?!\s*(case|peti|piece|pc))"
    else:             # "1" and "5" are only sizes when followed by kg / litre
        pattern = rf"\b{number}\s*{UNIT_WORDS[unit]}\b"
    return re.search(pattern, text.lower()) is not None


def find_product(session, text):
    words = {ALIASES.get(w, w) for w in re.findall(r"[a-z]+", text.lower())}
    wanted = words & KEYWORDS
    if not wanted:
        return {"matches": []}
    rows = query(session, "SELECT sku, name, pieces_per_case FROM products")
    matches = [dict(r) for r in rows
               if wanted <= set(r["name"].lower().split())]
    sized = [m for m in matches if size_mentioned(m["name"], text)]
    return {"matches": sized or matches}


def set_item(session, sku, qty, unit):
    """Set the quantity of one product in the draft. qty 0 removes it."""
    rows = query(session, "SELECT * FROM products WHERE sku = ?", (sku,))
    if not rows:
        return {"ok": False, "error": "Unknown product"}
    product = rows[0]
    if session.saved_order:
        session.new_draft()
    if qty == 0:
        session.items.pop(sku, None)
        session.shown_at = None
        return {"ok": True, "removed": product["name"]}

    # No guessing: the customer must have said the size.
    family = product["name"].rsplit(" ", 2)[0]
    sizes = query(session, "SELECT sku FROM products WHERE name LIKE ?",
                  (family + " %",))
    said = " . ".join(session.messages)
    if len(sizes) > 1 and not size_mentioned(product["name"], said):
        return {"ok": False, "error": f"Ask the customer which size of {family}"}

    pieces = to_pieces(qty, unit, product["pieces_per_case"])
    offer = available_pieces(pieces, product["stock_pieces"])
    if offer < pieces:
        return {"ok": False, "error": "Not enough stock. Offer what is available.",
                "available_pieces": offer}
    session.items[sku] = pieces
    session.shown_at = None     # draft changed, so it must be shown again
    return {"ok": True, "product": product["name"], "pieces": pieces}


def get_my_account(session):
    row = query(session, "SELECT * FROM customers WHERE id = ?",
                (session.customer_id,))[0]
    return dict(row)


def build_lines(session):
    discount = get_my_account(session)["discount_pct"]
    lines = []
    for sku, pieces in session.items.items():
        p = query(session, "SELECT * FROM products WHERE sku = ?", (sku,))[0]
        lines.append({
            "sku": sku, "product": p["name"], "pieces": pieces,
            "price_paise": p["price_paise"], "discount_pct": discount,
            "scheme": pieces >= 10 * p["pieces_per_case"],
            "amount_paise": line_total(pieces, p["price_paise"],
                                       p["pieces_per_case"], discount),
        })
    return lines


def show_draft(session):
    lines = build_lines(session)
    if lines:
        session.shown_at = len(session.messages)
    return {"lines": lines,
            "total_paise": sum(l["amount_paise"] for l in lines)}


def confirm_order(session):
    if session.saved_order:
        return {"ok": True, "already_saved": True, **session.saved_order}
    last = session.messages[-1].strip().lower() if session.messages else ""
    if (not session.items or session.shown_at is None
            or session.shown_at >= len(session.messages)
            or not re.fullmatch(YES, last)):
        return {"ok": False, "error": "Show the draft and wait for a clear yes"}

    lines = build_lines(session)
    total = sum(l["amount_paise"] for l in lines)
    conn = get_connection(session.db_path)
    try:
        conn.execute("BEGIN IMMEDIATE")     # nobody else can write meanwhile
        for l in lines:
            stock = conn.execute("SELECT stock_pieces FROM products WHERE sku=?",
                                 (l["sku"],)).fetchone()[0]
            if l["pieces"] > stock:
                conn.rollback()
                return {"ok": False, "error": f"Stock changed for {l['product']}",
                        "available_pieces": stock}
        c = conn.execute("SELECT * FROM customers WHERE id=?",
                         (session.customer_id,)).fetchone()
        status, reason = order_status(total, c["outstanding_paise"],
                                      c["credit_limit_paise"],
                                      c["oldest_unpaid_days"])
        order_id = conn.execute(
            "INSERT INTO orders (draft_id, customer_id, total_paise, status, reason)"
            " VALUES (?,?,?,?,?)",
            (session.draft_id, session.customer_id, total, status, reason)).lastrowid
        for l in lines:
            conn.execute("INSERT INTO order_lines VALUES (?,?,?,?)",
                         (order_id, l["sku"], l["pieces"], l["amount_paise"]))
            if status == "Confirmed":
                conn.execute("UPDATE products SET stock_pieces = stock_pieces - ?"
                             " WHERE sku = ?", (l["pieces"], l["sku"]))
        if status == "Confirmed":
            conn.execute("UPDATE customers SET outstanding_paise ="
                         " outstanding_paise + ? WHERE id = ?",
                         (total, session.customer_id))
        conn.commit()
    except Exception:
        conn.rollback()
        raise
    finally:
        conn.close()
    session.saved_order = {"order_id": order_id, "status": status,
                           "total_paise": total}
    return {"ok": True, **session.saved_order}


TOOLS = {f.__name__: f for f in
         (find_product, set_item, show_draft, get_my_account, confirm_order)}


def run_tool(session, name, args):
    """Run a tool and keep a log of its inputs and result."""
    try:
        result = TOOLS[name](session, **args)
    except Exception as e:
        result = {"ok": False, "error": str(e)}
    conn = get_connection(session.db_path)
    with conn:
        conn.execute("INSERT INTO tool_log (tool_name, inputs, result) VALUES (?,?,?)",
                     (name, json.dumps(args), json.dumps(result)))
    conn.close()
    return result
