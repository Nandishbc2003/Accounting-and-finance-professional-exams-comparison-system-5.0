"""Optional local SQLite storage. Use only on your own computer.
On public hosting, use workspace export and import instead, because a shared
local database is not private per visitor and may reset.
"""
import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).resolve().parents[1] / "data" / "local.db"

def init_db(path=None):
    path = Path(path) if path else DB_PATH
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as con:
        con.execute("CREATE TABLE IF NOT EXISTS shortlist (course_id TEXT PRIMARY KEY, added_at TEXT DEFAULT CURRENT_TIMESTAMP)")
    return path

def add_shortlist(course_id, path=None):
    path = init_db(path)
    with sqlite3.connect(path) as con:
        con.execute("INSERT OR IGNORE INTO shortlist(course_id) VALUES (?)", (course_id,))

def list_shortlist(path=None):
    path = init_db(path)
    with sqlite3.connect(path) as con:
        return [r[0] for r in con.execute("SELECT course_id FROM shortlist ORDER BY added_at")]

def clear_shortlist(path=None):
    path = init_db(path)
    with sqlite3.connect(path) as con:
        con.execute("DELETE FROM shortlist")
