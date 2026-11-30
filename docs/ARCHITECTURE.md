# Architecture

## 1. System overview

Laboratory is a local-first application with five major layers:

```text
Web UI
  | HTTP / WebSocket
Application API (FastAPI)
  |
  +-- Project & Experiment service
  +-- Agent registry and configuration
  +-- Environment registry and configuration
  +-- Experiment orchestrator / scheduler
  +-- Event and persistence services
  |
Agent Runtime
  +-- Decision cycle
  +-- Prompt/context assembly
  +-- Tool selection and permission checks
  +-- Memory interfaces
  +-- Agent communication
  |
Provider adapters
  +-- Ollama (initial)
  +-- Future providers behind the same contract
  |
Environment adapters
  +-- Task sandbox
  +-- Grid/world simulation
  +-- Social / multi-agent world
  +-- Custom environments
```

The UI never talks directly to Ollama. The backend owns provider access, experiment state, scheduling, persistence, and permissions.

## 2. Core domain concepts

### Project
A workspace containing reusable agent profiles, environment definitions, tools, experiment templates, and runs.

### Experiment
A reproducible configuration describing:
- Experiment name, description, tags, and version.
- One environment and its configuration.
- One or more agent instances.
- Provider/model assignments and generation parameters.
- Agent instructions, goals, autonomy settings, and memory policy.
- Tool permissions and communication policy.
- Runtime limits, schedule, and stop conditions.
- Random seed and evaluation configuration.

### Agent profile and agent instance
A profile is reusable configuration. An instance is a participant in a particular run and owns run-scoped state, memory, metrics, and history.

### Environment
A deterministic or seeded world that exposes observations and allowed actions through a typed contract. It owns world state and validates transitions.

### Run
One execution of an experiment. A run records its exact effective configuration and produces an append-only event stream.

### Event
A timestamped record such as agent_started, model_requested, model_responded, tool_requested, tool_denied, tool_executed, message_sent, environment_changed, agent_error, run_paused, or run_completed.

## 3. Agent decision cycle

A configurable cycle should follow this sequence:

1. Scheduler selects an eligible agent.
2. Runtime gathers observation, goals, relevant memories, recent events, and available tool descriptions.
3. Provider adapter sends the request to the configured model.
4. Runtime validates the response and any requested tool call.
5. Permission policy checks whether the tool is enabled and allowed for this agent and run.
6. Environment/tool adapter validates and executes the action.
7. Runtime records the result and updates run-scoped memory according to policy.
8. Scheduler decides when the agent gets another turn.

The runtime must support configurable cycle policies: round-robin, turn-based, event-triggered, and bounded concurrent execution. The initial implementation should use predictable sequential scheduling.

## 4. Provider abstraction

Define a provider interface that can:
- List available models and provider metadata.
- Validate a model identifier.
- Generate a response from messages and generation settings.
- Support tool calling when the model/provider supports it.
- Return normalized usage, timing, finish reason, and raw provider metadata.

Ollama is the initial adapter. Do not scatter Ollama-specific HTTP calls through agent or environment code.

## 5. Environment contract

An environment adapter should expose:
- A configuration schema and defaults.
- initialize(config, seed)
- observe(agent_id)
- available_actions(agent_id)
- execute(agent_id, action)
- advance_time(delta)
- get_state_snapshot()
- evaluate(stop_conditions)
- serialize_state() and restore_state()

Every action must be schema-validated and permission-checked. Environment state transitions should be recorded as events. The first sandbox should be deliberately small and deterministic.

## 6. Memory layers

Memory is pluggable and configured per agent:
- Working context: current observation and recent conversation.
- Episodic memory: run events and selected experiences.
- Semantic memory: durable facts explicitly stored by the agent or policy.
- Shared memory: optional environment/team knowledge with access rules.

A memory write is data, not a change to model weights. Memory retrieval should be bounded by configurable token/character budgets and retention policies.

## 7. Observability

The UI and event store should distinguish:
- Model request and response.
- Agent-authored explanation or plan.
- Structured action decision.
- Tool call arguments.
- Permission decision.
- Tool execution result.
- Environment state change.
- Evaluation metrics.

Do not label generated text as hidden chain-of-thought. Call it model output, explanation, rationale, or plan depending on the output schema.

## 8. Persistence and reproducibility

Persist:
- Experiment definition and version.
- Effective run configuration snapshot.
- Provider/model identifiers and generation parameters.
- Prompt/template versions or hashes.
- Environment version and random seed.
- Ordered events with timestamps and sequence numbers.
- Metrics and final state snapshot.

A replay mode should initially replay recorded events, not re-query the model. A later deterministic re-execution mode can be added where supported.

## 9. Security model

- Default to localhost binding.
- No shell, filesystem, network, or arbitrary Python tools by default.
- Tools are registered explicitly and allow-listed per experiment and agent.
- Tool arguments are schema-validated.
- Environments receive only the capabilities they require.
- External side effects require explicit user opt-in and approval policy.
- Secrets are never placed in prompts or event logs.
- Provide per-run token, time, turn, and tool-call limits.

## 10. Suggested package boundaries

```text
backend/
  app/
    api/
    core/
    domain/
    providers/
    agents/
    environments/
    orchestration/
    tools/
    memory/
    persistence/
    evaluation/
    events/
  tests/
frontend/
docs/
examples/
```

Keep these boundaries logical; avoid introducing distributed services or microservices for a local desktop-scale application.
