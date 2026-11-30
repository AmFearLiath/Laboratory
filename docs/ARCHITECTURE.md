# Architecture

## 1. System overview

Laboratory is a local-first application with a strict separation between the visual world, authoritative simulation, agent runtime, and model providers.

```text
Web UI / World Editor / 3D Renderer (Three.js)
  | HTTP / WebSocket: editor commands, run controls, snapshots, events
Application API (FastAPI)
  |
  +-- Project & Experiment service
  +-- Agent and World configuration services
  +-- Experiment orchestrator / scheduler
  +-- Event and persistence services
  |
Simulation Engine (authoritative world state)
  +-- Terrain, objects, zones, resources
  +-- Time, weather, environment systems
  +-- Population and agent placement
  +-- Rules, needs, movement, interactions
  +-- Observation and action validation
  |
Agent Runtime
  +-- Decision cycle and context assembly
  +-- Structured action proposal parser
  +-- Simulation-only action catalog
  +-- Memory and agent communication
  |
Provider adapters
  +-- Ollama (initial)
  +-- Future local model providers behind the same contract
```

The UI never talks directly to Ollama. Agents never talk directly to the host OS, renderer, database, or network. The simulation engine owns all world state and is the only component allowed to apply agent-originated state changes.

## 2. Core domain concepts

### Project
A workspace containing reusable agent profiles, world definitions, action catalogs, experiment templates, and runs.

### Experiment
A reproducible configuration describing:
- Experiment identity, description, tags, and schema version.
- A world definition and its resolved configuration.
- One or more agent instances and their population rules.
- Provider/model assignments and generation parameters.
- Agent instructions, goals, autonomy, senses, memory, and social policies.
- Simulation rules, scheduler, communication, and time settings.
- Run limits, stop conditions, random seeds, and evaluation settings.

### Agent profile and agent instance
A profile is reusable configuration. An instance is a participant in a particular run and owns position, state, needs, inventory, run-scoped memory, metrics, and history.

### World definition
A versioned, editable description of terrain, zones, objects, resources, environment conditions, population, and enabled simulation rules.

### Simulation engine
The authoritative deterministic/seeded state machine. It validates every transition and computes agent observations. The 3D renderer is a client view and never owns authoritative state.

### Run
One execution of an experiment. A run records its exact effective configuration and produces an append-only event stream.

### Event
A timestamped record such as agent_started, model_requested, model_responded, action_proposed, action_rejected, action_applied, world_tick, resource_changed, agent_moved, message_sent, agent_error, run_paused, or run_completed.

## 3. Agent decision cycle

1. Scheduler selects an eligible agent.
2. Simulation computes the agent's observation according to its configured senses, visibility, and memory policy.
3. Runtime assembles bounded context from observation, goals, memories, and permitted simulation actions.
4. Provider adapter sends the request to the configured model.
5. Runtime parses a structured action proposal. Free-form text is not executable.
6. Action schema validates the action name and arguments.
7. Policy checks whether the action is enabled for this experiment and agent.
8. Simulation validates range, visibility, preconditions, costs, cooldowns, and world rules.
9. Simulation applies or rejects the action and emits events.
10. Memory and metrics update according to configuration; scheduler proceeds.

The initial scheduler is sequential and turn-based. Concurrent model requests and real-time scheduling are later extensions.

## 4. Provider abstraction

Define a provider interface that can:
- List available models and provider metadata.
- Validate a model identifier.
- Generate a response from messages and generation settings.
- Support structured output/tool calling when the provider/model supports it.
- Return normalized usage, timing, finish reason, and provider metadata.

Ollama is the initial adapter. Provider credentials and HTTP clients remain backend-only and are never exposed to agents.

## 5. Simulation engine contract

The engine should expose typed, bounded operations:
- validate_world_config(config)
- initialize_world(config, seed)
- observe(agent_id)
- list_available_actions(agent_id)
- validate_action(agent_id, action)
- apply_action(agent_id, action)
- advance_tick()
- get_snapshot()
- evaluate(stop_conditions)
- serialize_state() and restore_state()

Agent-facing actions are a closed catalog of simulation operations. There is no generic tool executor. No shell, filesystem, network, arbitrary code, database, browser, or operating-system actions exist in the agent interface.

All agent-originated world changes pass through the same validator and event log.

## 6. World renderer and editor

Use a separate frontend renderer, initially Three.js. Primitive geometry and colored polygons are the complete default representation; external assets are never required. An optional visual descriptor/asset mapping layer can attach user-provided models, materials, textures, animations, and effects to simulation entity types. Missing assets fall back to primitives. The renderer displays backend snapshots and events; it does not calculate authoritative rules or apply agent actions. Visual assets cannot change simulation behavior.

The World Editor configures terrain, dimensions, biomes, objects, zones, population, resources, environment conditions, and simulation rules. Edit Mode and Simulation Mode are separate. Any live intervention is an explicit user control and is logged.

## 7. Agent tools, roles, tasks, and needs

Agent profiles may assign distinct roles, duties, tasks, needs, and toolsets. These are configuration and policy data interpreted by the runtime and simulation—not executable extensions.

Tools are selected from a closed, application-implemented simulation tool registry. Each tool has a strict input/output schema and bounded policy metadata. Profiles may enable a subset and narrow its limits, but cannot add code, callbacks, network integrations, or host capabilities. A tool invocation follows the same validation and event-recording path as every other simulation action.

Roles define responsibilities and constraints. Tasks define objectives, priorities, dependencies, and completion criteria. Needs are optional simulation state systems (for example hunger, thirst, energy, safety, or social contact) and can be enabled independently per experiment or agent type.

## 8. Memory layers

Memory is pluggable and configured per agent:
- Working context: current observation and recent interaction.
- Episodic memory: run events and selected experiences.
- Semantic memory: durable facts stored under the configured policy.
- Shared memory: optional team/world knowledge with explicit access rules.

A memory write is data, not a change to model weights. Memory retrieval is bounded by token/character budgets and retention policies.

## 9. Observability

The UI and event store distinguish:
- Model request and response.
- Agent-authored explanation, plan, or rationale.
- Structured action proposal.
- Schema and policy validation.
- Accepted/rejected action and reason.
- Environment state transition.
- World tick and metrics.

Do not label generated text as hidden chain-of-thought. Call it model output, explanation, rationale, or plan depending on the output schema.

## 10. Persistence and reproducibility

The current application uses SQLAlchemy with MySQL/PyMySQL as the default local database backend. Host, port, database, username, and password are configurable through `LAB_DATABASE_*`; an optional full SQLAlchemy URL can override them. SQLite remains available for isolated tests and development. The configured database must exist before startup; Laboratory creates its own application tables.

Persist:
- Experiment definition and version.
- Effective agent and world configuration snapshots.
- Provider/model identifiers and generation parameters.
- Prompt/template versions or hashes.
- World generator version, assets/presets, and random seeds.
- Ordered events with timestamps and sequence numbers.
- Metrics and final world-state snapshot.

Replay initially replays recorded events and snapshots, not fresh model calls.

## 11. Sandbox security contract

- Agents have no host-system capabilities, permanently.
- No shell, subprocess, filesystem, arbitrary code, browser, database, or arbitrary network tools are implemented or registered.
- Agent actions are a closed, schema-validated simulation action catalog.
- Model output is untrusted data and is never evaluated or executed.
- The simulation engine alone owns world state and applies validated transitions.
- Hard runtime and population ceilings cannot be overridden by experiment settings.
- Rejected actions never mutate state.
- The 3D frontend is a visualization/editor client, not an execution environment for agents.

See [SANDBOX_SECURITY.md](SANDBOX_SECURITY.md) for the non-negotiable security contract.

## 12. Suggested package boundaries

```text
backend/
  laboratory/
    api/
    core/
    domain/
    providers/
    agents/
    simulation/
      world/
      terrain/
      systems/
      rules/
      actions/
      observations/
    orchestration/
    memory/
    persistence/
    evaluation/
    events/
  tests/
frontend/
  src/
    app/
    editor/
    world3d/
    inspector/
    experiment/
docs/
examples/
```

Keep these boundaries logical; avoid distributed services or microservices for a local desktop-scale application.
