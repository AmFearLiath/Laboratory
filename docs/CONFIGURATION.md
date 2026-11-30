# Configuration model

Configuration is a first-class product feature. All meaningful experiment behavior must be controllable through validated settings, with sensible defaults and clear UI controls.

## Application and database configuration

Application settings are read from a local `.env` file or environment variables prefixed with `LAB_`.

| Setting | Default | Purpose |
|---|---|---|
| `LAB_HOST` | `127.0.0.1` | Local API bind address |
| `LAB_PORT` | `8000` | API port |
| `LAB_OLLAMA_BASE_URL` | `http://127.0.0.1:11434` | Ollama endpoint |
| `LAB_OLLAMA_TIMEOUT_SECONDS` | `600` | Provider request timeout |
| `LAB_DATABASE_HOST` | `127.0.0.1` | MySQL host |
| `LAB_DATABASE_PORT` | `3307` | MySQL port (XAMPP default for this setup) |
| `LAB_DATABASE_NAME` | `laboratory` | Database name; created automatically if missing and permitted |
| `LAB_DATABASE_USER` | `root` | Database user |
| `LAB_DATABASE_PASSWORD` | empty | Database password |
| `LAB_DATABASE_URL` | unset | Optional full SQLAlchemy URL; overrides individual DB fields |

At startup Laboratory first attempts to connect to the configured database. If it does not exist (MySQL error 1049), Laboratory connects to the MySQL server without selecting a database and runs `CREATE DATABASE IF NOT EXISTS` using `utf8mb4_unicode_ci`. This requires the configured user to have the MySQL `CREATE` privilege. If that privilege is missing, startup reports that the database must be created manually or the privilege granted. Existing databases do not require `CREATE`; ordinary connection and table-creation privileges are sufficient. Laboratory does not create or modify MySQL users or grant privileges. Application tables are created automatically after the database is available. The default dialect is MySQL via PyMySQL. SQLite remains selectable for isolated tests or local development by setting `LAB_DATABASE_URL=sqlite:///./laboratory.db`.

## 1. Experiment

An experiment includes:
- Identity: id, name, description, tags, schema version.
- Provider and model assignments.
- World definition and world configuration.
- Agent population and individual agent instances.
- Simulation rules and environment systems.
- Scheduler, simulation time, communication, and time settings.
- Run limits, stop conditions, evaluation, and reproducibility settings.

## 2. Agent configuration

Each agent can independently configure:

| Group | Settings |
|---|---|
| Identity | Name, description, avatar/color, profile |
| Model | Provider, model, model residency preference |
| Generation | Temperature, top_p, top_k, repeat penalty, seed, context and output limits |
| Instructions | System prompt, role, persona, constraints, language |
| Goals | Primary goal, subgoals, priorities, success criteria |
| Autonomy | Initiative, planning horizon, decision cadence, action budget |
| Senses | Visual/spatial/auditory channels, range, detail, visibility |
| Needs/state | Enabled needs, initial values, thresholds, decay/recovery |
| Capabilities | Enabled simulation action categories and per-action limits |
| Memory | Working, episodic, semantic, shared memory; retrieval and retention |
| Social | Communication channels, trust/relationship model, group permissions |
| Limits | Max turns, token budget, provider requests, error budget |
| Evaluation | Custom metrics and success/failure conditions |

## 3. Population configuration

- Initial, minimum, and maximum population.
- Spawn zones, spawn positions, and placement strategy.
- Initial groups, relationships, and knowledge.
- Initial needs, health, energy, inventory, and capabilities.
- Optional population dynamics: birth/reproduction, aging, death, arrival, departure.

## 4. World layout and terrain

- World dimensions, boundaries, and topology.
- Terrain generation: flat, seeded noise, heightmap, hand-edited, or preset.
- Height, slope, walkability, movement cost, and collision.
- Biomes and their distribution.
- Land/water ratio, rivers, lakes, coastlines, and elevation.
- Spawn zones, safe/restricted zones, and points of interest.
- Navigation grid/resolution and pathfinding parameters.
- Random seed and generator version.

## 5. Agent autonomy and security

Agents may only use the closed, application-defined simulation action catalog. No experiment or agent profile can enable shell, filesystem, process, arbitrary code, browser, database, or arbitrary network actions.
