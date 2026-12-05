# Implementation Status

This page distinguishes working code from product direction.

## Product direction

Laboratory is being developed as an autonomous AI-agent life simulation. The primary workflow is:

1. Create a simulation and configure its environment.
2. Add any number of agents (within current API limits), each with an identity, profile, model assignment, individual task and optional background context.
3. Start the simulation and observe the resulting world state and event history.

This is not intended to be a classical research/experiment management suite.

## Implemented

- FastAPI application and Ollama HTTP adapter.
- Provider-neutral asynchronous model-provider contract and explicit trusted provider registry.
- Provider discovery endpoint (`GET /api/providers`); Ollama is currently the only registered adapter.
- Ollama status, model discovery, and non-streaming Playground chat (kept as a secondary development utility).
- Dark browser dashboard with simulation-first navigation.
- Reusable simulation definitions with create/edit workflows and configurable 2D grid-world dimensions and resources.
- Individual agent setup UI: name, Ollama model, profile/personality, task and optional context.
- Per-agent model selection within Ollama and per-agent task/profile/context injection into the agent decision prompt.
- Persistent run history inspection with world snapshots, agent positions/status/needs/typed inventory, remaining resources and event timeline.
- SQLAlchemy persistence with MySQL/PyMySQL as the default backend.
- Configurable MySQL connection settings and SQLite support for isolated tests/development.
- Sequential grid-world simulation with seeded initialization.
- Agent needs: energy, hunger and social pressure change as simulation ticks advance; agents can rest and consume collected food to reduce hunger. Food and materials are tracked separately; materials cannot be eaten.
- Individual bounded private memory namespaces: agents recall their own experiences and conversations, with a rolling limit of 40 entries per agent.
- In-world communication reaches nearby agents, is recorded in each participant's own memory and creates familiarity relationship values.
- Agent spawn, local observation, inventory, typed resource gathering (food/material), movement, rest, eating, communication and wait.
- Closed action catalog, strict JSON parsing, schema validation, boundary checks and event records.
- Run snapshots and event history.

## Not implemented yet

- OpenAI/ChatGPT, Google Gemini and Anthropic Claude adapters and secure credential settings. The UI lists these as planned providers; they are not selectable or usable yet.
- Persistent reusable agent profile library (current profile/personality is supplied per agent for each run).
- Persistent agent memory across separate runs (memory currently persists within one run and is included in its saved snapshot).
- Rich life-simulation systems such as daily schedules, jobs, construction, crafting, economy, trust development and emergent long-term goals.
- Background execution and persistent queued/running/paused/stopped lifecycle states.
- Live observation stream, pause/resume/step/speed controls.
- 3D world renderer/editor, terrain generation, biomes, weather, ecology and advanced physics.
- Deterministic replay controls, statistical analysis, export/report generation.

## Current limitations

- The implemented environment is a bounded 2D grid with a small fixed action catalog: move, gather, rest, eat, say and wait.
- Runs still execute synchronously in the request; the browser waits until the run finishes.
- The API currently supports up to 20 agents per run and 100 turns per run.
- Each agent can use a different installed Ollama model, but all agents currently use the Ollama provider.
- Profile, task and context are included in each decision prompt, but are not yet persisted as reusable agent records. Private memories are retained only for the duration and saved result of one run.
- The simulation engine remains authoritative. Model output is untrusted and can only request predefined, validated simulation actions. Agents have no host filesystem, shell, subprocess, browser, arbitrary network, database or arbitrary code execution access.
- When the configured MySQL account has CREATE DATABASE permission, Laboratory creates the configured database automatically if it does not exist; application tables are created automatically.
