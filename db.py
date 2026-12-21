import sqlite3
from pathlib import Path

DB_PATH = Path(__file__).parent / "railpulse.db"


def get_conn() -> sqlite3.Connection:
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db() -> None:
    with get_conn() as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS live_delays (
                trip_id TEXT PRIMARY KEY,
                delay_min INTEGER NOT NULL,
                updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)


def get_live_delays() -> dict[str, int]:
    with get_conn() as conn:
        rows = conn.execute("SELECT trip_id, delay_min FROM live_delays").fetchall()
        return {row["trip_id"]: row["delay_min"] for row in rows}


def set_live_delay(trip_id: str, delay_min: int) -> None:
    with get_conn() as conn:
        if delay_min <= 0:
            conn.execute("DELETE FROM live_delays WHERE trip_id = ?", (trip_id,))
        else:
            conn.execute("""
                INSERT INTO live_delays (trip_id, delay_min, updated_at)
                VALUES (?, ?, CURRENT_TIMESTAMP)
                ON CONFLICT(trip_id) DO UPDATE SET
                    delay_min = excluded.delay_min,
                    updated_at = CURRENT_TIMESTAMP
            """, (trip_id, delay_min))


def clear_live_delays() -> None:
    with get_conn() as conn:
        conn.execute("DELETE FROM live_delays")