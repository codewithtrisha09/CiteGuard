
import hashlib
import sqlite3
from pathlib import Path
from datetime import datetime, timezone


class DocumentRegistry:

    def __init__(self, db_path="storage/citeguard.db"):

        self.db_path = Path(db_path)

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        self.initialize()

    def connect(self):

        connection = sqlite3.connect(
            self.db_path
        )

        connection.row_factory = sqlite3.Row

        return connection

    def initialize(self):

        with self.connect() as db:

            db.execute("""
                CREATE TABLE IF NOT EXISTS documents (
                    id TEXT PRIMARY KEY,
                    filename TEXT NOT NULL UNIQUE,
                    sha256 TEXT NOT NULL UNIQUE,
                    page_count INTEGER NOT NULL,
                    size_bytes INTEGER NOT NULL,
                    status TEXT NOT NULL,
                    uploaded_at TEXT NOT NULL
                )
            """)

    def register(self, pdf_path, page_count):

        path = Path(pdf_path)

        digest = hashlib.sha256(
            path.read_bytes()
        ).hexdigest()

        document = {
            "id": digest[:20],
            "filename": path.name,
            "sha256": digest,
            "page_count": page_count,
            "size_bytes": path.stat().st_size,
            "status": "REGISTERED",
            "uploaded_at": datetime.now(
                timezone.utc
            ).isoformat()
        }

        with self.connect() as db:

            existing = db.execute(
                "SELECT * FROM documents WHERE sha256 = ?",
                (digest,)
            ).fetchone()

            if existing:
                return dict(existing)

            db.execute("""
                INSERT INTO documents (
                    id, filename, sha256,
                    page_count, size_bytes,
                    status, uploaded_at
                )
                VALUES (?, ?, ?, ?, ?, ?, ?)
            """, tuple(document.values()))

        return document

    def list_documents(self):

        with self.connect() as db:

            rows = db.execute("""
                SELECT * FROM documents
                ORDER BY filename
            """).fetchall()

        return [dict(row) for row in rows]

    def get_document(self, document_id):

        with self.connect() as db:

            row = db.execute(
                "SELECT * FROM documents WHERE id = ?",
                (document_id,)
            ).fetchone()

        return dict(row) if row else None

    def update_status(self, document_id, status):

        allowed = {
            "REGISTERED",
            "PROCESSING",
            "READY",
            "FAILED"
        }

        if status not in allowed:
            raise ValueError("Invalid document status.")

        with self.connect() as db:

            db.execute(
                "UPDATE documents SET status = ? WHERE id = ?",
                (status, document_id)
            )

    def delete(self, document_id):

        with self.connect() as db:

            cursor = db.execute(
                "DELETE FROM documents WHERE id = ?",
                (document_id,)
            )

            return cursor.rowcount > 0
