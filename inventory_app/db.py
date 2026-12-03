import os
import sqlite3
from datetime import datetime, timezone

from flask import current_app, g
from werkzeug.security import generate_password_hash

SCHEMA = """
CREATE TABLE IF NOT EXISTS users (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    username TEXT NOT NULL COLLATE NOCASE UNIQUE,
    password_hash TEXT NOT NULL,
    role TEXT NOT NULL CHECK (role IN ('admin', 'user')),
    is_active INTEGER NOT NULL DEFAULT 1 CHECK (is_active IN (0, 1)),
    created_at TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS items (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    item_code TEXT NOT NULL COLLATE NOCASE UNIQUE,
    name TEXT NOT NULL,
    category TEXT NOT NULL,
    quantity INTEGER NOT NULL CHECK (quantity >= 0),
    location TEXT NOT NULL,
    description TEXT NOT NULL DEFAULT '',
    created_at TEXT NOT NULL,
    updated_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_items_name ON items(name COLLATE NOCASE);
CREATE INDEX IF NOT EXISTS idx_items_category ON items(category COLLATE NOCASE);

CREATE TABLE IF NOT EXISTS audit_logs (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    user_id INTEGER REFERENCES users(id) ON DELETE SET NULL,
    event_type TEXT NOT NULL,
    target_type TEXT,
    target_id INTEGER,
    created_at TEXT NOT NULL
);
CREATE INDEX IF NOT EXISTS idx_audit_logs_created_at ON audit_logs(created_at DESC);
"""


def utc_now():
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat()


def get_db():
    if "db" not in g:
        connection = sqlite3.connect(current_app.config["DATABASE_PATH"], timeout=10)
        connection.row_factory = sqlite3.Row
        connection.execute("PRAGMA foreign_keys = ON")
        connection.execute("PRAGMA busy_timeout = 10000")
        g.db = connection
    return g.db


def close_db(_error=None):
    connection = g.pop("db", None)
    if connection is not None:
        connection.close()


def init_db():
    connection = get_db()
    connection.executescript(SCHEMA)
    connection.commit()


def seed_initial_users():
    connection = get_db()
    connection.execute("BEGIN IMMEDIATE")
    try:
        if connection.execute("SELECT COUNT(*) FROM users").fetchone()[0] > 0:
            connection.commit()
            return

        admin_username = os.environ.get("ADMIN_USERNAME", "").strip()
        admin_password = os.environ.get("ADMIN_PASSWORD", "")
        user_username = os.environ.get("USER_USERNAME", "").strip()
        user_password = os.environ.get("USER_PASSWORD", "")
        if not all((admin_username, admin_password, user_username, user_password)):
            raise RuntimeError(
                "Database baru membutuhkan ADMIN_USERNAME, ADMIN_PASSWORD, USER_USERNAME, "
                "dan USER_PASSWORD. Atur melalui file .env sesuai README.md."
            )
        if len(admin_password) < 12 or len(user_password) < 12 or len(admin_password) > 256 or len(user_password) > 256:
            raise RuntimeError("Password awal Admin dan User harus minimal 12 karakter.")
        if len(admin_username) > 80 or len(user_username) > 80:
            raise RuntimeError("Username awal maksimal 80 karakter.")
        if admin_password == user_password:
            raise RuntimeError("Password awal Admin dan User harus berbeda.")
        if admin_username.casefold() == user_username.casefold():
            raise RuntimeError("ADMIN_USERNAME dan USER_USERNAME harus berbeda.")

        timestamp = utc_now()
        connection.executemany(
            "INSERT INTO users (username, password_hash, role, created_at) VALUES (?, ?, ?, ?)",
            [
                (admin_username, generate_password_hash(admin_password), "admin", timestamp),
                (user_username, generate_password_hash(user_password), "user", timestamp),
            ],
        )
        connection.commit()
    except Exception:
        connection.rollback()
        raise


def audit_event(event_type, user_id=None, target_type=None, target_id=None):
    connection = get_db()
    connection.execute(
        """INSERT INTO audit_logs (user_id, event_type, target_type, target_id, created_at)
           VALUES (?, ?, ?, ?, ?)""",
        (user_id, event_type, target_type, target_id, utc_now()),
    )
    connection.commit()
