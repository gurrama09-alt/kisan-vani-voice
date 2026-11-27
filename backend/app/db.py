import json
import sqlite3
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any, Optional

from app.config import settings


def get_connection() -> sqlite3.Connection:
    db_file = Path(settings.db_path)
    db_file.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_file), check_same_thread=False)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    """Create SQLite tables for 6-hour price cache and query history."""
    with get_connection() as conn:
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS price_cache (
                cache_key TEXT PRIMARY KEY,
                payload_json TEXT NOT NULL,
                fetched_at TEXT NOT NULL
            )
            """
        )
        conn.execute(
            """
            CREATE TABLE IF NOT EXISTS query_history (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                raw_query TEXT NOT NULL,
                crop TEXT NOT NULL,
                market TEXT NOT NULL,
                state TEXT NOT NULL,
                language TEXT NOT NULL,
                modal_price REAL NOT NULL,
                advice_action TEXT NOT NULL,
                created_at TEXT NOT NULL
            )
            """
        )
        conn.commit()


def get_cached_price(cache_key: str, ttl_hours: int = 6) -> Optional[dict[str, Any]]:
    """Return cached live API response if younger than ttl_hours, else None."""
    init_db()
    with get_connection() as conn:
        row = conn.execute(
            "SELECT payload_json, fetched_at FROM price_cache WHERE cache_key = ?",
            (cache_key,),
        ).fetchone()
    if not row:
        return None
    try:
        fetched_at = datetime.fromisoformat(row["fetched_at"])
        if fetched_at.tzinfo is None:
            fetched_at = fetched_at.replace(tzinfo=timezone.utc)
        if datetime.now(timezone.utc) - fetched_at > timedelta(hours=ttl_hours):
            return None
        return json.loads(row["payload_json"])
    except (ValueError, json.JSONDecodeError):
        return None


def set_cached_price(cache_key: str, payload: dict[str, Any]) -> None:
    """Upsert a price lookup payload into the SQLite cache."""
    init_db()
    now_iso = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO price_cache (cache_key, payload_json, fetched_at)
            VALUES (?, ?, ?)
            ON CONFLICT(cache_key) DO UPDATE SET
                payload_json = excluded.payload_json,
                fetched_at = excluded.fetched_at
            """,
            (cache_key, json.dumps(payload), now_iso),
        )
        conn.commit()


def add_query_history(
    raw_query: str,
    crop: str,
    market: str,
    state: str,
    language: str,
    modal_price: float,
    advice_action: str,
) -> None:
    """Persist a successful price query into history."""
    init_db()
    now_iso = datetime.now(timezone.utc).isoformat()
    with get_connection() as conn:
        conn.execute(
            """
            INSERT INTO query_history (
                raw_query, crop, market, state, language, modal_price, advice_action, created_at
            ) VALUES (?, ?, ?, ?, ?, ?, ?, ?)
            """,
            (raw_query, crop, market, state, language, modal_price, advice_action, now_iso),
        )
        conn.commit()


def get_recent_history(limit: int = 10) -> list[dict[str, Any]]:
    """Return the latest N queries ordered newest-first."""
    init_db()
    with get_connection() as conn:
        rows = conn.execute(
            """
            SELECT id, raw_query, crop, market, state, language, modal_price, advice_action, created_at
            FROM query_history
            ORDER BY id DESC
            LIMIT ?
            """,
            (limit,),
        ).fetchall()
    return [dict(row) for row in rows]
