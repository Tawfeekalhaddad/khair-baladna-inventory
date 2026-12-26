"""SQLite inventory & critical shortage engine for Khair Baladna."""

from contextlib import closing, contextmanager
import sqlite3
from typing import Dict, Iterator, List


class InventoryRepository:
    def __init__(self, db_path: str = "inventory.db") -> None:
        self.db_path = db_path
        self._init_schema()

    @contextmanager
    def _connect(self) -> Iterator[sqlite3.Connection]:
        with closing(sqlite3.connect(self.db_path)) as conn:
            conn.row_factory = sqlite3.Row
            with conn:
                yield conn

    def _init_schema(self) -> None:
        with self._connect() as conn:
            conn.executescript(
                """
                CREATE TABLE IF NOT EXISTS items (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    sku TEXT UNIQUE NOT NULL,
                    name TEXT NOT NULL,
                    quantity INTEGER NOT NULL DEFAULT 0,
                    min_threshold INTEGER NOT NULL DEFAULT 10
                );
                CREATE TABLE IF NOT EXISTS movements (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    item_id INTEGER NOT NULL,
                    delta INTEGER NOT NULL,
                    activity TEXT NOT NULL,
                    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
                    FOREIGN KEY (item_id) REFERENCES items(id)
                );
                """
            )

    def upsert_item(self, sku: str, name: str, quantity: int, min_threshold: int = 10) -> None:
        with self._connect() as conn:
            conn.execute(
                """
                INSERT INTO items (sku, name, quantity, min_threshold)
                VALUES (?, ?, ?, ?)
                ON CONFLICT(sku) DO UPDATE SET
                    name = excluded.name,
                    quantity = excluded.quantity,
                    min_threshold = excluded.min_threshold
                """,
                (sku, name, quantity, min_threshold),
            )

    def record_movement(self, sku: str, delta: int, activity: str) -> int:
        with self._connect() as conn:
            row = conn.execute("SELECT id, quantity FROM items WHERE sku = ?", (sku,)).fetchone()
            if not row:
                raise ValueError(f"Unknown SKU: {sku}")
            new_qty = row["quantity"] + delta
            if new_qty < 0:
                raise ValueError(f"Insufficient stock for {sku}")
            conn.execute("UPDATE items SET quantity = ? WHERE id = ?", (new_qty, row["id"]))
            conn.execute(
                "INSERT INTO movements (item_id, delta, activity) VALUES (?, ?, ?)",
                (row["id"], delta, activity),
            )
            return new_qty

    def list_items(self) -> List[Dict]:
        with self._connect() as conn:
            rows = conn.execute("SELECT sku, name, quantity, min_threshold FROM items ORDER BY id").fetchall()
            return [dict(r) for r in rows]

    def critical_shortages(self) -> List[Dict]:
        with self._connect() as conn:
            rows = conn.execute(
                "SELECT sku, name, quantity, min_threshold FROM items WHERE quantity <= min_threshold"
            ).fetchall()
            return [dict(r) for r in rows]
