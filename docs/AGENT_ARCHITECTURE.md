# Agent Architecture

This document records the agreed direction for independently configurable agents in the Laboratory. It describes the target architecture, not a claim that all of these capabilities are already implemented.

## 1. Core principle

An experiment contains a population of independent agent instances. Every agent has its own identity, profile, task, model assignment, optional context, and private memory. Agents act in the same simulation environment, but they do not automatically share internal prompts, thoughts, or memories.

The environment is independent of the agents. The same environment definition can be reused with different populations, models, and experiment settings.

## 2. Agent instance configuration

Each agent instance should support the following fields:

| Field | Required | Purpose |
|---|---:|---|
| Name | Yes | Display name and in-world identity |
| Profile | Yes | Reusable role/personality template, selectable and customizable |
| Task | Yes | Individual assignment or objective for this experiment |
| Provider | Yes | Provider identifier, initially `ollama` |
| Model | Yes | Exact model identifier available from the selected provider |
| Additional context | No | Optional agent-specific background and starting information |
| Memory configuration | No | Memory behavior and retention settings, with an individual memory namespace by default |

The profile is a reusable starting template, not the agent itself. An experiment may create multiple instances from the same profile, each with a different name, task, model, context, and memory.

### Optional context

Additional context should be structured into optional fields rather than one mandatory large prompt:

- Background: personal or historical context.
- Traits: behavioral tendencies and strengths.
- Knowledge: information the agent is told at the start.
- Constraints: agent-specific rules and limitations within the simulation.
- Communication style: preferred tone or manner of expression.
- Initial beliefs: assumptions the agent starts with, which may later change.

The task remains separate from the profile and context so it can be changed between experiments without rewriting the profile.

## 3. Model assignment and provider gateway

Every agent can select its own provider and model. The first implementation targets Ollama. The architecture must not bind agent runtime logic directly to Ollama.

A provider gateway resolves a provider/model assignment and delegates generation to a provider adapter behind a shared interface. Future adapters may include OpenAI/ChatGPT, Google Gemini, Anthropic Claude, and other compatible providers.

Provider capabilities and differences must be normalized where possible, while provider-specific settings remain explicitly scoped to that adapter. A missing capability must be reported rather than silently simulated.

The model assignment belongs to the agent instance, not globally to the experiment. An experiment may still offer a default provider/model as a convenience, but each agent can override it.

## 4. Individual memory

Every agent receives a logically isolated memory namespace. No agent can directly query another agent's private memory.

Memory is divided into conceptual categories:

- Working memory: current observations, active plans, and short-lived context.
- Episodic memory: events and experiences the agent has personally experienced.
- Semantic memory: facts and knowledge the agent has learned.
- Task memory: goals, progress, decisions, and unresolved tasks.

Memory is not simply an ever-growing chat transcript. The memory subsystem decides what to retain, retrieve, summarize, or forget according to explicit configuration and bounded policies.

An agent may learn something about another agent only through permitted in-world observation, communication, or shared events. The resulting knowledge is stored in the receiving agent's own memory. There is no implicit cross-agent memory access.

A future experiment-level shared knowledge space may be considered separately, but it is not part of the current agreed default.

## 5. Agent lifecycle and decision cycle

The target decision cycle is:

1. Observe: receive a bounded view of the current environment and relevant visible events.
2. Recall: retrieve relevant entries from this agent's own memory.
3. Assess: interpret the situation in light of its profile, task, context, and memories.
4. Decide: propose one action using the finite action schema available in the environment.
5. Validate: the simulation engine validates the proposal against the action catalog and world rules.
6. Act: the simulation engine applies an accepted action to the world state.
7. Learn: the agent's own memory subsystem records selected outcomes and experiences.

The simulation engine remains authoritative. Model output is an untrusted proposal, never executable code or an instruction to access the host system.

## 6. Communication and knowledge boundaries

Agents may communicate through explicit, validated in-world messages when the environment supports that action. A message is an event in the shared world, not a direct call into another agent's prompt or memory.

An agent may receive only information allowed by its observation and communication rules. The same principle applies to environment state: hidden information must not leak into prompts.

## 7. Persistence and reproducibility

Agent definitions, profile references, model assignments, memory settings, experiment population membership, and run configuration should be persisted independently where practical.

Each run should record enough configuration to identify:
- Agent instance and profile versions.
- Provider and exact model identifier per agent.
- Relevant generation settings.
- Initial memory state or a reproducible memory snapshot reference.
- Environment definition and seed.
- Events and validated actions.

This enables later comparison between agents and experiments without confusing changes in model, profile, memory, or environment.

## 8. Security boundary

The existing Laboratory sandbox boundary remains mandatory:

- Agents have no host filesystem, shell, subprocess, browser, arbitrary network, database, or arbitrary code execution access.
- Agents cannot install or execute plugins or scripts.
- Model output is treated as untrusted data.
- Agents can only propose finite, predefined simulation actions.
- Only the simulation engine may validate and apply actions to its own world state.
- No setting or provider adapter may bypass these restrictions.

## 9. Implementation status

The current MVP has a basic sequential grid-world run, a small closed action catalog, and a shared run-level goal. The reusable profile editor, per-agent model assignments, isolated persistent memories, and provider gateway are future implementation work. This document records the agreed target and must not be interpreted as a feature-completion checklist.
