import sqlite3
import os
from config import DATABASE_PATH


def get_connection():
    """Open a connection to the SQLite database.
    row_factory lets us access columns by name, e.g. row['name'].
    """
    conn = sqlite3.connect(DATABASE_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")
    return conn


def init_db():
    """Create all tables from schema.sql if they don't exist yet."""
    schema_path = os.path.join(os.path.dirname(__file__), "schema.sql")
    conn = get_connection()
    with open(schema_path, "r") as f:
        conn.executescript(f.read())
    conn.commit()
    conn.close()


def query(sql, params=(), one=False):
    """Run a SELECT query. Returns a list of rows, or a single row if one=True."""
    conn = get_connection()
    cur = conn.execute(sql, params)
    rows = cur.fetchall()
    conn.close()
    if one:
        return rows[0] if rows else None
    return rows


def execute(sql, params=()):
    """Run an INSERT/UPDATE/DELETE. Returns the new row's id (for INSERTs)."""
    conn = get_connection()
    cur = conn.execute(sql, params)
    conn.commit()
    new_id = cur.lastrowid
    conn.close()
    return new_id
