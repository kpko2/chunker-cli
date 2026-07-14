"""SQLite persistence for emitted chunks."""

import sqlite3
from pathlib import Path

SCHEMA = """
CREATE TABLE IF NOT EXISTS chunks (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    source TEXT NOT NULL,
    chunk_index INTEGER NOT NULL,
    chars INTEGER NOT NULL,
    text TEXT NOT NULL,
    UNIQUE (source, chunk_index)
);
"""


def connect(path):
    """Open or create a chunk database and ensure the schema exists."""
    conn = sqlite3.connect(str(Path(path)))
    conn.row_factory = sqlite3.Row
    conn.executescript(SCHEMA)
    return conn


def save_chunks(conn, source, chunks):
    """Replace stored chunks for source and return the row count."""
    rows = [(source, chunk.index, len(chunk.text), chunk.text) for chunk in chunks]
    with conn:
        conn.execute("DELETE FROM chunks WHERE source = ?", (source,))
        conn.executemany(
            "INSERT INTO chunks (source, chunk_index, chars, text) VALUES (?, ?, ?, ?)",
            rows,
        )
    return len(rows)


def load_chunks(conn, source):
    """Return (chunk_index, chars, text) rows for source in order."""
    cursor = conn.execute(
        "SELECT chunk_index, chars, text FROM chunks WHERE source = ? ORDER BY chunk_index",
        (source,),
    )
    return cursor.fetchall()
