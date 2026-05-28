import json
import sqlite3
from app.config import DB_PATH


def get_connection():
    return sqlite3.connect(DB_PATH)


def init_db():
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    CREATE TABLE IF NOT EXISTS quotes_history (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts TEXT NOT NULL,
        symbol TEXT NOT NULL,
        display_name TEXT NOT NULL,
        price REAL NOT NULL,
        change_percent REAL NOT NULL,
        direction TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS macro_snapshots (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts TEXT NOT NULL,
        macro_score REAL NOT NULL,
        regime TEXT NOT NULL,
        xau_bias TEXT NOT NULL,
        payload TEXT NOT NULL
    )
    """)

    cur.execute("""
    CREATE TABLE IF NOT EXISTS alerts_log (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        ts TEXT NOT NULL,
        level TEXT NOT NULL,
        title TEXT NOT NULL,
        symbol TEXT,
        payload TEXT NOT NULL
    )
    """)

    conn.commit()
    conn.close()


def save_quotes_batch(_repository, quotes, ts):
    conn = get_connection()
    cur = conn.cursor()

    for q in quotes:
        cur.execute("""
        INSERT INTO quotes_history (ts, symbol, display_name, price, change_percent, direction)
        VALUES (?, ?, ?, ?, ?, ?)
        """, (
            ts,
            q["symbol"],
            q["display_name"],
            q["price"],
            q["change_percent"],
            q["direction"],
        ))

    conn.commit()
    conn.close()


def save_snapshot(_repository, snapshot):
    conn = get_connection()
    cur = conn.cursor()

    cur.execute("""
    INSERT INTO macro_snapshots (ts, macro_score, regime, xau_bias, payload)
    VALUES (?, ?, ?, ?, ?)
    """, (
        snapshot["updated_at"],
        snapshot["macro_score"],
        snapshot["regime"],
        snapshot["xau_bias"],
        json.dumps(snapshot, ensure_ascii=False),
    ))

    conn.commit()
    conn.close()


def save_alerts(_repository, alerts, ts):
    if not alerts:
        return

    conn = get_connection()
    cur = conn.cursor()

    for alert in alerts:
        cur.execute("""
        INSERT INTO alerts_log (ts, level, title, symbol, payload)
        VALUES (?, ?, ?, ?, ?)
        """, (
            ts,
            alert.get("level", "baixo"),
            alert.get("title", ""),
            alert.get("symbol"),
            json.dumps(alert, ensure_ascii=False),
        ))

    conn.commit()
    conn.close()