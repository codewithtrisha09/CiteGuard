
import hashlib
import json
import sqlite3
import time

from pathlib import Path


CACHE_VERSION = "3.0.1"


def stable_hash(value):

    serialized = json.dumps(
        value,
        sort_keys=True,
        ensure_ascii=False,
        separators=(",", ":")
    )

    return hashlib.sha256(
        serialized.encode("utf-8")
    ).hexdigest()


def corpus_fingerprint(chunks_path):

    path = Path(chunks_path)

    if not path.exists():
        return stable_hash([])

    return hashlib.sha256(
        path.read_bytes()
    ).hexdigest()


def build_cache_key(
    question,
    corpus_hash,
    model,
    profile="lite",
    configuration=None
):

    return stable_hash({
        "version": CACHE_VERSION,
        "question": question.strip(),
        "corpus": corpus_hash,
        "model": model,
        "profile": profile,
        "configuration": configuration or {}
    })


class AnswerCache:

    def __init__(
        self,
        db_path="storage/citeguard.db",
        ttl_seconds=86400
    ):

        self.db_path = Path(db_path)
        self.ttl_seconds = ttl_seconds

        self.db_path.parent.mkdir(
            parents=True,
            exist_ok=True
        )

        with self.connect() as db:

            db.execute("""
                CREATE TABLE IF NOT EXISTS answer_cache (
                    cache_key TEXT PRIMARY KEY,
                    response TEXT NOT NULL,
                    created_at REAL NOT NULL,
                    hits INTEGER DEFAULT 0
                )
            """)

    def connect(self):

        return sqlite3.connect(
            self.db_path,
            timeout=10
        )

    def get(self, cache_key):

        with self.connect() as db:

            row = db.execute("""
                SELECT response, created_at
                FROM answer_cache
                WHERE cache_key = ?
            """, (cache_key,)).fetchone()

            if row is None:
                return None

            response, created_at = row

            if time.time() - created_at >= self.ttl_seconds:

                db.execute("""
                    DELETE FROM answer_cache
                    WHERE cache_key = ?
                """, (cache_key,))

                return None

            db.execute("""
                UPDATE answer_cache
                SET hits = hits + 1
                WHERE cache_key = ?
            """, (cache_key,))

        return json.loads(response)

    def put(self, cache_key, result):

        if result.get("status") != "SUPPORTED":
            return False

        if not result.get("citations"):
            return False

        if result.get("validation_errors"):
            return False

        payload = json.dumps(
            result,
            ensure_ascii=False
        )

        with self.connect() as db:

            db.execute("""
                INSERT OR REPLACE INTO answer_cache (
                    cache_key,
                    response,
                    created_at,
                    hits
                )
                VALUES (?, ?, ?, 0)
            """, (
                cache_key,
                payload,
                time.time()
            ))

        return True

    def clear(self):

        with self.connect() as db:

            db.execute("DELETE FROM answer_cache")

    def stats(self):

        with self.connect() as db:

            db.execute("""
                DELETE FROM answer_cache
                WHERE created_at <= ?
            """, (
                time.time() - self.ttl_seconds,
            ))

            row = db.execute("""
                SELECT COUNT(*), COALESCE(SUM(hits), 0)
                FROM answer_cache
            """).fetchone()

        return {
            "cached_answers": row[0],
            "cache_hits": row[1],
            "ttl_seconds": self.ttl_seconds
        }
