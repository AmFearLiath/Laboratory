# Laboratory

**A configurable local AI agent laboratory with a closed simulation sandbox and an editable low-poly 3D world.**

Laboratory is designed to let users connect local LLMs through Ollama, configure agent populations, build simulated worlds, define environmental conditions and rules, and observe autonomous agent behavior.

> Agents live inside the simulation. They never receive host-system access or arbitrary system-action capabilities.

## Product direction

- A graphical polygonal 3D world that users can build and configure.
- Adjustable terrain, dimensions, biomes, water, objects, zones, resources, weather, time, and environmental conditions.
- Configurable population: agent count, spawn locations, initial state, and optional population dynamics.
- Configurable simulation rules: movement, perception, needs, resource use, communication, social behavior, and more.
- Agents with independent models, roles, duties, tasks, goals, autonomy, senses, optional needs, configurable memory, and individually assigned safe simulation tools.\n- Primitive-first 3D rendering with optional asset-enhanced presentation; external assets are never required.
- Live observation, event history, replay, and experiment comparison.
- Reproducible experiments with versioned configurations and random seeds.

## Non-negotiable sandbox boundary

Agents can only propose actions from a finite, explicitly defined simulation action catalog. Every action is schema-validated and checked by the simulation engine before it can change world state.

No agent-facing shell, subprocess, filesystem, arbitrary code, browser, database, or arbitrary network interface exists. The 3D frontend visualizes authoritative backend state; it does not execute agent actions or own simulation rules.

See [docs/SANDBOX_SECURITY.md](docs/SANDBOX_SECURITY.md).

## Current implementation

The initial backend foundation is in place:

- FastAPI application with configurable local settings.
- Ollama connectivity and model discovery.
- Non-streaming playground chat endpoint.
- Provider adapter isolated from the rest of the application.
- Seven mocked tests and GitHub Actions CI.

The agent runtime, simulation engine, 3D world renderer/editor, and observation dashboard are planned, not yet implemented.

## Architecture and planning

- [Architecture](docs/ARCHITECTURE.md)
- [Configuration model](docs/CONFIGURATION.md)
- [3D World and World Editor](docs/WORLD_EDITOR.md)
- [Sandbox Security Contract](docs/SANDBOX_SECURITY.md)
- [Roadmap](docs/ROADMAP.md)
- [Backend setup](backend/README.md)

## Initial technology direction

- Python and FastAPI for the local backend and simulation engine.
- Ollama as the first local model provider.
- Three.js as the initial direction for the browser-based 3D renderer/editor.
- SQLite for local experiment and event persistence.
- WebSockets for live simulation events and snapshots.

These are replaceable implementation choices, not restrictions on the product vision.
