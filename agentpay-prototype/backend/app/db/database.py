import json
import sqlite3
from pathlib import Path
from contextlib import contextmanager
from app.core.config import DATABASE_URL

def db_path():
    prefix = "sqlite:///"
    if not DATABASE_URL.startswith(prefix):
        raise RuntimeError("MVP currently supports SQLite; set DATABASE_URL=sqlite:///./agentpay.db")
    raw = DATABASE_URL[len(prefix):]
    if raw == ":memory:":
        return raw
    return str((Path(__file__).resolve().parents[3] / raw).resolve()) if raw.startswith("./") else raw

DB_PATH = db_path()

@contextmanager
def connect():
    c = sqlite3.connect(DB_PATH, check_same_thread=False)
    c.row_factory = sqlite3.Row
    try:
        yield c
        c.commit()
    finally:
        c.close()

def init_db():
    if DB_PATH != ":memory:":
        Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
    with connect() as c:
        c.execute("CREATE TABLE IF NOT EXISTS purchases(id TEXT PRIMARY KEY,status TEXT NOT NULL,data TEXT NOT NULL,created_at TEXT NOT NULL,updated_at TEXT NOT NULL)")
        c.execute("CREATE TABLE IF NOT EXISTS audit_events(id TEXT PRIMARY KEY,event TEXT NOT NULL,purchase_id TEXT,detail TEXT NOT NULL,at TEXT NOT NULL)")

def save_purchase(r):
    with connect() as c:
        c.execute(
            "INSERT INTO purchases VALUES(?,?,?,?,?) ON CONFLICT(id) DO UPDATE SET status=excluded.status,data=excluded.data,updated_at=excluded.updated_at",
            (r["id"], r["status"], json.dumps(r), r["created_at"], r["updated_at"]),
        )

def get_purchase(pid):
    with connect() as c:
        row = c.execute("SELECT data FROM purchases WHERE id=?", (pid,)).fetchone()
    return json.loads(row["data"]) if row else None

def list_purchases(limit=50):
    with connect() as c:
        rows = c.execute("SELECT data FROM purchases ORDER BY created_at DESC LIMIT ?", (limit,)).fetchall()
    return [json.loads(x["data"]) for x in rows]

def add_audit(e):
    with connect() as c:
        c.execute(
            "INSERT INTO audit_events VALUES(?,?,?,?,?)",
            (e["id"], e["event"], e.get("purchase_id"), e["detail"], e["at"]),
        )

def list_audit(limit=50):
    with connect() as c:
        rows = c.execute("SELECT * FROM audit_events ORDER BY at DESC LIMIT ?", (limit,)).fetchall()
    return [dict(x) for x in rows]
