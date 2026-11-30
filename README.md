# Laboratory

**A local-first, modular AI-agent research platform powered by Ollama and MySQL.**

Laboratory lets you configure local models, create reproducible experiments, run simulated agents in a closed environment, and inspect their actions and outcomes. The runnable first release includes an API, a dark web dashboard, Ollama model discovery/playground, MySQL persistence, experiment management, and a bounded grid-world simulation.

## Security is a product boundary

Agents can only propose actions from a finite simulation catalog: `move`, `gather`, `rest`, `say`, and `wait`. Model output is parsed as strict JSON, validated, and applied by the simulation engine. No agent-facing shell, subprocess, filesystem, browser, database, arbitrary network, or code execution exists. This cannot be enabled in settings. The application itself uses its own database service; that connection is never exposed to agents.

## Quick start

Requirements: Python 3.11+, Ollama installed and running, MySQL/XAMPP running, and at least one Ollama model pulled.

1. Copy `.env.example` to `.env` and adjust credentials if needed.
2. Start MySQL/XAMPP and then Laboratory. Laboratory creates the `laboratory` database automatically if it is missing and the configured MySQL user has the required `CREATE` privilege.

```bash
ollama pull qwen2.5:3b
python -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
cp .env.example .env
uvicorn laboratory.app:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```

Windows PowerShell:

```powershell
ollama pull qwen2.5:3b
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -e ".[dev]"
Copy-Item .env.example .env
uvicorn laboratory.app:app --app-dir backend --reload --host 127.0.0.1 --port 8000
```

Open **http://127.0.0.1:8000**. API documentation: **http://127.0.0.1:8000/docs**.

## Database configuration

MySQL is the default backend, configured for XAMPP on `127.0.0.1:3307`, database `laboratory`, user `root`, empty password. Change the `LAB_DATABASE_*` values in `.env` to suit your installation. A complete `LAB_DATABASE_URL` can override them. SQLite remains available as an optional development/test backend, not the default.

Laboratory checks the configured MySQL database at startup and creates it automatically when missing and permitted. The configured user needs the MySQL `CREATE` privilege only for this first-time creation. Laboratory then creates and manages its application tables. It does not create users or grant privileges.

## Included in this release

- Dark dashboard with grouped navigation, beginner-friendly project and experiment setup, Model Laboratory, dedicated multi-turn Playground, Agent Laboratory, and guided run history.
- Ollama status, installed model discovery, and a chat playground.
- SQLAlchemy persistence with MySQL/PyMySQL as default.
- Experiment configuration with a grid world, resources, seed, and run limits.
- Sequential multi-agent decision loop using Ollama.
- Strict JSON action parsing and a finite, validated simulation action catalog.
- World snapshots, append-only run events, and a simple grid visualization.
- Tests and GitHub Actions CI.

## API

- `GET /api/health`
- `GET /api/providers/ollama/status`
- `GET /api/providers/ollama/models`
- `POST /api/playground/chat`
- `GET|POST /api/projects`
- `GET|POST /api/experiments`
- `GET /api/experiments/{id}`
- `POST /api/experiments/{id}/runs`
- `GET /api/runs`
- `GET /api/runs/{id}`

## Tests

```bash
pytest
ruff check backend
```

Tests use a temporary SQLite database so no local MySQL server is needed for CI.

## Project structure

- `backend/laboratory/providers`: model-provider adapters.
- `backend/laboratory/api`: HTTP API.
- `backend/laboratory/simulation.py`: authoritative closed-world simulation.
- `backend/laboratory/storage.py`: SQLAlchemy persistence service.
- `frontend`: dashboard assets served locally by FastAPI.
- `docs`: architecture, security, configuration, world editor, and roadmap.

## Current scope and next milestones

This is a working first vertical slice, not yet the entire long-term vision. The current simulation is a 2D grid foundation, not the planned Three.js 3D world editor. Advanced memory backends, reusable agent profile editor, multiple provider adapters, experiment statistics, run replay controls, module management, and the Laboratory Assistant remain future milestones. See [docs/IMPLEMENTATION_STATUS.md](docs/IMPLEMENTATION_STATUS.md), [docs/USER_EXPERIENCE.md](docs/USER_EXPERIENCE.md), and [docs/ROADMAP.md](docs/ROADMAP.md).

## License

MIT. See [LICENSE](LICENSE).
