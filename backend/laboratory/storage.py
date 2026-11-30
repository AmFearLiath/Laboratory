"""SQLAlchemy persistence for Laboratory projects and experiment data.

Only Laboratory's application services access this database. Simulated agents
never receive a database handle or persistence capability.
"""
import json
from functools import lru_cache
from typing import Any

from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine, URL, make_url
from sqlalchemy.exc import OperationalError, SQLAlchemyError

from laboratory.settings import get_settings


# SQL identifiers cannot be bound as query parameters. Keep both table names
# and column names restricted to this application-owned allowlist.
_TABLE_COLUMNS: dict[str, tuple[str, ...]] = {
    "projects": (
        "id", "name", "description", "config_json", "created_at", "updated_at",
    ),
    "experiments": (
        "id", "project_id", "name", "description", "config_json",
        "created_at", "updated_at",
    ),
    "runs": (
        "id", "experiment_id", "status", "seed", "state_json", "events_json",
        "created_at", "updated_at",
    ),
}


@lru_cache(maxsize=1)
def get_engine() -> Engine:
    """Create and cache the configured SQLAlchemy engine."""
    settings = get_settings()

    if settings.database_url:
        database_url = settings.database_url
    else:
        database_url = URL.create(
            drivername="mysql+pymysql",
            username=settings.database_user,
            password=settings.database_password.get_secret_value(),
            host=settings.database_host,
            port=settings.database_port,
            database=settings.database_name,
            query={"charset": "utf8mb4"},
        )

    parsed_url = make_url(database_url) if isinstance(database_url, str) else database_url
    connect_args = (
        {"check_same_thread": False}
        if parsed_url.get_backend_name() == "sqlite"
        else {}
    )
    return create_engine(
        database_url,
        pool_pre_ping=True,
        connect_args=connect_args,
    )


def _configured_database_url() -> URL:
    """Return the parsed database URL from the active configuration."""
    settings = get_settings()
    if settings.database_url:
        return make_url(settings.database_url)
    return URL.create(
        drivername="mysql+pymysql",
        username=settings.database_user,
        password=settings.database_password.get_secret_value(),
        host=settings.database_host,
        port=settings.database_port,
        database=settings.database_name,
        query={"charset": "utf8mb4"},
    )


def _is_unknown_database(error: OperationalError) -> bool:
    """Check for MySQL/MariaDB error 1049 without matching localized text."""
    original = error.orig
    return bool(original.args) and original.args[0] == 1049


def ensure_database_exists() -> None:
    """Create the configured MySQL database if it is missing and privileges allow.

    Existing databases only need normal connection privileges. CREATE DATABASE
    permission is required only when the configured database does not exist.
    SQLite databases are created automatically by SQLite and need no extra step.
    """
    database_url = _configured_database_url()
    if database_url.get_backend_name() == "sqlite":
        return
    if database_url.get_backend_name() != "mysql":
        raise RuntimeError(
            f"Automatic database creation is not supported for "
            f"'{database_url.get_backend_name()}'."
        )

    # First try the normal connection. This avoids requiring CREATE DATABASE
    # privileges when the database already exists.
    probe_engine = create_engine(database_url, pool_pre_ping=True)
    try:
        with probe_engine.connect():
            return
    except OperationalError as error:
        if not _is_unknown_database(error):
            raise RuntimeError(
                "Laboratory could not connect to the configured MySQL database. "
                "Check that MySQL is running and verify the host, port, username "
                "and password in your .env file."
            ) from error
    finally:
        probe_engine.dispose()

    # The database is missing. Connect to the server without selecting a
    # database, then create it using dialect-safe identifier quoting.
    # Build a fresh server-level URL without a database component.
    # Using URL.set() here can retain unexpected URL state from a custom
    # LAB_DATABASE_URL; constructing it explicitly guarantees no schema is
    # selected during the CREATE DATABASE connection.
    server_url = URL.create(
        drivername=database_url.drivername,
        username=database_url.username,
        password=database_url.password,
        host=database_url.host,
        port=database_url.port,
        query={
            key: value
            for key, value in database_url.query.items()
            if key.lower() != "database"
        },
    )
    server_engine = create_engine(server_url, pool_pre_ping=True)
    database_name = database_url.database
    if not database_name:
        server_engine.dispose()
        raise RuntimeError(
            "No database name is configured. Set LAB_DATABASE_NAME or include "
            "a database name in LAB_DATABASE_URL."
        )

    try:
        quoted_name = server_engine.dialect.identifier_preparer.quote(database_name)
        with server_engine.begin() as connection:
            connection.execute(text(
                f"CREATE DATABASE IF NOT EXISTS {quoted_name} "
                "CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"
            ))
    except SQLAlchemyError as error:
        raise RuntimeError(
            f"The MySQL database '{database_name}' does not exist and Laboratory "
            "could not create it. The configured user needs the MySQL CREATE "
            "privilege. Grant that privilege or create the database manually; "
            "then restart Laboratory."
        ) from error
    finally:
        server_engine.dispose()


def initialize_database() -> None:
    """Ensure the database exists, then create Laboratory's application tables."""
    ensure_database_exists()
    statements = (
        """
        CREATE TABLE IF NOT EXISTS projects (
            id VARCHAR(36) PRIMARY KEY,
            name VARCHAR(100) NOT NULL,
            description TEXT NOT NULL,
            config_json LONGTEXT NOT NULL,
            created_at VARCHAR(40) NOT NULL,
            updated_at VARCHAR(40) NOT NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS experiments (
            id VARCHAR(36) PRIMARY KEY,
            project_id VARCHAR(36) NULL,
            name VARCHAR(100) NOT NULL,
            description TEXT NOT NULL,
            config_json LONGTEXT NOT NULL,
            created_at VARCHAR(40) NOT NULL,
            updated_at VARCHAR(40) NOT NULL,
            CONSTRAINT fk_experiments_project
                FOREIGN KEY (project_id) REFERENCES projects(id) ON DELETE SET NULL
        )
        """,
        """
        CREATE TABLE IF NOT EXISTS runs (
            id VARCHAR(36) PRIMARY KEY,
            experiment_id VARCHAR(36) NOT NULL,
            status VARCHAR(30) NOT NULL,
            seed BIGINT NOT NULL,
            state_json LONGTEXT NOT NULL,
            events_json LONGTEXT NOT NULL,
            created_at VARCHAR(40) NOT NULL,
            updated_at VARCHAR(40) NOT NULL,
            CONSTRAINT fk_runs_experiment
                FOREIGN KEY (experiment_id) REFERENCES experiments(id) ON DELETE CASCADE
        )
        """,
    )
    engine = get_engine()
    with engine.begin() as connection:
        for statement in statements:
            connection.execute(text(statement))


def _validate_table(table: str) -> tuple[str, ...]:
    """Return allowed columns for a known table or reject the table."""
    try:
        return _TABLE_COLUMNS[table]
    except KeyError as exc:
        raise ValueError("Unsupported table.") from exc


def list_records(table: str) -> list[dict[str, Any]]:
    """List records from the fixed internal table allowlist."""
    _validate_table(table)
    with get_engine().connect() as connection:
        rows = connection.execute(
            text(f"SELECT * FROM {table} ORDER BY created_at DESC")
        ).mappings().all()
    return [dict(row) for row in rows]


def get_record(table: str, record_id: str) -> dict[str, Any] | None:
    """Fetch one record from the fixed internal table allowlist."""
    _validate_table(table)
    with get_engine().connect() as connection:
        row = connection.execute(
            text(f"SELECT * FROM {table} WHERE id = :record_id"),
            {"record_id": record_id},
        ).mappings().first()
    return dict(row) if row else None


def save_record(table: str, record: dict[str, Any]) -> None:
    """Insert or update one application-owned record."""
    allowed_columns = _validate_table(table)
    columns = list(record)

    if not columns or "id" not in record:
        raise ValueError("A record must contain an id.")
    if any(column not in allowed_columns for column in columns):
        raise ValueError("Unsupported record column.")

    values = {
        column: (
            json.dumps(value, ensure_ascii=False)
            if isinstance(value, (dict, list))
            else value
        )
        for column, value in record.items()
    }

    with get_engine().begin() as connection:
        existing = connection.execute(
            text(f"SELECT id FROM {table} WHERE id = :record_id"),
            {"record_id": record["id"]},
        ).first()

        if existing:
            update_columns = [column for column in columns if column != "id"]
            if not update_columns:
                return
            assignments = ", ".join(
                f"{column} = :{column}" for column in update_columns
            )
            connection.execute(
                text(f"UPDATE {table} SET {assignments} WHERE id = :id"),
                values,
            )
        else:
            column_names = ", ".join(columns)
            placeholders = ", ".join(f":{column}" for column in columns)
            connection.execute(
                text(f"INSERT INTO {table} ({column_names}) VALUES ({placeholders})"),
                values,
            )


def decode_record(record: dict[str, Any], json_fields: tuple[str, ...]) -> dict[str, Any]:
    """Decode known JSON columns without interpreting arbitrary values."""
    result = dict(record)
    for field in json_fields:
        if field in result and isinstance(result[field], str):
            result[field] = json.loads(result[field])
    return result
