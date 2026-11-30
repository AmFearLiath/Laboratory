"""Small SQLite persistence layer for local projects and experiment definitions.

Only Laboratory's own application services access this database. Simulated
agents never receive a database handle or persistence capability.
"""
import json
import sqlite3
from pathlib import Path
from typing import Any

from laboratory.settings import get_settings


def database_path() -> Path:
    """Resolve the configured local database path and create its parent."""
    path = Path(get_settings().database_path).expanduser().resolve()
    path.parent.mkdir(parents=True, exist_ok=True)
    return path


def connect() -> sqlite3.Connection:
    """Open a short-lived SQLite connection with row mapping enabled."""
    connection = sqlite3.connect(database_path())
    connection.row_factory = sqlite3.Row
    connection.execute("PRAGMA foreign_keys = ON")
    return connection


def initialize_database() -> None:
    """Create the version-one local schema if it does not yet exist."""
    with connect() as db:
        db.executescript("""
        CREATE TABLE IF NOT EXISTS projects (
            id TEXT PRIMARY KEY, name TEXT NOT NULL, description TEXT NOT NULL DEFAULT '',
            config_json TEXT NOT NULL, created_at TEXT NOT NULL, updated_at TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS experiments (
            id TEXT PRIMARY KEY, project_id TEXT, name TEXT NOT NULL,
            description TEXT NOT NULL DEFAULT '', config_json TEXT NOT NULL,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
            FOREIGN KEY(project_id) REFERENCES projects(id) ON DELETE SET NULL
        );
        CREATE TABLE IF NOT EXISTS runs (
            id TEXT PRIMARY KEY, experiment_id TEXT NOT NULL, status TEXT NOT NULL,
            seed INTEGER NOT NULL, state_json TEXT NOT NULL, events_json TEXT NOT NULL,
            created_at TEXT NOT NULL, updated_at TEXT NOT NULL,
            FOREIGN KEY(experiment_id) REFERENCES experiments(id) ON DELETE CASCADE
        );
        """)


def list_records(table: str) -> list[dict[str, Any]]:
    """List records from the fixed internal table allowlist."""
    if table not in {"projects", "experiments", "runs"}:
        raise ValueError("Unsupported table.")
    with connect() as db:
        rows = db.execute(f"SELECT * FROM {table} ORDER BY created_at DESC").fetchall()
    return [dict(row) for row in rows]


def get_record(table: str, record_id: str) -> dict[str, Any] | None:
    """Fetch one record from the fixed internal table allowlist."""
    if table not in {"projects", "experiments", "runs"}:
        raise ValueError("Unsupported table.")
    with connect() as db:
        row = db.execute(f"SELECT * FROM {table} WHERE id = ?", (record_id,)).fetchone()
    return dict(row) if row else None


def save_record(table: str, record: dict[str, Any]) -> None:
    """Insert or replace a validated application-owned record."""
    if table not in {"projects", "experiments", "runs"}:
        raise ValueError("Unsupported table.")
    columns = list(record)
    values = [json.dumps(value) if isinstance(value, (dict, list)) else value
              for value in record.values()]
    placeholders = ", ".join("?" for _ in columns)
    names = ", ".join(columns)
    updates = ", ".join(f"{name}=excluded.{name}" for name in columns if name != "id")
    with connect() as db:
        db.execute(
            f"INSERT INTO {table} ({names}) VALUES ({placeholders}) "
            f"ON CONFLICT(id) DO UPDATE SET {updates}",
            values,
        )


def decode_record(record: dict[str, Any], json_fields: tuple[str, ...]) -> dict[str, Any]:
    """Decode known JSON columns without interpreting arbitrary values."""
    result = dict(record)
    for field in json_fields:
        if field in result and isinstance(result[field], str):
            result[field] = json.loads(result[field])
    return result
