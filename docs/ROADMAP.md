# Roadmap

The roadmap favors an end-to-end usable vertical slice before broad feature coverage. Laboratory is a closed AI-agent simulation sandbox with a configurable low-poly 3D world.

## Phase 0 — Foundation

- [x] Define product vision and design principles.
- [x] Define modular architecture.
- [x] Define configuration domains.
- [x] Add an MIT license.
- [x] Select initial Python tooling and dependency management.
- [x] Add backend project skeleton and local developer instructions.
- [ ] Add contribution guidance.

## Phase 1 — Local model laboratory

- [x] FastAPI application and health endpoint.
- [x] Ollama connection settings and connectivity check.
- [x] Discover installed Ollama models.
- [x] Non-streaming playground API endpoint.
- [x] Mocked tests and GitHub Actions CI.
- [ ] Rich model catalog, capability inspection, and parameter validation.
- [ ] Model catalog and playground UI.

## Phase 2 — Simulation core and immutable sandbox boundary

- [ ] Define versioned world, agent, action, observation, and experiment schemas.
- [ ] Implement simulation-only action catalog.
- [ ] Implement strict action parser and schema validation.
- [ ] Implement environment preconditions, range, cost, cooldown, and rule validation.
- [ ] Ensure rejected actions cannot mutate world state.
- [ ] Add security tests proving there is no agent-facing host API.
- [ ] Implement authoritative world state, discrete ticks, and deterministic seeded initialization.
- [ ] Implement append-only simulation event records.

Acceptance: a model can propose only known simulation actions; all state changes pass through the simulation engine; no agent has host-system capabilities.

## Phase 3 — Configurable 3D world and editor

- [ ] Create frontend application shell and 3D renderer (Three.js initial direction).
- [ ] Low-poly terrain and object rendering.
- [ ] World dimensions, terrain generation, height, biomes, and water configuration.
- [ ] Object palette, placement, transforms, and reusable presets.
- [ ] Zones, spawn points, and world boundaries.
- [ ] Day/night, weather, time, resource, and hazard configuration.
- [ ] World validation, save/clone/version, and deterministic seeds.
- [ ] Edit Mode / Simulation Mode separation.

Acceptance: user can build and save a simple world visually, configure its rules, and preview it before any agent is started.

## Phase 4 — Agent profiles and single-agent simulation

- [ ] Versioned agent profile schema and editor.
- [ ] Provider-neutral model assignment.
- [ ] Instructions, goals, autonomy, senses, needs, memory, and limits.
- [ ] Agent spawn placement and initial state.
- [ ] Observation generation from world state and configured senses.
- [ ] Structured action proposal and simulation validation.
- [ ] Single-agent decision loop and visible event history.

Acceptance: one agent inhabits the 3D world, perceives only what its configured sensors allow, and can affect the world only through approved simulation actions.

## Phase 5 — Population and multi-agent world

- [ ] Configurable initial/minimum/maximum population.
- [ ] Per-agent model and configuration assignment.
- [ ] Sequential scheduler and turn management.
- [ ] Direct and broadcast communication.
- [ ] Needs, resources, movement, object interaction, and social systems.
- [ ] Optional population dynamics and relationship systems.
- [ ] Pause, resume, single-step, speed control, and stop conditions.

Acceptance: multiple agents inhabit the same world and interact through observable, validated simulation rules.

## Phase 6 — Observation, persistence, and evaluation

- [ ] Live event timeline over WebSockets.
- [ ] Agent inspector: state, needs, memories, goals, and recent actions.
- [ ] World overlays for resources, navigation, perception, and rule effects.
- [ ] Simulation metrics and custom evaluation rules.
- [ ] Save/restore world state and replay recorded events.
- [ ] Run comparison and export experiment results.
- [ ] Resource and model workload estimation.

Acceptance: user can observe, replay, and compare experiments and explain outcomes from recorded events.

## Phase 7 — Advanced experiments

- [ ] Additional environment systems and scenario presets.
- [ ] Advanced scheduler and bounded concurrency.
- [ ] Model residency and queue-aware scheduling for constrained hardware.
- [ ] A/B testing, repeat runs, seed batches, and statistical summaries.
- [ ] Advanced social, economy, ecology, survival, and civilization experiments.
- [ ] Optional learning integrations kept separate from memory-based adaptation.

## Definition of done for features

- Configuration is validated and persisted.
- Defaults and limitations are documented.
- Relevant events are observable.
- Unit and integration tests cover normal and failure paths.
- Sandbox boundary and resource limits are enforced.
- Existing experiment files remain loadable or have a documented migration.
