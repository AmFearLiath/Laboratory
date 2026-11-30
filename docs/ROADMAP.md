# Roadmap

The roadmap favors end-to-end usable vertical slices. The first release is a local Ollama-powered 2D simulation foundation. The long-term product remains a configurable, modular AI-agent research laboratory with multiple experiment environments and an optional 3D world editor.

## Phase 0 — Foundation

- [x] Define product vision, modular architecture, and security boundary.
- [x] Add MIT license, Python tooling, and GitHub Actions CI.
- [x] Add backend skeleton and local setup documentation.

## Phase 1 — Local model laboratory

- [x] FastAPI application and health endpoint.
- [x] Ollama connectivity and installed model discovery.
- [x] Non-streaming playground endpoint and dashboard.
- [ ] Model capability inspection, parameter validation, and richer comparison.

## Phase 2 — First simulation vertical slice

- [x] Closed simulation action catalog.
- [x] Strict JSON action parser and validation.
- [x] Rejected actions do not mutate world state.
- [x] Authoritative bounded grid state and seeded initialization.
- [x] Sequential agent decision cycle using Ollama.
- [x] Event history and run snapshots.
- [x] Configurable SQLAlchemy persistence with MySQL/PyMySQL as the default and SQLite for isolated tests.
- [x] Basic dashboard for experiments, runs, and grid visualization.
- [ ] Versioned public schemas and configuration migrations.
- [ ] Run cancellation, pause/resume, and background worker orchestration.

Acceptance: a local Ollama model controls one or more simulated inhabitants, and every world mutation passes through the finite validated simulation action catalog.

## Phase 3 — Agent Laboratory

- [ ] Reusable versioned agent profiles and profile editor.
- [ ] Roles, duties, tasks, goals, autonomy, senses, and per-agent model assignment.
- [ ] Optional working, episodic, semantic, procedural, and shared memory.
- [ ] Needs, relationships, communication policies, and richer inventories.
- [ ] Per-agent action permissions and bounded quotas.

## Phase 4 — Simulation environments

- [ ] Pluggable environment contract with strict typed interfaces.
- [ ] Terrain, zones, objects, resources, weather, and environment rules.
- [ ] Additional non-spatial and abstract test environments.
- [ ] World templates, generators, and scenario presets.
- [ ] Reproducible configuration snapshots and migrations.

## Phase 5 — 3D World Editor

- [ ] Three.js renderer with primitive-first low-poly geometry.
- [ ] Terrain generation, height, biomes, water, and world dimensions.
- [ ] Object palette, placement, transforms, zones, and spawn points.
- [ ] Day/night, weather, hazards, and simulation overlays.
- [ ] Optional static asset packs with primitive fallbacks.
- [ ] Separate edit and simulation modes.

Acceptance: a user can build and save a simple 3D world, configure its rules, and preview it before agents are started.

## Phase 6 — Observation and evaluation

- [ ] Live event timeline and WebSocket updates.
- [ ] Agent inspector for state, needs, memory, goals, and actions.
- [ ] Metrics, custom evaluation rules, and experiment reports.
- [ ] Save/restore, deterministic replay, and run comparison.
- [ ] Resource estimates, workload budgets, and model queue management.

## Phase 7 — Laboratory Assistant and modularity

- [ ] User-invoked configuration and advisory assistant.
- [ ] Typed application services for inspect, validate, draft, and report.
- [ ] Module registry, compatibility checks, and declarative data packs.
- [ ] Import/export, extension version pinning, and migrations.

## Phase 8 — Advanced experiments

- [ ] A/B testing, repeated seed batches, and statistical summaries.
- [ ] Bounded concurrency and model residency scheduling.
- [ ] Advanced social, economy, ecology, survival, and civilization experiments.
- [ ] Optional learning integrations kept separate from memory-based adaptation.

## Definition of done

Every feature needs validated configuration, documented defaults and limitations, observable events, tests for normal and failure paths, enforced resource limits, and preservation or migration of existing experiment data.
