"""Exosoma dash — SQLite datastore.

A durable, transactional store behind the routes. Holds users and
refresh tokens. Refresh tokens are stored as SHA-256 hashes (opaque
random strings are never kept in plaintext); rotation + reuse-detection
are handled in security.py / main.py.

The routes depend only on the methods here; swap the engine (Postgres)
by re-implementing these same methods.
"""
from __future__ import annotations

import hashlib
import secrets
import sqlite3
import threading
import time
from pathlib import Path

from .config import get_settings


def _connect(path: str) -> sqlite3.Connection:
    conn = sqlite3.connect(path, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA journal_mode=WAL;")
    conn.execute("PRAGMA foreign_keys=ON;")
    return conn


_SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id            TEXT PRIMARY KEY,
    email         TEXT NOT NULL UNIQUE,
    name          TEXT NOT NULL,
    role          TEXT NOT NULL CHECK (role IN ('admin','user')),
    password_hash TEXT NOT NULL,
    status        TEXT NOT NULL DEFAULT 'active' CHECK (status IN ('active','inactive')),
    hrv           REAL NOT NULL DEFAULT 42.0,
    eda           REAL NOT NULL DEFAULT 1.2,
    hr            REAL NOT NULL DEFAULT 68.0,
    notes         TEXT NOT NULL DEFAULT ''
);

CREATE TABLE IF NOT EXISTS refresh_tokens (
    id           INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id      TEXT NOT NULL REFERENCES users(id) ON DELETE CASCADE,
    token_hash   TEXT NOT NULL UNIQUE,       -- sha256 of the opaque token
    created_at   REAL NOT NULL,
    expires_at   REAL NOT NULL,
    rotated_by   INTEGER,                    -- id of the token that replaced this one
    revoked      INTEGER NOT NULL DEFAULT 0
);
CREATE INDEX IF NOT EXISTS idx_refresh_user ON refresh_tokens(user_id);
CREATE INDEX IF NOT EXISTS idx_refresh_hash ON refresh_tokens(token_hash);

-- Labeled test sessions from the phone testbed (finger-PPG → band → self-report).
-- THE labeled training set for the personal model.
CREATE TABLE IF NOT EXISTS phone_test_sessions (
    id           TEXT PRIMARY KEY,
    user_id      TEXT REFERENCES users(id),
    source       TEXT NOT NULL DEFAULT 'phone-testbed',
    started_at   REAL NOT NULL,
    ended_at     REAL NOT NULL,
    band         TEXT NOT NULL,          -- settled/activated/dysregulated/entrained
    narrative    TEXT NOT NULL DEFAULT '',
    self_report  TEXT NOT NULL DEFAULT '',
    frames_json  TEXT NOT NULL DEFAULT '[]'
);
CREATE INDEX IF NOT EXISTS idx_pts_user ON phone_test_sessions(user_id);
CREATE INDEX IF NOT EXISTS idx_pts_band ON phone_test_sessions(band);
"""


class _Row(dict):
    """dict-like sqlite row with attribute access for ergonomic use."""

    def __getattr__(self, k):
        try:
            return self[k]
        except KeyError:
            raise AttributeError(k)


def _row(r) -> dict | None:
    if r is None:
        return None
    return dict(r)


class SQLiteStore:
    def __init__(self, path: str) -> None:
        self._path = path
        Path(path).parent.mkdir(parents=True, exist_ok=True)
        self._lock = threading.RLock()   # serialise read-write txn within process
        self._conn = _connect(path)
        with self._lock:
            self._conn.executescript(_SCHEMA)
            self._conn.commit()

    # ------------------------------------------------------------------ #
    # Users
    # ------------------------------------------------------------------ #
    def seed(self, admin_email, admin_name, admin_password, user_email, user_name, user_password) -> None:
        from .security import hash_password  # avoid import cycle at module load
        with self._lock:
            if self._conn.execute("SELECT 1 FROM users LIMIT 1").fetchone() is None:
                self._conn.executemany(
                    "INSERT OR IGNORE INTO users(id,email,name,role,password_hash,notes) VALUES(?,?,?,?,?,?)",
                    [
                        ("admin-1", admin_email.lower(), admin_name, "admin",
                         hash_password(admin_password), "Reference admin (seeded)."),
                        ("user-1", user_email.lower(), user_name, "user",
                         hash_password(user_password), "Reference end-user (seeded)."),
                    ],
                )
                self._conn.commit()

    def find_by_email(self, email: str) -> dict | None:
        with self._lock:
            return _row(self._conn.execute(
                "SELECT * FROM users WHERE email=?", (email.lower(),)).fetchone())

    def get(self, user_id: str) -> dict | None:
        with self._lock:
            return _row(self._conn.execute(
                "SELECT * FROM users WHERE id=?", (user_id,)).fetchone())

    def list_users(self) -> list[dict]:
        with self._lock:
            rows = self._conn.execute("SELECT * FROM users ORDER BY name").fetchall()
            return [_row(_r) for _r in rows]

    def update_user(self, user_id: str, fields: dict) -> dict | None:
        """Update only the provided columns; returns the updated user or None."""
        whitelist = {"name", "status", "hrv", "eda", "hr", "notes"}
        cols = [k for k in fields if k in whitelist and fields[k] is not None]
        if not cols:
            return self.get(user_id)
        set_clause = ", ".join(f"{c}=?" for c in cols)
        params = [fields[c] for c in cols] + [user_id]
        with self._lock:
            self._conn.execute(
                f"UPDATE users SET {set_clause} WHERE id=?", params)
            self._conn.commit()
            return self.get(user_id)

    # ------------------------------------------------------------------ #
    # Refresh tokens
    # ------------------------------------------------------------------ #
    @staticmethod
    def _hash_token(token: str) -> str:
        return hashlib.sha256(token.encode()).hexdigest()

    @staticmethod
    def generate_token() -> str:
        return secrets.token_urlsafe(48)  # 384 bits

    def issue_refresh(self, user_id: str, ttl_days: int) -> str:
        """Issue a new opaque refresh token (stored hashed)."""
        token = self.generate_token()
        now = time.time()
        with self._lock:
            self._conn.execute(
                "INSERT INTO refresh_tokens(user_id, token_hash, created_at, expires_at, revoked) VALUES(?,?,?,?,0)",
                (user_id, self._hash_token(token), now, now + ttl_days * 86400))
            self._conn.commit()
        return token

    def rotate_refresh(self, presented: str, ttl_days: int) -> dict | None:
        """Rotate a refresh token.

        Returns a dict with the NEW token + user_id on success, or None if the
        token is unknown/expired/revoked. If the presented token was already
        rotated (reuse = likely theft), we revoke ALL of that user's tokens.
        """
        h = self._hash_token(presented)
        with self._lock:
            row = self._conn.execute(
                "SELECT * FROM refresh_tokens WHERE token_hash=?", (h,)).fetchone()
            if row is None:
                return None
            row = dict(row)
            now = time.time()
            if row["revoked"] or row["expires_at"] < now:
                return None
            if row["rotated_by"] is not None:
                # Token already used once -> rotation reuse. Revoke every token
                # for this user (theft of a live session).
                self._conn.execute(
                    "UPDATE refresh_tokens SET revoked=1 WHERE user_id=?", (row["user_id"],))
                self._conn.commit()
                return None

            # Rotate: revoke this token, issue a new one, chain them.
            self._conn.execute(
                "UPDATE refresh_tokens SET revoked=1 WHERE id=?", (row["id"],))
            new_token = self.generate_token()
            cur = self._conn.execute(
                "INSERT INTO refresh_tokens(user_id, token_hash, created_at, expires_at, rotated_by) VALUES(?,?,?,?,?)",
                (row["user_id"], self._hash_token(new_token), now,
                 now + ttl_days * 86400, row["id"]))
            self._conn.commit()
            return {"token": new_token, "user_id": row["user_id"]}

    def revoke_all_for_user(self, user_id: str) -> None:
        with self._lock:
            self._conn.execute(
                "UPDATE refresh_tokens SET revoked=1 WHERE user_id=?", (user_id,))
            self._conn.commit()

    # ------------------------------------------------------------------ #
    # Phone testbed sessions (the labeled training set)
    # ------------------------------------------------------------------ #
    def save_phone_session(self, session_id: str, user_id: str | None, source: str,
                           started_at: float, ended_at: float, band: str,
                           narrative: str, self_report: str, frames_json: str) -> None:
        with self._lock:
            self._conn.execute(
                "INSERT OR REPLACE INTO phone_test_sessions("
                "id,user_id,source,started_at,ended_at,band,narrative,self_report,frames_json) "
                "VALUES(?,?,?,?,?,?,?,?,?)",
                (session_id, user_id, source, started_at, ended_at, band,
                 narrative, self_report, frames_json))
            self._conn.commit()


_store: SQLiteStore | None = None


def get_store() -> SQLiteStore:
    global _store
    if _store is None:
        settings = get_settings()
        _store = SQLiteStore(settings.sqlite_path)
        _store.seed(
            settings.admin_email, settings.admin_name, settings.admin_password,
            settings.user_email, settings.user_name, settings.user_password,
        )
    return _store
