# Central Laboratory Intelligence

## Purpose

Laboratory is an extensible AI-agent research and testing environment. In addition to simulated agents, it provides a **Central Laboratory Intelligence (CLI)**: the user's conversational control plane for configuring, operating, observing, and evaluating the laboratory.

The Central Intelligence is not one of the simulated inhabitants. It is an application-level assistant that coordinates Laboratory subsystems on behalf of the user. It may reason about experiments, explain configuration, prepare experiment drafts, inspect results, and request supported laboratory operations.

The Central Intelligence must never bypass the same hard application boundaries that protect the rest of Laboratory. It has no unrestricted shell, subprocess, filesystem, browser, database, network, or arbitrary-code execution capability. User-facing laboratory operations are exposed through explicit, typed, bounded application services. High-impact operations such as deleting experiments, overwriting configurations, or starting expensive runs require an explicit user confirmation policy.

## Responsibilities

### 1. User interaction and laboratory guidance
- Conversational interface for questions, commands, and experiment planning.
- Explain available features, settings, limitations, and validation errors.
- Guide users through building worlds, defining agents, selecting models, and configuring runs.
- Translate natural-language requests into proposed, reviewable configuration changes.
- Maintain user preferences and project context in a dedicated, inspectable memory.

### 2. Experiment design
- Draft experiment definitions from a user's research question.
- Recommend variables, control groups, populations, model assignments, run limits, and metrics.
- Identify confounding variables and incompatible settings.
- Prepare multiple experiment variants for comparison.
- Explain which parts are assumptions and which are configured facts.
- Never silently alter an approved experiment snapshot.

### 3. Laboratory orchestration
The Central Intelligence may call only explicit application services, for example:
- list_projects / inspect_project
- list_worlds / inspect_world
- validate_experiment
- create_experiment_draft
- update_experiment_draft
- compare_experiment_configs
- estimate_run_cost
- request_run_start
- pause_run / resume_run / stop_run
- inspect_run_status
- query_events / query_metrics
- compare_runs / prepare_report

These are application operations with typed schemas, authorization, validation, audit events, and bounded resource use—not a generic tool executor. Mutating operations must have explicit policies. A draft can be edited freely within its draft lifecycle; an immutable run snapshot cannot be rewritten.

### 4. Observation and interpretation
- Summarize live runs from recorded events and metrics.
- Explain agent behavior using visible model outputs, plans, structured action proposals, accepted/rejected actions, and simulation outcomes.
- Identify trends, anomalies, repeated failures, and possible causal hypotheses.
- Distinguish observation from interpretation and speculation.
- Generate post-run reports and propose follow-up experiments.

Do not expose or claim access to hidden model chain-of-thought. The Central Intelligence may analyze available outputs and recorded behavior, not private internal reasoning that the provider does not expose.

### 5. Agent and world assistance
- Help create agent profiles, roles, tasks, needs, memories, and permitted simulation tools.
- Help create world layouts and simulation rule sets.
- Recommend profile and world presets.
- Explain compatibility and resource constraints.
- Generate structured configuration drafts, never executable code or arbitrary callbacks.

## Architectural placement

```text
User
  |
Central Intelligence UI / conversation
  |
Central Intelligence Runtime
  +-- Conversation and user-context manager
  +-- Planner / experiment designer
  +-- Policy and confirmation layer
  +-- Typed Laboratory Operations API
  +-- Result interpretation and report builder
  |
Application Services
  +-- Project / configuration service
  +-- Experiment validation and snapshot service
  +-- Run orchestrator and scheduler
  +-- Event / metrics query service
  |
Simulation Engine <----> Agent Runtime <----> Model Provider Adapters
  |
Authoritative world state and event stream
```

The Central Intelligence is above application services as a coordinator, not above security controls. It cannot reach internal implementation objects directly. It invokes only published application service contracts.

## Model/provider strategy

The Central Intelligence may use a separately selected model from simulated agents. Configuration should support:
- Provider and model selection.
- Local-only mode and optional cloud-provider mode.
- Separate generation parameters and context budget.
- Model availability and warm-up status.
- Request/token budgets and optional cost ceilings.
- Failover policy, disabled by default unless explicitly configured.
- Clear indication of which data is sent to which provider.

Default recommendation: use a local Ollama model for the Central Intelligence and keep agent models independently configurable. The user must be able to assign one shared model, different models per role, or dedicated models to the Central Intelligence and agents.

## Memory

Central Intelligence memory is separate from simulated-agent memory and from experiment event history.

Possible stores:
- User preferences and interface choices.
- Project-level knowledge and glossary.
- Experiment design decisions and rationale summaries.
- References to prior runs and reports.
- Reusable templates and playbooks.

Memory must be inspectable, editable, exportable, and deletable by the user. It must have explicit retention and privacy controls. Memory is data; it cannot grant capabilities, change policies, or silently rewrite saved experiments.

## Extensibility contracts

The Central Intelligence uses versioned capability manifests for application services. A capability declaration includes:
- Stable identifier and version.
- Description and intended purpose.
- Strict input/output schema.
- Read/write classification.
- Required user authorization or confirmation.
- Resource limits and timeout.
- Audit event requirements.
- Availability and compatibility metadata.

Extensions may contribute new application-level capabilities only through reviewed, explicitly registered interfaces. No natural-language tool definition, prompt, plugin manifest, or agent profile can create executable capabilities at runtime.

## Safety and authorization

- Central Intelligence is not trusted to enforce its own safety.
- Every operation is validated by the receiving application service.
- Read-only queries are separated from state-changing operations.
- Draft mutation is separated from run-state mutation.
- Destructive operations require confirmation and are auditable.
- Run start requires preflight validation and configured resource ceilings.
- Pause, resume, and stop are explicit run-control operations.
- No tool can enable host access for the Central Intelligence or simulated agents.
- Prompt injection in imported files, world descriptions, agent messages, web content, or run logs is treated as untrusted data.
- The model cannot approve its own confirmation request.

## Interface concept

The Central Intelligence should be available as a persistent assistant panel across Laboratory. It can:
- Explain the current project or selected agent.
- Inspect the selected world, experiment, or run.
- Prepare changes in a draft.
- Show a diff before applying a configuration change.
- Explain preflight warnings.
- Start, pause, or stop runs through explicit controls.
- Summarize events and prepare reports.

The assistant must not become a modal bottleneck. All important settings and operations remain available through direct UI controls.

## Initial implementation stages

1. Typed read-only operations: inspect project, provider status, models, configurations, runs, events.
2. Conversation UI and provider selection for the Central Intelligence.
3. Configuration drafting and diff/validation workflow.
4. Explicit run-control requests with confirmation and audit events.
5. Experiment design assistance and report generation.
6. Versioned capability registry for future Laboratory modules.

## Non-goals

The Central Intelligence is not:
- A general-purpose operating-system agent.
- An unrestricted computer-use agent.
- A shell, code interpreter, or arbitrary automation platform.
- A replacement for deterministic validation or simulation rules.
- A simulated inhabitant whose actions alter the world directly.
