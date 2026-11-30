# Laboratory Assistant

The Laboratory Assistant is a user-invoked configuration and advisory assistant, not an autonomous agent or a second agent platform.

## Responsibilities

- Explain Laboratory modules, configuration fields, compatibility, and limitations.
- Help draft agent profiles, world definitions, and experiment configurations.
- Validate proposed configurations and identify contradictions or resource risks.
- Help compare experiment definitions and interpret recorded events and metrics.
- Keep suggestions reviewable; the user remains in control of saving and starting runs.

## Explicit non-goals

The Assistant does not run persistent background missions, independently create goals, or act as a simulated inhabitant. It does not possess general host access. It cannot run shell commands, execute arbitrary code, browse arbitrary websites, or access the host filesystem.

## Integration boundary

When implemented, the Assistant will use a separately selected Ollama model and a small set of typed Laboratory application services. Those services validate every request. It can prepare configuration drafts; Laboratory remains responsible for schema validation, persistence, authorization, and run execution.

The Assistant's model and conversation context are separate from the models assigned to simulated agents. It must not be granted the agent action interface, and agents must not inherit Assistant capabilities.

## Current implementation status

The current release does not yet include the conversational Assistant. This document records the intended design so the feature can be implemented without expanding the security boundary.
