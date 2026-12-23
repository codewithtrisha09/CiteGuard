import hashlib
import hmac
import re
import secrets
import sqlite3
import time
from pathlib import Path
from contextlib import closing


class AuthStore:
    def __init__(self, path):
        self.path = Path(path)
        self.path.parent.mkdir(parents=True, exist_ok=True)
        with closing(self.connect()) as db, db:
            db.executescript("""CREATE TABLE IF NOT EXISTS users (
                id TEXT PRIMARY KEY, username TEXT UNIQUE NOT NULL,
                salt TEXT NOT NULL, password_hash TEXT NOT NULL);
                CREATE TABLE IF NOT EXISTS sessions (
                digest TEXT PRIMARY KEY, user_id TEXT NOT NULL,
                expires REAL NOT NULL);""")

    def connect(self):
        return sqlite3.connect(self.path, timeout=15)

    @staticmethod
    def password_hash(password, salt):
        return hashlib.pbkdf2_hmac('sha256', password.encode(), bytes.fromhex(salt), 600000).hex()

    def register(self, username, password):
        username = username.strip().casefold()
        if not re.fullmatch(r'[a-z0-9_.-]{3,40}', username) or not 12 <= len(password) <= 128:
            raise ValueError('Use a 3-40 character username and a 12-128 character password.')
        uid, salt = secrets.token_hex(16), secrets.token_hex(16)
        try:
            with closing(self.connect()) as db, db:
                db.execute('INSERT INTO users VALUES (?, ?, ?, ?)', (uid, username, salt, self.password_hash(password, salt)))
        except sqlite3.IntegrityError:
            raise ValueError('Username unavailable.') from None
        return uid

    def login(self, username, password):
        with closing(self.connect()) as db, db:
            row = db.execute('SELECT id, salt, password_hash FROM users WHERE username=?', (username.strip().casefold(),)).fetchone()
            salt = row[1] if row else '00'*16
            actual = self.password_hash(password, salt)
            if not row or not hmac.compare_digest(actual, row[2]):
                return None
            token = secrets.token_urlsafe(32)
            db.execute('DELETE FROM sessions WHERE expires<=?', (time.time(),))
            db.execute('INSERT INTO sessions VALUES (?, ?, ?)', (self.digest(token), row[0], time.time()+8*3600))
            return token

    @staticmethod
    def digest(token):
        return hashlib.sha256(token.encode()).hexdigest()

    def resolve(self, token):
        with closing(self.connect()) as db:
            row = db.execute('SELECT user_id FROM sessions WHERE digest=? AND expires>?', (self.digest(token), time.time())).fetchone()
        return row[0] if row else None

    def revoke(self, token):
        with closing(self.connect()) as db, db:
            db.execute('DELETE FROM sessions WHERE digest=?', (self.digest(token),))
