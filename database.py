"""Data storage layer for SQLite leads and CSV chat activity."""

from __future__ import annotations

import csv
import sqlite3
from datetime import datetime
from pathlib import Path


import pandas as pd

BASE_DIR = Path(__file__).resolve().parent
DEFAULT_DB_PATH = BASE_DIR / "leads.db"
DEFAULT_CHAT_CSV = BASE_DIR / "chat_history.csv"

CHAT_HEADERS = ["timestamp", "role", "message", "intent"]
LEAD_STATUSES = ("New", "Contacted", "Enrolled")


def init_db(db_path: Path | str = DEFAULT_DB_PATH) -> None:
    """Initialize SQLite database and apply lightweight schema migrations."""
    path = Path(db_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    with sqlite3.connect(path) as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS leads (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                phone TEXT NOT NULL,
                email TEXT NOT NULL,
                course TEXT NOT NULL,
                message TEXT,
                created_at TEXT NOT NULL,
                priority TEXT DEFAULT 'Warm',
                status TEXT DEFAULT 'New'
            )
            """
        )
        existing_cols = {
            row[1] for row in conn.execute("PRAGMA table_info(leads)").fetchall()
        }
        if "priority" not in existing_cols:
            conn.execute("ALTER TABLE leads ADD COLUMN priority TEXT DEFAULT 'Warm'")
        if "status" not in existing_cols:
            conn.execute("ALTER TABLE leads ADD COLUMN status TEXT DEFAULT 'New'")
        conn.commit()


def save_lead(
    name: str,
    phone: str,
    email: str,
    course: str,
    message: str = "",
    priority: str = "Warm",
    status: str = "New",
    db_path: Path | str = DEFAULT_DB_PATH,
) -> int:
    """Insert a validated lead into SQLite and return the created row ID."""
    init_db(db_path)
    created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            """
            INSERT INTO leads (name, phone, email, course, message, created_at, priority, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (
                name.strip(),
                phone.strip(),
                email.strip(),
                course.strip(),
                message.strip(),
                created_at,
                priority,
                status,
            ),
        )
        conn.commit()
        return int(cursor.lastrowid)


def update_lead_status(
    lead_id: int,
    status: str,
    db_path: Path | str = DEFAULT_DB_PATH,
) -> bool:
    """Update the CRM status of a saved lead."""
    if status not in LEAD_STATUSES:
        raise ValueError(f"Unsupported status: {status}")
    init_db(db_path)
    with sqlite3.connect(db_path) as conn:
        cursor = conn.execute(
            "UPDATE leads SET status = ? WHERE id = ?",
            (status, int(lead_id)),
        )
        conn.commit()
        return cursor.rowcount > 0


def get_all_leads(db_path: Path | str = DEFAULT_DB_PATH) -> pd.DataFrame:
    """Return all saved leads ordered from newest to oldest."""
    init_db(db_path)
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql_query(
            """
            SELECT id, name, phone, email, course, priority, status, message, created_at
            FROM leads
            ORDER BY id DESC
            """,
            conn,
        )
    return df


def get_leads_count(db_path: Path | str = DEFAULT_DB_PATH) -> int:
    """Return total number of captured leads."""
    init_db(db_path)
    with sqlite3.connect(db_path) as conn:
        row = conn.execute("SELECT COUNT(*) FROM leads").fetchone()
    return int(row[0]) if row else 0


def get_leads_by_course(db_path: Path | str = DEFAULT_DB_PATH) -> pd.DataFrame:
    """Return lead counts grouped by interested course."""
    init_db(db_path)
    with sqlite3.connect(db_path) as conn:
        df = pd.read_sql_query(
            """
            SELECT course, COUNT(*) AS lead_count
            FROM leads
            GROUP BY course
            ORDER BY lead_count DESC, course ASC
            """,
            conn,
        )
    return df


def ensure_chat_csv(csv_path: Path | str = DEFAULT_CHAT_CSV) -> Path:
    """Create the chat history CSV with headers if missing or empty."""
    path = Path(csv_path)
    path.parent.mkdir(parents=True, exist_ok=True)
    if not path.exists() or path.stat().st_size == 0:
        with path.open("w", newline="", encoding="utf-8") as handle:
            writer = csv.writer(handle)
            writer.writerow(CHAT_HEADERS)
    return path


def log_chat_message(
    role: str,
    message: str,
    intent: str = "general",
    csv_path: Path | str = DEFAULT_CHAT_CSV,
) -> None:
    """Append a single chat message to chat_history.csv."""
    path = ensure_chat_csv(csv_path)
    timestamp = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    with path.open("a", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle)
        writer.writerow([timestamp, role, message, intent])


def get_chat_history(csv_path: Path | str = DEFAULT_CHAT_CSV) -> pd.DataFrame:
    """Read chat history CSV into a DataFrame."""
    path = ensure_chat_csv(csv_path)
    try:
        return pd.read_csv(path)
    except pd.errors.EmptyDataError:
        return pd.DataFrame(columns=CHAT_HEADERS)


def get_chat_activity_count(csv_path: Path | str = DEFAULT_CHAT_CSV) -> int:
    """Return total number of logged chat messages."""
    df = get_chat_history(csv_path)
    return int(len(df))


def get_chat_intent_counts(csv_path: Path | str = DEFAULT_CHAT_CSV) -> pd.DataFrame:
    """Return user message counts grouped by detected intent."""
    df = get_chat_history(csv_path)
    if df.empty or "intent" not in df.columns:
        return pd.DataFrame(columns=["intent", "count"])
    user_df = df[df["role"] == "user"] if "role" in df.columns else df
    if user_df.empty:
        return pd.DataFrame(columns=["intent", "count"])
    counts = (
        user_df["intent"]
        .fillna("general")
        .value_counts()
        .rename_axis("intent")
        .reset_index(name="count")
    )
    return counts
