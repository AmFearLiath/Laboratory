# Laboratory Backend

## Requirements

- Python 3.11 or newer.
- Ollama installed and running locally.
- At least one model pulled into Ollama.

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

## Data

SQLite is stored at `./data/laboratory.db` by default. Override with `LAB_DATABASE_PATH`. Keep the server bound to localhost unless you deliberately configure and secure a deployment.

## Tests

```bash
pytest
ruff check backend
```

The test suite uses mocked provider responses; a live Ollama instance is not required.
