"""
Database manager for License History and Search (SQLite)
"""

import os
import sqlite3
import csv
from datetime import datetime
from typing import List, Dict, Any, Optional

class LicenseDatabase:
    def __init__(self, db_path: Optional[str] = None):
        if db_path is None:
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            data_dir = os.path.join(base_dir, "data")
            os.makedirs(data_dir, exist_ok=True)
            db_path = os.path.join(data_dir, "licenses.db")
        self.db_path = db_path
        self._init_db()

    def _get_connection(self) -> sqlite3.Connection:
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        return conn

    def _init_db(self):
        with self._get_connection() as conn:
            conn.execute("""
                CREATE TABLE IF NOT EXISTS licenses (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    machine_id TEXT NOT NULL,
                    product_code TEXT NOT NULL,
                    customer_name TEXT,
                    expiry_ts INTEGER DEFAULT 0,
                    expiry_date_str TEXT,
                    activation_key TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    status TEXT DEFAULT 'ACTIVE',
                    notes TEXT
                )
            """)
            conn.execute("CREATE INDEX IF NOT EXISTS idx_machine_id ON licenses(machine_id)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_product ON licenses(product_code)")
            conn.execute("CREATE INDEX IF NOT EXISTS idx_customer ON licenses(customer_name)")
            conn.commit()

    def save_license(
        self,
        machine_id: str,
        product_code: str,
        activation_key: str,
        expiry_ts: int = 0,
        expiry_date_str: str = "Lifetime",
        customer_name: str = "",
        notes: str = ""
    ) -> int:
        now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self._get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("""
                INSERT INTO licenses (
                    machine_id, product_code, customer_name,
                    expiry_ts, expiry_date_str, activation_key,
                    created_at, status, notes
                ) VALUES (?, ?, ?, ?, ?, ?, ?, 'ACTIVE', ?)
            """, (
                machine_id.strip().upper(),
                product_code.strip().upper(),
                customer_name.strip(),
                expiry_ts,
                expiry_date_str,
                activation_key.strip(),
                now_str,
                notes.strip()
            ))
            conn.commit()
            return cursor.lastrowid

    def get_all(self, limit: int = 500) -> List[Dict[str, Any]]:
        with self._get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM licenses ORDER BY id DESC LIMIT ?", (limit,)
            ).fetchall()
            return [dict(r) for r in rows]

    def search(self, query: str) -> List[Dict[str, Any]]:
        pattern = f"%{query.strip()}%"
        with self._get_connection() as conn:
            rows = conn.execute("""
                SELECT * FROM licenses
                WHERE machine_id LIKE ? 
                   OR customer_name LIKE ?
                   OR product_code LIKE ?
                   OR activation_key LIKE ?
                   OR notes LIKE ?
                ORDER BY id DESC
            """, (pattern, pattern, pattern, pattern, pattern)).fetchall()
            return [dict(r) for r in rows]

    def get_by_id(self, lic_id: int) -> Optional[Dict[str, Any]]:
        with self._get_connection() as conn:
            row = conn.execute("SELECT * FROM licenses WHERE id = ?", (lic_id,)).fetchone()
            return dict(row) if row else None

    def delete(self, lic_id: int) -> bool:
        with self._get_connection() as conn:
            cur = conn.cursor()
            cur.execute("DELETE FROM licenses WHERE id = ?", (lic_id,))
            conn.commit()
            return cur.rowcount > 0

    def export_csv(self, file_path: str) -> int:
        licenses = self.get_all(limit=10000)
        if not licenses:
            return 0
        fieldnames = ["id", "machine_id", "product_code", "customer_name", "expiry_date_str", "activation_key", "created_at", "status", "notes"]
        with open(file_path, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            for lic in licenses:
                writer.writerow(lic)
        return len(licenses)

