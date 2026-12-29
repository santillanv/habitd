import os
import sqlite3
from datetime import date, datetime, timedelta
from pathlib import Path
from zoneinfo import ZoneInfo

TZ = ZoneInfo("America/Mexico_City")
DB_PATH = Path(os.environ.get("HABITD_DB", "data/habitd.db"))

SCHEMA = """
CREATE TABLE IF NOT EXISTS meals (
    id          INTEGER PRIMARY KEY,
    eaten_at    TEXT NOT NULL,
    description TEXT NOT NULL,
    created_at  TEXT NOT NULL
)
"""


def connect(path: Path = DB_PATH) -> sqlite3.Connection:
    path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(path)
    conn.row_factory = sqlite3.Row
    conn.execute(SCHEMA)
    return conn


def add_meal(conn: sqlite3.Connection, description: str, eaten_at: datetime) -> None:
    now = datetime.now(TZ)
    with conn:
        conn.execute(
            "INSERT INTO meals (eaten_at, description, created_at) VALUES (?, ?, ?)",
            (
                eaten_at.isoformat(timespec="minutes"),
                description,
                now.isoformat(timespec="seconds"),
            ),
        )


def meals_on(conn: sqlite3.Connection, day: date) -> list[sqlite3.Row]:
    next_day = day + timedelta(days=1)
    return conn.execute(
        "SELECT * FROM meals WHERE eaten_at >= ? AND eaten_at < ? ORDER BY eaten_at",
        (day.isoformat(), next_day.isoformat()),
    ).fetchall()


def get_meal(conn: sqlite3.Connection, meal_id: int) -> sqlite3.Row | None:
    return conn.execute("SELECT * FROM meals WHERE id = ?", (meal_id,)).fetchone()


def update_meal(
    conn: sqlite3.Connection, meal_id: int, description: str, eaten_at: datetime
) -> None:
    with conn:
        conn.execute(
            "UPDATE meals SET eaten_at = ?, description = ? WHERE id = ?",
            (eaten_at.isoformat(timespec="minutes"), description, meal_id),
        )


def delete_meal(conn: sqlite3.Connection, meal_id: int) -> None:
    with conn:
        conn.execute(
            "DELETE FROM meals WHERE id = ?",
            (meal_id,),
        )
