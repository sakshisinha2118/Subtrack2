"""
database.py  -  everything related to SQLite lives in this file.

Two tables are used:
  1. subscriptions : one row for every subscription
  2. budget        : exactly one row that stores the monthly spending limit
"""

import os
import sqlite3
import pandas as pd

# The database file is stored next to this Python file,
# so it works no matter where you start the app from.
DB_NAME = os.path.join(os.path.dirname(os.path.abspath(__file__)), "subtrack.db")

def get_connection():
    """Open a connection to the SQLite database file."""
    return sqlite3.connect(DB_NAME)


def create_tables():
    """Create both tables if they do not exist yet (safe to call every time)."""
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
        CREATE TABLE IF NOT EXISTS subscriptions (
            id            INTEGER PRIMARY KEY AUTOINCREMENT,
            name          TEXT NOT NULL,
            category      TEXT NOT NULL,
            amount        REAL NOT NULL,
            billing_cycle TEXT NOT NULL,
            start_date    TEXT NOT NULL,
            renewal_date  TEXT NOT NULL,
            status        TEXT NOT NULL
        )
    """)

    cur.execute("""
        CREATE TABLE IF NOT EXISTS budget (
            id            INTEGER PRIMARY KEY,
            monthly_limit REAL NOT NULL
        )
    """)

    # Make sure the single budget row exists (starts at 0 = not set yet).
    cur.execute("INSERT OR IGNORE INTO budget (id, monthly_limit) VALUES (1, 0)")

    conn.commit()
    conn.close()


# ---------------------------------------------------------------- CREATE
def add_subscription(name, category, amount, billing_cycle,
                     start_date, renewal_date, status):
    """Insert a new subscription row. Dates are saved as text (YYYY-MM-DD)."""
    conn = get_connection()
    conn.execute(
        """INSERT INTO subscriptions
           (name, category, amount, billing_cycle, start_date, renewal_date, status)
           VALUES (?, ?, ?, ?, ?, ?, ?)""",
        (name, category, amount, billing_cycle,
         str(start_date), str(renewal_date), status),
    )
    conn.commit()
    conn.close()


# ------------------------------------------------------------------ READ
def get_all_subscriptions():
    """Return all subscriptions as a Pandas DataFrame (newest first)."""
    conn = get_connection()
    df = pd.read_sql_query("SELECT * FROM subscriptions ORDER BY id DESC", conn)
    conn.close()
    return df


# ---------------------------------------------------------------- UPDATE
def update_subscription(sub_id, name, category, amount, billing_cycle,
                        start_date, renewal_date, status):
    """Change all details of one subscription."""
    conn = get_connection()
    conn.execute(
        """UPDATE subscriptions
           SET name = ?, category = ?, amount = ?, billing_cycle = ?,
               start_date = ?, renewal_date = ?, status = ?
           WHERE id = ?""",
        (name, category, amount, billing_cycle,
         str(start_date), str(renewal_date), status, sub_id),
    )
    conn.commit()
    conn.close()


def update_status(sub_id, status):
    """Change only the status (Active / Inactive) of one subscription."""
    conn = get_connection()
    conn.execute("UPDATE subscriptions SET status = ? WHERE id = ?", (status, sub_id))
    conn.commit()
    conn.close()


# ---------------------------------------------------------------- DELETE
def delete_subscription(sub_id):
    """Permanently remove one subscription."""
    conn = get_connection()
    conn.execute("DELETE FROM subscriptions WHERE id = ?", (sub_id,))
    conn.commit()
    conn.close()


# ----------------------------------------------------------------- BUDGET
def get_budget():
    """Return the saved monthly budget (0.0 if never set)."""
    conn = get_connection()
    row = conn.execute("SELECT monthly_limit FROM budget WHERE id = 1").fetchone()
    conn.close()
    return float(row[0]) if row else 0.0


def save_budget(monthly_limit):
    """Save the monthly budget so it is still there after a restart."""
    conn = get_connection()
    conn.execute("UPDATE budget SET monthly_limit = ? WHERE id = 1", (monthly_limit,))
    conn.commit()
    conn.close()
