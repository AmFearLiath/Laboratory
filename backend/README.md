# Laboratory Backend

## Requirements

- Python 3.11 or newer.
- Ollama installed and running locally for live provider requests.
- At least one model pulled into Ollama for model listing and playground tests.

## Setup

From the repository root:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
cp .env.example .env
```

On Windows PowerShell, activate the environment with:

```powershell
.\.venv\Scripts\Activate.ps1
```

Edit `.env` when Ollama is running at a different address.

## Run

Make sure Ollama is running, then start the API:

```bash
uvicorn laboratory.app:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```

Open the interactive API documentation at:

- http://127.0.0.1:8000/docs

## Initial endpoints

| Method | Endpoint | Purpose |
|---|---|---|
| GET | `/api/health` | Laboratory process health |
| GET | `/api/providers/ollama/status` | Ollama connectivity and version |
| GET | `/api/providers/ollama/models` | Installed local models |
| POST | `/api/playground/chat` | Single non-streaming model test |

Example request:

```bash
curl -X POST http://127.0.0.1:8000/api/playground/chat \
  -H "Content-Type: application/json" \
  -d '{
    "model": "your-installed-model",
    "messages": [
      {"role": "user", "content": "Introduce yourself briefly."}
    ],
    "options": {"temperature": 0.7}
  }'
```

## Tests

```bash
pytest
```

Provider and API tests use mocked HTTP responses and do not require a running Ollama instance.
