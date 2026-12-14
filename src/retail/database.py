"""SQLite storage for products and sales."""
import sqlite3
from pathlib import Path

import pandas as pd

from .logger import get_logger
from .models import Product, Sale
from .validation import ValidationError, parse_price, parse_quantity

log = get_logger()

SCHEMA = """
CREATE TABLE IF NOT EXISTS products (
    product_id TEXT PRIMARY KEY,
    name       TEXT NOT NULL,
    category   TEXT NOT NULL,
    price      REAL NOT NULL CHECK (price > 0),
    stock      INTEGER NOT NULL CHECK (stock >= 0),
    supplier   TEXT
);
CREATE TABLE IF NOT EXISTS sales (
    sale_id      TEXT PRIMARY KEY,
    product_id   TEXT NOT NULL REFERENCES products(product_id),
    quantity     INTEGER NOT NULL CHECK (quantity > 0),
    sale_date    TEXT NOT NULL,
    discount_pct REAL NOT NULL DEFAULT 0
);
"""


class RetailDB:
    def __init__(self, db_path="retail.db"):
        self.db_path = str(db_path)
        if self.db_path != ":memory:":
            Path(self.db_path).parent.mkdir(parents=True, exist_ok=True)
        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute("PRAGMA foreign_keys = ON")
        self.conn.executescript(SCHEMA)

    def close(self):
        self.conn.close()

    # ---- writes -------------------------------------------------------
    def insert_products(self, products: list) -> int:
        with self.conn:
            cur = self.conn.executemany(
                "INSERT OR IGNORE INTO products VALUES (?,?,?,?,?,?)",
                [(p.product_id, p.name, p.category, p.price, p.stock, p.supplier) for p in products],
            )
        return cur.rowcount

    def insert_sales(self, sales: list) -> int:
        with self.conn:
            cur = self.conn.executemany(
                "INSERT OR IGNORE INTO sales VALUES (?,?,?,?,?)",
                [(s.sale_id, s.product_id, s.quantity, s.sale_date, s.discount_pct) for s in sales],
            )
        return cur.rowcount

    def update_product(self, product_id: str, price=None, stock=None) -> bool:
        """Update price and/or stock. Returns False if the product does not exist."""
        fields, values = [], []
        if price is not None:
            fields.append("price = ?")
            values.append(parse_price(price))
        if stock is not None:
            fields.append("stock = ?")
            values.append(parse_quantity(stock, allow_zero=True))
        if not fields:
            raise ValidationError("nothing to update")
        values.append(product_id.strip().upper())
        with self.conn:
            cur = self.conn.execute(f"UPDATE products SET {', '.join(fields)} WHERE product_id = ?", values)
        if cur.rowcount:
            log.info("product %s updated (%s)", product_id, ", ".join(fields))
        return cur.rowcount > 0

    # ---- reads --------------------------------------------------------
    def product_ids(self) -> set:
        return {r[0] for r in self.conn.execute("SELECT product_id FROM products")}

    def sale_ids(self) -> set:
        return {r[0] for r in self.conn.execute("SELECT sale_id FROM sales")}

    def products_df(self) -> pd.DataFrame:
        return pd.read_sql_query("SELECT * FROM products ORDER BY product_id", self.conn)

    def sales_df(self) -> pd.DataFrame:
        return pd.read_sql_query("SELECT * FROM sales ORDER BY sale_date, sale_id", self.conn)

    def search_products(self, term: str) -> pd.DataFrame:
        """Case-insensitive search on product id, name or category."""
        like = f"%{term.strip()}%"
        return pd.read_sql_query(
            "SELECT * FROM products WHERE product_id LIKE ? OR name LIKE ? OR category LIKE ? "
            "ORDER BY product_id",
            self.conn, params=(like, like, like),
        )
