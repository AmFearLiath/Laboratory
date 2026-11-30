# Configuration model

Configuration is a first-class product feature. All meaningful behavior must be controllable through validated configuration, with sensible defaults and clear UI controls.

The examples below describe the conceptual shape. The exact JSON schema will be introduced with the first implementation and versioned independently.

## 1. Experiment

An experiment includes:
- Identity: id, name, description, tags.
- Schema version.
- Provider configuration.
- Environment selection and configuration.
- Agent instances.
- Scheduler configuration.
- Communication policy.
- Run limits and stop conditions.
- Evaluation configuration.
- Reproducibility settings.

## 2. Agent configuration

Each agent can independently configure:

| Group | Settings |
|---|---|
| Identity | Name, description, avatar/color, profile |
| Model | Provider, model, keep-alive/residency preference |
| Generation | Temperature, top_p, top_k, repeat penalty, seed, context limit, output limit |
| Instructions | System prompt, role, persona, constraints, language |
| Goals | Primary goal, subgoals, priorities, success criteria |
| Autonomy | Initiative, planning cadence, action budget, ask-human policy |
| Decision cycle | Turn frequency, event triggers, maximum consecutive turns |
| Tools | Enabled tools, per-tool permissions, approval requirements |
| Memory | Enabled layers, retrieval limit, retention, write policy |
| Communication | Allowed recipients, broadcast, private messages, shared channels |
| Limits | Max turns, token budget, wall-clock budget, error budget |
| Evaluation | Custom metrics and success/failure conditions |

Not every model supports every generation parameter or tool-calling feature. The provider adapter must report capabilities and the UI must explain unsupported settings rather than silently pretending they work.

## 3. Environment configuration

Environment settings are environment-specific and schema-driven:
- World dimensions and topology.
- Available locations and entities.
- Resource types, quantities, replenishment, and scarcity.
- Time scale and advancement rules.
- Weather, hazards, and random events.
- Action catalog and action costs.
- Observation visibility and information asymmetry.
- World persistence and reset behavior.
- Agent spawning and initial conditions.
- Win, loss, and termination rules.

Users must be able to save environment presets and clone them per experiment.

## 4. Autonomy and policy controls

Autonomy must not be a single opaque slider. Offer understandable controls:
- Initiative: reactive to proactive.
- Planning: no explicit plan, short horizon, configurable long horizon.
- Action selection: model-selected among tools or constrained action menus.
- Human intervention: never, on denied actions, on critical decisions, or every action.
- Memory writes: disabled, user-approved, policy-controlled, or agent-proposed.
- Tool permissions: disabled, read-only, simulated state changes, or approved external actions.
- Turn and resource budgets.

Show the effective permissions on the experiment review screen before execution.

## 5. Scheduler configuration

Configurable policies:
- Sequential round-robin (initial default).
- Fixed turn order.
- Event-driven activation.
- Bounded parallel execution (later).
- Real-time pacing or accelerated simulation time.

Scheduling must avoid race conditions in environment state. Parallel model requests can be collected, but environment mutations should be serialized unless an environment explicitly supports transactional concurrency.

## 6. Communication configuration

- Disabled / isolated agents.
- Direct messages.
- Group channel.
- Broadcast.
- Shared bulletin board.
- Structured negotiation or voting protocol.

Access can be configured per agent and channel. Message delivery should be visible in the event timeline.

## 7. Experiment limits

All experiments should support:
- Maximum agent turns.
- Maximum provider requests.
- Maximum total generated tokens where available.
- Maximum wall-clock duration.
- Maximum tool calls per turn and per run.
- Maximum error count.
- Stop conditions and user stop/pause controls.

## 8. Profiles, presets, and inheritance

Provide reusable presets for:
- Agent personas.
- Model parameter sets.
- Tool permission sets.
- Memory policies.
- Environment templates.
- Scheduler and communication policies.
- Evaluation suites.

Support inheritance with explicit overrides. At run start, resolve all inheritance into an immutable effective configuration snapshot so runs remain reproducible after profiles change.

## 9. Configuration UX

- Provide basic and advanced modes without hiding the existence of advanced settings.
- Display defaults and explain their effects.
- Validate inline and show provider capability warnings.
- Support import/export, clone, reset-to-default, and version history.
- Never silently coerce invalid or unsupported values.
- Allow experiment-specific overrides without mutating reusable profiles.
