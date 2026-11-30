# Laboratory Backend

## Requirements

- Python 3.11 or newer.
- Ollama installed and running locally.
- At least one model pulled into Ollama.
- MySQL 8.0+ or a compatible MariaDB server (XAMPP is supported).

## Database setup (XAMPP)

1. Start **MySQL** in the XAMPP Control Panel.
2. Edit the database section in `.env` if your credentials differ from the XAMPP defaults.
3. Start Laboratory. It first checks whether the configured database exists and creates it with `utf8mb4` if it is missing and the configured MySQL user has the required `CREATE` privilege.

Default local connection:

- Host: `127.0.0.1`
- Port: `3307`
- Database: `laboratory`
- User: `root`
- Password: empty

Laboratory creates its database (when missing and permitted) and its application tables automatically. If the database is missing and the configured user lacks the MySQL `CREATE` privilege, startup stops with an actionable error. If the database already exists, normal access privileges are sufficient.

## Setup

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
cp .env.example .env
```

On Windows PowerShell use `\.venv\Scripts\Activate.ps1`.

## Start

```bash
uvicorn laboratory.app:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```

Dashboard: http://127.0.0.1:8000  
OpenAPI docs: http://127.0.0.1:8000/docs

## Database configuration

The default backend is MySQL through SQLAlchemy and PyMySQL. Configure individual values with:

- `LAB_DATABASE_HOST`
- `LAB_DATABASE_PORT`
- `LAB_DATABASE_NAME`
- `LAB_DATABASE_USER`
- `LAB_DATABASE_PASSWORD`

Alternatively, set `LAB_DATABASE_URL` to a complete SQLAlchemy URL. When set, it takes precedence over the individual fields. For automated tests and development, SQLite can still be selected with a URL such as `sqlite:///./laboratory-dev.db`.

Keep Laboratory bound to localhost unless you deliberately configure and secure a deployment.

## Tests

```bash
pytest
ruff check backend
```

The test suite uses a temporary SQLite database and mocked provider responses. It does not require a live MySQL or Ollama instance.
