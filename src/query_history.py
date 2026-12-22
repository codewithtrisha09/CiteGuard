
import json
import sqlite3

from pathlib import Path
from datetime import datetime, timezone


class QueryHistory:

    def __init__(self, db_path="storage/citeguard.db"):

        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with sqlite3.connect(self.db_path) as db:

            db.execute("""
                CREATE TABLE IF NOT EXISTS query_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    question TEXT NOT NULL,
                    answer TEXT NOT NULL,
                    status TEXT NOT NULL,
                    latency REAL,
                    citations TEXT,
                    created_at TEXT NOT NULL
                )
            """)

    def add(self, question, result):

        with sqlite3.connect(self.db_path) as db:

            db.execute("""
                INSERT INTO query_history (
                    question,
                    answer,
                    status,
                    latency,
                    citations,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, ?)
            """, (
                question,
                result.get("answer", ""),
                result.get("status", "ERROR"),
                result.get("latency_seconds", 0),
                json.dumps(
                    result.get("citations", []),
                    ensure_ascii=False
                ),
                datetime.now(timezone.utc).isoformat()
            ))

    def list(self, limit=50):

        limit = max(1, min(limit, 200))

        with sqlite3.connect(self.db_path) as db:

            db.row_factory = sqlite3.Row

            rows = db.execute("""
                SELECT * FROM query_history
                ORDER BY id DESC
                LIMIT ?
            """, (limit,)).fetchall()

        results = []

        for row in rows:

            item = dict(row)

            item["citations"] = json.loads(
                item["citations"] or "[]"
            )

            results.append(item)

        return results

    def clear(self):

        with sqlite3.connect(self.db_path) as db:

            db.execute("DELETE FROM query_history")
