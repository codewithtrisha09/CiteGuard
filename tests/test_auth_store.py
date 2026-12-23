import sqlite3
import pytest
from src.auth import AuthStore

@pytest.fixture
def store(tmp_path):
    return AuthStore(tmp_path / "auth.db")

def test_login_and_revoke(store):
    uid = store.register("alice", "long-password-123")
    assert store.login("alice", "wrong") is None
    token = store.login("ALICE", "long-password-123")
    assert store.resolve(token) == uid
    store.revoke(token)
    assert store.resolve(token) is None

def test_duplicate_and_invalid(store):
    store.register("alice", "long-password-123")
    with pytest.raises(ValueError):
        store.register("ALICE", "long-password-456")
    with pytest.raises(ValueError):
        store.register("../bad", "long-password-123")
    with pytest.raises(ValueError):
        store.register("bob", "short")

def test_expiry(store):
    store.register("alice", "long-password-123")
    token = store.login("alice", "long-password-123")
    with sqlite3.connect(store.path) as db:
        db.execute("UPDATE sessions SET expires=0")
    assert store.resolve(token) is None

def test_tokens_not_stored_plaintext(store):
    store.register("alice", "long-password-123")
    token = store.login("alice", "long-password-123")
    with sqlite3.connect(store.path) as db:
        assert db.execute("SELECT digest FROM sessions").fetchone()[0] != token
        assert db.execute("SELECT password_hash FROM users").fetchone()[0] != "long-password-123"
