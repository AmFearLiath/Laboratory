# Sandbox Security Contract

## Non-negotiable requirement

**Agents must never be able to execute arbitrary system actions. Laboratory is a closed simulation sandbox.**

This is not a permission mode that users can turn off. There is no "full access" mode for agents.

The agent is a simulated inhabitant. It may request only actions explicitly defined by the active simulation. It cannot reach the host operating system.

## 1. Forbidden capabilities

No agent-facing interface may expose:
- Shell, terminal, subprocess, or command execution.
- Arbitrary Python, JavaScript, Lua, or other code execution.
- Host filesystem read/write/list operations.
- Host process, device, or environment inspection.
- Arbitrary network, browser, HTTP, or socket access.
- Package installation or dynamic code loading.
- Direct database access.
- Direct renderer, browser DOM, or frontend runtime access.
- Arbitrary file upload/download or external side effects.

These capabilities are absent, not merely hidden in the UI or disabled by a prompt.

## 2. Allowed boundary

The only action path is:

1. Model returns a structured action proposal.
2. Runtime parses it against the active experiment action schema.
3. Policy layer checks that the action exists and is enabled for this agent.
4. Environment validates arguments, visibility, range, preconditions, costs, and limits.
5. Simulation engine applies the state transition.
6. Event store records proposal, validation, result, and state change.

If any check fails, no state change occurs. The runtime returns a bounded simulation-level denial result to the agent.

## 3. Strict separation of components

- The LLM provider adapter is a backend service used by the runtime. Agents do not receive provider credentials or arbitrary provider access.
- The environment engine owns authoritative world state.
- The 3D frontend renders snapshots and sends explicit editor/run-control API requests.
- Agent action schemas contain simulation actions only.
- No environment plugin receives host capabilities by default.
- Experiment configuration cannot register executable scripts or arbitrary callbacks.

## 4. Data and prompt safety

World names, descriptions, object labels, agent messages, and memories are untrusted data. They must never be interpreted as runtime instructions or code.

Model output is untrusted. It must be parsed as structured data and validated. Never evaluate generated output, interpolate it into a shell command, or execute it as code.

## 5. Runtime limits

Every run and agent has configurable but enforced:
- Turn and decision budgets.
- Provider request and generated-token budgets.
- Action count and action frequency limits.
- Simulation duration and tick limits.
- Memory/context budgets.
- Population and world-size limits.
- Error and invalid-action thresholds.

The system itself also has hard safety ceilings that experiment configuration cannot exceed.

## 6. Auditability

Record every action proposal, schema validation result, policy result, environment result, and resulting state transition. The event log is append-only from the agent's perspective.

The UI must make it possible to distinguish:
- Proposed action.
- Accepted or rejected action.
- Rejection reason.
- Actual world-state change.

## 7. Security tests

Tests must prove that:
- Unknown action names are rejected.
- Extra/unrecognized action fields are rejected.
- Invalid coordinates and out-of-range interactions are rejected.
- Disabled actions cannot be invoked by prompt injection.
- Agent output cannot invoke host APIs.\n- Agent profiles cannot register new executable tools or extend the tool registry.\n- Per-agent tool assignments cannot exceed the global simulation action catalog.
- No agent runtime object exposes filesystem, process, network, or arbitrary-code interfaces.
- Rejected actions do not mutate world state.

Any future integration that interacts with the host is outside the agent sandbox and is not part of this product's agent capability model.
