# Implementation Status

This page distinguishes working code from product direction.

## Implemented

- FastAPI application and Ollama HTTP adapter.
- Provider-neutral asynchronous model-provider contract and explicit trusted provider registry.
- Provider discovery endpoint (`GET /api/providers`); Ollama is currently the only registered adapter.
- Ollama status, model discovery, and non-streaming playground chat.
- Dark browser dashboard served locally by FastAPI, with grouped navigation and beginner-oriented workflows.\n- Dedicated multi-turn Playground with model selection and chat history for the current page session.\n- Guided project and experiment creation, optional collapsed world settings, and a guided simulation-run form.
- Simulation Management UI with a reusable simulation library and create/edit workflows.
- Saved simulation defaults for environment type, world dimensions, starting resources, default agent count, default turn count, goal, and preferred Ollama model.
- Experiment update API (`PUT /api/experiments/{id}`) that preserves original creation time and leaves existing run records unchanged.\n- Persistent Run History inspection: open any saved run to view its world snapshot, agent positions/status/energy/inventory, remaining resources, and event timeline (important events or full event log).
- SQLAlchemy persistence with MySQL/PyMySQL as the default backend.
- Configurable MySQL host, port, database, username, password, and optional full connection URL.
- SQLite support for isolated tests and optional development use.
- Project, experiment, and completed-run persistence.
- Sequential grid-world simulation with seeded initialization and a user-defined shared agent goal per run.
- Agent spawn, local observation, energy, inventory, resource gathering, movement, rest, in-world messages, and wait.
- Closed action catalog, strict JSON parsing, schema validation, boundary checks, and event records.
- Run snapshots and event history.

## Deliberately not implemented yet

- Three.js 3D world renderer/editor.
- Terrain generation, biome systems, weather, ecology, and advanced physics.
- Persistent reusable agent profile editor and per-agent memory backends.
- Multiple provider adapters beyond Ollama.
- WebSocket streaming and live pause/resume/step controls.
- Background run orchestration and persistent queued/running/paused/stopped lifecycle states; current runs still execute synchronously to completion.
- Deterministic step-by-step replay controls, statistical analysis, experiment comparison, export/report generation.
- Laboratory Assistant.
- Declarative extension/module manager and import/export packs.

## Known first-release constraints

- Agent runs execute synchronously in the request and agents are scheduled sequentially. The Simulation Management editor saves reusable defaults, but run-time per-agent profiles/model assignment and live controls are not yet wired into execution.
- Model requests can take time; the browser waits for the run response.
- The initial world is a bounded 2D grid, not the final 3D world editor.
- Agent configuration and a shared run goal are submitted as part of a run request.\n- The current UI provides a starter workflow; reusable agent profiles and detailed per-agent configuration are not implemented yet.
- The simulation action catalog is intentionally small and cannot be extended by prompts or agent profiles.
- When the configured MySQL account has CREATE DATABASE permission, Laboratory creates the configured database automatically if it does not exist; application tables are created automatically.
