"""Reset the database to the starting data. Run: python seed.py"""
from db import DB_PATH, SCHEMA, get_connection

# sku, name, pieces per case, price per piece (Rs), stock (pieces)
PRODUCTS = [
    ("S01", "Sunrise Tea 250 g", 40, 90, 1200),
    ("S02", "Sunrise Tea 500 g", 20, 175, 300),
    ("S03", "GlowWash Detergent 1 kg", 12, 110, 96),
    ("S04", "GlowWash Detergent 5 kg", 4, 520, 60),
    ("S05", "Crispo Biscuit 100 g", 60, 18, 3000),
    ("S06", "Crispo Biscuit 250 g", 24, 42, 0),
    ("S07", "PureDrop Oil 1 L", 12, 140, 480),
    ("S08", "PureDrop Oil 5 L", 4, 680, 40),
]

# id, name, discount %, credit limit (Rs), outstanding (Rs), oldest bill (days)
CUSTOMERS = [
    ("C01", "Mehta Traders", 5, 100000, 20000, 12),
    ("C02", "Patel Kirana", 0, 50000, 46000, 30),
    ("C03", "Royal Stores", 3, 75000, 30000, 52),
]


def seed(path=DB_PATH):
    conn = get_connection(path)
    conn.executescript(SCHEMA)
    with conn:   # commits if everything succeeds, rolls back on error
        conn.executemany(
            "INSERT INTO products VALUES (?,?,?,?,?)",
            [(s, n, c, price * 100, stock) for s, n, c, price, stock in PRODUCTS],
        )
        conn.executemany(
            "INSERT INTO customers VALUES (?,?,?,?,?,?)",
            [(i, n, d, lim * 100, out * 100, days)
             for i, n, d, lim, out, days in CUSTOMERS],
        )
    conn.close()


if __name__ == "__main__":
    seed()
    print("Database reset:", DB_PATH)
