"""Tests for SQLAlchemy persistence using an isolated SQLite test database."""
import pytest

from laboratory.storage import get_record, initialize_database, list_records, save_record


def test_database_schema_and_project_crud() -> None:
    initialize_database()
    record = {
        "id": "project-1",
        "name": "Research",
        "description": "Test project",
        "config_json": "{}",
        "created_at": "2026-01-01T00:00:00+00:00",
        "updated_at": "2026-01-01T00:00:00+00:00",
    }
    save_record("projects", record)
    assert get_record("projects", "project-1")["name"] == "Research"
    assert list_records("projects")[0]["id"] == "project-1"


def test_save_record_updates_existing_record() -> None:
    initialize_database()
    record = {
        "id": "project-2",
        "name": "Before",
        "description": "",
        "config_json": "{}",
        "created_at": "2026-01-01T00:00:00+00:00",
        "updated_at": "2026-01-01T00:00:00+00:00",
    }
    save_record("projects", record)
    record["name"] = "After"
    save_record("projects", record)
    assert get_record("projects", "project-2")["name"] == "After"


def test_unknown_table_is_rejected() -> None:
    with pytest.raises(ValueError, match="Unsupported table"):
        list_records("users")
