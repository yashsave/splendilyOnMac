import os
import sqlite3

from werkzeug.security import generate_password_hash

DB_PATH = os.path.join(os.path.dirname(__file__), '..', 'expense_tracker.db')


def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    conn = get_db()
    conn.executescript("""
        CREATE TABLE IF NOT EXISTS users (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT    NOT NULL,
            email         TEXT    NOT NULL UNIQUE,
            password_hash TEXT    NOT NULL,
            created_at    TEXT    DEFAULT (datetime('now'))
        );

        CREATE TABLE IF NOT EXISTS expenses (
            id          INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id     INTEGER NOT NULL REFERENCES users(id),
            amount      REAL    NOT NULL,
            category    TEXT    NOT NULL,
            description TEXT,
            date        TEXT    NOT NULL,
            created_at  TEXT    DEFAULT (datetime('now'))
        );
    """)
    conn.commit()
    conn.close()


def seed_db():
    conn = get_db()

    if conn.execute("SELECT COUNT(*) FROM users").fetchone()[0] > 0:
        conn.close()
        return

    users = [
        ("Alice Chen",  "alice@example.com", generate_password_hash("password123", method="pbkdf2:sha256")),
        ("Bob Sharma",  "bob@example.com",   generate_password_hash("password123", method="pbkdf2:sha256")),
    ]
    conn.executemany(
        "INSERT INTO users (name, email, password_hash) VALUES (?, ?, ?)",
        users,
    )

    alice_id = conn.execute("SELECT id FROM users WHERE email = 'alice@example.com'").fetchone()[0]
    bob_id   = conn.execute("SELECT id FROM users WHERE email = 'bob@example.com'").fetchone()[0]

    expenses = [
        (alice_id, 120.00, "Bills",     "Electricity bill",   "2026-05-01"),
        (alice_id,  18.50, "Food",      "Grocery run",        "2026-05-03"),
        (alice_id,  45.00, "Health",    "Pharmacy",           "2026-05-06"),
        (bob_id,    55.00, "Transport", "Monthly bus pass",   "2026-05-01"),
        (bob_id,    32.00, "Food",      "Restaurant dinner",  "2026-05-05"),
        (bob_id,   200.00, "Bills",     "Internet + phone",   "2026-05-07"),
    ]
    conn.executemany(
        "INSERT INTO expenses (user_id, amount, category, description, date) VALUES (?, ?, ?, ?, ?)",
        expenses,
    )

    conn.commit()
    conn.close()
