"""
database.py — SQLite database setup and all DB operations
"""

import sqlite3
import csv
from datetime import datetime

DB_FILE = "attendance.db"


def get_connection():
    conn = sqlite3.connect(DB_FILE, check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    c = conn.cursor()

    c.execute("""
        CREATE TABLE IF NOT EXISTS persons (
            id        INTEGER PRIMARY KEY AUTOINCREMENT,
            name      TEXT    NOT NULL UNIQUE,
            added_on  TEXT    NOT NULL
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS attendance (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            person_id  INTEGER NOT NULL,
            name       TEXT    NOT NULL,
            date       TEXT    NOT NULL,
            time       TEXT    NOT NULL,
            status     TEXT    DEFAULT 'Present',
            FOREIGN KEY (person_id) REFERENCES persons(id)
        )
    """)

    c.execute("""
        CREATE TABLE IF NOT EXISTS unknown_alerts (
            id         INTEGER PRIMARY KEY AUTOINCREMENT,
            detected_at TEXT NOT NULL,
            snapshot_path TEXT
        )
    """)

    conn.commit()
    conn.close()
    print("[DB] Database initialised.")


def log_attendance(name: str):
    """Log attendance — only once per person per day."""
    conn = get_connection()
    c = conn.cursor()

    now   = datetime.now()
    date  = now.strftime("%Y-%m-%d")
    time  = now.strftime("%H:%M:%S")

    c.execute("SELECT id FROM persons WHERE name = ?", (name,))
    row = c.fetchone()
    if not row:
        c.execute("INSERT INTO persons (name, added_on) VALUES (?, ?)",
                  (name, now.strftime("%Y-%m-%d %H:%M:%S")))
        person_id = c.lastrowid
    else:
        person_id = row["id"]

    c.execute("""
        SELECT id FROM attendance
        WHERE person_id = ? AND date = ?
    """, (person_id, date))

    if not c.fetchone():
        c.execute("""
            INSERT INTO attendance (person_id, name, date, time, status)
            VALUES (?, ?, ?, ?, 'Present')
        """, (person_id, name, date, time))
        conn.commit()
        conn.close()
        return True   # newly logged
    conn.close()
    return False      # already logged today


def log_unknown(snapshot_path: str = None):
    conn = get_connection()
    c = conn.cursor()
    detected_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    c.execute("INSERT INTO unknown_alerts (detected_at, snapshot_path) VALUES (?, ?)",
              (detected_at, snapshot_path))
    conn.commit()
    conn.close()


def get_today_attendance():
    conn = get_connection()
    c = conn.cursor()
    today = datetime.now().strftime("%Y-%m-%d")
    c.execute("SELECT * FROM attendance WHERE date = ? ORDER BY time DESC", (today,))
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_all_attendance():
    conn = get_connection()
    c = conn.cursor()
    c.execute("SELECT * FROM attendance ORDER BY date DESC, time DESC")
    rows = [dict(r) for r in c.fetchall()]
    conn.close()
    return rows


def get_stats():
    conn = get_connection()
    c = conn.cursor()
    today = datetime.now().strftime("%Y-%m-%d")

    c.execute("SELECT COUNT(*) as cnt FROM attendance WHERE date = ?", (today,))
    today_count = c.fetchone()["cnt"]

    c.execute("SELECT COUNT(DISTINCT name) as cnt FROM attendance")
    total_persons = c.fetchone()["cnt"]

    c.execute("SELECT COUNT(*) as cnt FROM unknown_alerts")
    unknown_alerts = c.fetchone()["cnt"]

    conn.close()
    return {
        "today_count":    today_count,
        "total_persons":  total_persons,
        "unknown_alerts": unknown_alerts,
    }


def export_to_csv(filepath: str = "attendance_export.csv"):
    rows = get_all_attendance()
    if not rows:
        return False
    with open(filepath, "w", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=rows[0].keys())
        writer.writeheader()
        writer.writerows(rows)
    return True
