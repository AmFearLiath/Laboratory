# Roadmap

The roadmap favors an end-to-end usable vertical slice before broad feature coverage.

## Phase 0 — Foundation

- [x] Define product vision and design principles.
- [x] Define modular architecture.
- [x] Define configuration domains.
- [ ] Add license and contribution guidance.
- [ ] Select and pin initial Python tooling.
- [ ] Add backend/frontend project skeleton and local developer instructions.

## Phase 1 — Local model laboratory

- [ ] FastAPI application and health endpoint.
- [ ] Ollama connection settings (URL configurable; localhost default).
- [ ] Discover installed models and inspect model metadata where available.
- [ ] Model capability reporting and connection diagnostics.
- [ ] Validate configurable generation parameters.
- [ ] Basic model playground to test prompts and responses.
- [ ] Store connection settings without storing secrets in logs.

Acceptance: user can connect to local Ollama, see installed models, select one, and run a test prompt.

## Phase 2 — Agent profiles and single-agent sandbox

- [ ] Versioned agent profile schema.
- [ ] Agent creator/editor.
- [ ] Provider-neutral model assignment.
- [ ] Configurable instruction, goals, autonomy, limits, and memory policy.
- [ ] Tool registry and JSON-schema validation.
- [ ] Permission policy engine.
- [ ] Minimal deterministic task sandbox with inspect and safe state-change actions.
- [ ] Single-agent decision loop and event recording.

Acceptance: user can configure one agent, give it a goal in a sandbox, and inspect every model request, selected action, permission result, tool result, and state change.

## Phase 3 — Multi-agent experiments

- [ ] Multiple agents in one experiment.
- [ ] Per-agent model and configuration assignment.
- [ ] Sequential scheduler and turn management.
- [ ] Direct and broadcast communication.
- [ ] Shared environment state with validated transitions.
- [ ] Pause, resume, step, and stop.
- [ ] Run limits and stop conditions.

Acceptance: multiple agents can act in one world under a reproducible, inspectable schedule.

## Phase 4 — World simulation and memory

- [ ] Environment plugin/registry contract.
- [ ] Grid/world environment example.
- [ ] Resources, time, events, hazards, and scarcity controls.
- [ ] Configurable observation/visibility.
- [ ] Episodic and semantic memory stores.
- [ ] Memory retrieval and write policies.
- [ ] Save/restore world state.

Acceptance: users can configure a small world and observe agents adapting their behavior over multiple turns and sessions.

## Phase 5 — Observation and evaluation

- [ ] Live event timeline over WebSockets.
- [ ] Per-agent activity and status views.
- [ ] Conversation and action inspector.
- [ ] Resource and world-state visualization.
- [ ] Metrics and custom evaluation rules.
- [ ] Run comparison and event replay.
- [ ] Export experiment configuration and results.

Acceptance: users can compare different models on the same experiment and understand the recorded outcomes.

## Phase 6 — Advanced experimentation

- [ ] More environment types: social, survival, economy, civilization, abstract problem-solving.
- [ ] Advanced scheduler and bounded concurrency.
- [ ] Model residency and queue-aware scheduling for constrained hardware.
- [ ] Scenario editor and event scripting.
- [ ] A/B testing, repeat runs, random seed batches, and statistical summaries.
- [ ] Optional external tools with explicit approvals and audit trail.
- [ ] Optional training/fine-tuning integrations kept separate from memory-based adaptation.

## Definition of done for features

- Configuration is validated and persisted.
- Defaults and limitations are documented.
- Relevant events are observable.
- Unit and integration tests cover normal and failure paths.
- Permissions and resource limits are enforced.
- Existing experiment files remain loadable or have a documented migration.
