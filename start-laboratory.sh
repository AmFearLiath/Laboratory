#!/usr/bin/env bash
# Start Laboratory from the repository root.
set -euo pipefail
cd "$(dirname "$0")"
if [[ ! -d .venv ]]; then
  python3 -m venv .venv
fi
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
if [[ ! -f .env ]]; then cp .env.example .env; fi
if ! curl --silent --fail "${LAB_OLLAMA_BASE_URL:-http://127.0.0.1:11434}/api/version" >/dev/null; then
  echo "Warning: Ollama did not respond. Start Ollama and ensure a model is installed."
fi
exec uvicorn laboratory.app:app --app-dir backend --host 127.0.0.1 --port "${LAB_PORT:-8000}"
