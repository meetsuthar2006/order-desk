import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "orders.db"

# All money is stored in paise (1 rupee = 100 paise) to avoid float errors.
SCHEMA = """
DROP TABLE IF EXISTS order_lines;
DROP TABLE IF EXISTS orders;
DROP TABLE IF EXISTS tool_log;
DROP TABLE IF EXISTS products;
DROP TABLE IF EXISTS customers;

CREATE TABLE products (
    sku              TEXT PRIMARY KEY,
    name             TEXT NOT NULL,
    pieces_per_case  INTEGER NOT NULL,
    price_paise      INTEGER NOT NULL,
    stock_pieces     INTEGER NOT NULL CHECK (stock_pieces >= 0)
);

CREATE TABLE customers (
    id                  TEXT PRIMARY KEY,
    name                TEXT NOT NULL,
    discount_pct        INTEGER NOT NULL,
    credit_limit_paise  INTEGER NOT NULL,
    outstanding_paise   INTEGER NOT NULL,
    oldest_unpaid_days  INTEGER NOT NULL
);

CREATE TABLE orders (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    draft_id     TEXT NOT NULL UNIQUE,   -- blocks saving the same draft twice
    customer_id  TEXT NOT NULL REFERENCES customers(id),
    total_paise  INTEGER NOT NULL,
    status       TEXT NOT NULL CHECK (status IN
                 ('Confirmed','Needs approval','On hold','Approved','Rejected')),
    reason       TEXT,
    created_at   TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);

CREATE TABLE order_lines (
    order_id     INTEGER NOT NULL REFERENCES orders(id),
    sku          TEXT NOT NULL REFERENCES products(sku),
    pieces       INTEGER NOT NULL CHECK (pieces > 0),
    amount_paise INTEGER NOT NULL,
    PRIMARY KEY (order_id, sku)
);

CREATE TABLE tool_log (
    id         INTEGER PRIMARY KEY AUTOINCREMENT,
    tool_name  TEXT NOT NULL,
    inputs     TEXT NOT NULL,
    result     TEXT NOT NULL,
    created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP
);
"""


def get_connection(path=DB_PATH):
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row      # lets you write row["name"]
    conn.execute("PRAGMA foreign_keys = ON")
    return conn
