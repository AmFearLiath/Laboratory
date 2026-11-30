# Implementation Status

This page distinguishes working code from product direction.

## Implemented

- FastAPI application and Ollama HTTP adapter.
- Ollama status, model discovery, and non-streaming playground chat.
- Dark browser dashboard served locally by FastAPI.
- SQLite persistence for projects, experiment definitions, and completed runs.
- Sequential grid-world simulation with seeded initialization.
- Agent spawn, local observation, energy, inventory, resource gathering, movement, rest, in-world messages, and wait.
- Closed action catalog, strict JSON parsing, schema validation, boundary checks, and event records.
- Run snapshots and event history.
- Simulation unit tests and GitHub Actions CI.

## Deliberately not implemented yet

- Three.js 3D world renderer/editor.
- Terrain generation, biome systems, weather, ecology, and advanced physics.
- Persistent reusable agent profile editor and per-agent memory backends.
- Multiple provider adapters beyond Ollama.
- WebSocket streaming and live pause/resume/step controls.
- Run replay UI, statistical analysis, experiment comparison, export/report generation.
- Laboratory Assistant.
- Declarative extension/module manager and import/export packs.

## Known first-release constraints

- Runs execute synchronously in the request and agents are scheduled sequentially.
- Model requests can take time; the browser waits for the run response.
- The initial world is a bounded 2D grid. It is not the final 3D world editor.
- Agent configuration is submitted as part of a run request.
- The simulation action catalog is intentionally small and cannot be extended by prompts or agent profiles.
- SQLite is suitable for a local single-user installation, not a multi-user hosted deployment.
