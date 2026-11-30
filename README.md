# Laboratory

**A configurable local AI agent laboratory for experiments, sandbox worlds, and multi-agent simulations.**

Laboratory is designed to let users select local LLMs through Ollama, define agents, create or configure environments, run experiments, and observe autonomous decision-making and interactions.

The guiding principle is:

> Everything that affects an experiment should be inspectable, configurable, reproducible, and independently adjustable.

## Project status

This repository is the initial project foundation and architecture specification. The implementation is intentionally staged: establish the contracts and configuration model first, then build the runtime and UI around them.

## Core goals

- Connect to a local Ollama instance and discover installed models.
- Assign different models, roles, instructions, and runtime parameters to agents.
- Support both task-oriented sandboxes and persistent simulation worlds.
- Run single-agent and multi-agent experiments.
- Configure agent autonomy, tools, permissions, memory, communication, and decision cycles.
- Configure environment rules, resources, events, time, and consequences.
- Observe actions, tool calls, messages, state changes, and model outputs.
- Persist experiments and replay or compare their results.
- Keep provider, agent, environment, runtime, and UI concerns modular.

## Non-goals

- Ollama is not the experiment orchestrator; it is an LLM provider/runtime.
- The system must not assume that generated explanations are a faithful representation of hidden model reasoning.
- No agent should receive unrestricted host operating-system access by default.
- No experiment should silently modify model weights. Learning through memory and experience is distinct from model training.

## Product principles

1. **Configuration first:** behavior must be adjustable through explicit settings and profiles, not hard-coded experiment assumptions.
2. **Reproducibility:** record model identifiers, parameters, prompts, environment configuration, seed, and runtime version with each run.
3. **Observable behavior:** distinguish model output, selected action, tool execution, environment response, and resulting state transition.
4. **Safe autonomy:** tools are allow-listed and permissioned; destructive and external actions require explicit policy.
5. **Graceful hardware use:** scheduling, concurrency, model residency, and context limits must respect local hardware constraints.
6. **Extensible environments:** experiments should be able to add new worlds and tools without changing the core runtime.
7. **Human control:** users can pause, resume, step, stop, inspect, and intervene in a running experiment.

## Planned architecture

See [docs/ARCHITECTURE.md](docs/ARCHITECTURE.md), [docs/CONFIGURATION.md](docs/CONFIGURATION.md), and [docs/ROADMAP.md](docs/ROADMAP.md).

## Initial technology direction

- Python backend and agent runtime.
- FastAPI for the local HTTP API.
- Ollama HTTP API as the first model provider.
- SQLite for local experiment and event persistence, with a repository abstraction for future database options.
- WebSockets for live events.
- Web UI as a separate client of the backend.

These are initial defaults, not permanent constraints. Provider, storage, and UI integrations should remain replaceable.

## Safety boundary

Experiments run with explicit tool permissions. Environment tools should operate on simulation state, not the host machine. Any future host integration must be separately enabled, scoped, logged, and protected by approval rules.

## Development

Implementation instructions and the first vertical slice will be added to the roadmap. The repository currently contains the product and architecture foundation only.
