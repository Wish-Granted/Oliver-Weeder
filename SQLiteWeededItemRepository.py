import sqlite3
from pathlib import Path
from PySide6.QtCore import QStandardPaths

from WeededItemRepository import WeededItemRepository

SCHEMA = """
CREATE TABLE IF NOT EXISTS WeededItems (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    barcode TEXT NOT NULL,
    title TEXT NOT NULL,
    borrower TEXT,
    date_loaned TEXT,
    date_due TEXT,
    date_weeded TEXT NOT NULL,
    image_src TEXT NOT NULL
);
"""

class SQLiteWeededItemRepository(WeededItemRepository):
    def __init__(self):
        base = Path(QStandardPaths.writableLocation(QStandardPaths.StandardLocation.AppDataLocation))     
        self.db_path = Path(str(base / "data" / "weededItems.db"))
        self.db_path.parent.mkdir(parents=True, exist_ok=True)
        self.init_db()

    def connect(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def init_db(self):
        with self.connect() as conn:
            conn.executescript(SCHEMA)

    def get_weeded_item(self, weed_id: int) -> dict | None:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM WeededItems WHERE id = ?", (str(weed_id),)).fetchone()
            return dict(row) if row else None

    def add_weeded_item(self, barcode, title, borrower, date_loaned, date_due, date_weeded, image_src):
        with self.connect() as conn:
            cur = conn.execute("INSERT INTO WeededItems (barcode, title, borrower, date_loaned, date_due, date_weeded, image_src) VALUES (?, ?, ?, ?, ?, ?, ?)", (barcode, title, borrower, date_loaned, date_due, date_weeded, image_src))
        return self.get_weeded_item(cur.lastrowid)

    def get_last_weeded_item(self) -> dict | None:
        with self.connect() as conn:
            row = conn.execute("SELECT * FROM WeededItems ORDER BY id DESC LIMIT 1",).fetchone()
        if not row:
            return None
        return {
            "barcode": row["barcode"],
            "title": row["title"],
            "borrower": row["borrower"],
            "date_loaned": row["date_loaned"],
            "date_due": row["date_due"],
            "date_weeded": row["date_weeded"],
            "image_src": row["image_src"],
        }

    def get_all_weeded_items(self) -> list[dict]:
        with self.connect() as conn:
            rows = conn.execute("SELECT barcode, title, borrower, date_loaned, date_due, date_weeded FROM WeededItems",).fetchall()
            return [dict(r) for r in rows]

    def clear_weeded_items(self):
        with self.connect() as conn:
            conn.execute("DELETE FROM WeededItems",)
            return self.get_all_weeded_items()