# Extensibility and Module Architecture

## Product principle

Laboratory must be designed as an extensible platform, not a one-off simulation. New domains, agent capabilities, simulation systems, model providers, visual representations, evaluation methods, and user-interface modules should be addable without rewriting the core.

Extensibility must not weaken the sandbox. Extension points are explicit contracts, not unrestricted code execution by agents.

## Extension domains

1. **Model providers** — Ollama first; future local and cloud providers through a normalized adapter.
2. **Agent capabilities** — typed simulation-only tools and action schemas.
3. **Agent systems** — memory backends, planning strategies, needs, communication, and social models.
4. **Simulation systems** — environment, ecology, economy, physics approximations, hazards, and population dynamics.
5. **World generators** — terrain, biomes, resources, structures, scenario presets.
6. **Visual presentation** — primitive renderers, asset mappings, animation and effects packs.
7. **Evaluation** — metrics, scoring functions, experiment protocols, statistical summaries.
8. **Data connectors** — controlled import/export formats, not agent-facing arbitrary network tools.
9. **Central Intelligence capabilities** — typed application operations such as inspect, validate, draft, run control, and report.
10. **UI modules** — editor panels, inspectors, dashboards, and visualization layers.

## Core versus extension

The core owns:
- Application lifecycle and API.
- Security and authorization.
- Versioned schemas and migration.
- Provider interface.
- Simulation state and tick ordering.
- Action validation and policy enforcement.
- Event log and reproducibility.
- Extension registration and compatibility checks.

Extensions provide implementations behind approved interfaces. They do not replace or bypass core security, persistence integrity, or authoritative simulation state.

## Extension manifest

Every extension must declare a versioned manifest containing:
- id, name, version, description, author.
- extension type and API compatibility range.
- provided contracts/capabilities.
- required dependencies and optional dependencies.
- configuration schema and defaults.
- declared data inputs/outputs.
- resource and execution budgets.
- permissions required by the host application.
- provenance, integrity metadata, and license information.

Unknown fields, unsupported versions, undeclared capabilities, and incompatible dependencies must fail validation.

## Trusted extension execution

A Python extension loaded in-process is ordinary application code and can inherit the backend process's privileges. It is therefore not safe to treat arbitrary third-party plugins as sandboxed merely because their manifest claims limited permissions.

Initial policy:
- No third-party executable plugins in the first release.
- Built-in modules and reviewed first-party extensions only.
- Declarative presets, schemas, and data packs may be imported after strict validation.
- Future executable extensions require a separately designed isolation boundary, threat model, review process, and explicit user approval.
- Agent-authored or experiment-authored scripts are never supported.

## Capability registration

Capabilities must be registered by trusted application code and have:
- Stable capability id and version.
- Typed input/output schema with strict extra-field rejection.
- Access classification (read-only, draft mutation, run control).
- Authorization/confirmation policy.
- Rate, cost, timeout, and resource limits.
- Audit event names.
- Feature-flag and dependency requirements.

The Central Intelligence and agents receive separate capability namespaces:
- Central Intelligence: typed application operations.
- Simulated agents: simulation-only tools and actions.

There is no shared generic executor and no capability may be promoted from one namespace to the other implicitly.

## Compatibility and lifecycle

- Semantic versioning for public contracts.
- Explicit migration functions for configuration changes.
- Dependency graph validation before activation.
- Enable/disable at application level for approved modules.
- Extension health and compatibility status visible in the UI.
- Extension removal must preserve or explicitly migrate experiment snapshots that reference it.
- Reproducible runs pin the exact extension versions and configuration hashes used.

## Data and visual asset packs

Data-only packs may include:
- World presets and generator parameters.
- Primitive visual descriptors.
- User-supplied static 3D assets and materials.
- Agent role/task templates.
- Evaluation definitions using a constrained declarative schema.
- Documentation and examples.

Imported content is untrusted data. Validate file types, sizes, paths, references, schemas, and resource budgets. Assets cannot embed executable scripts. Missing assets fall back to primitive geometry.

## Testing requirements

Every extension contract needs:
- Schema validation tests.
- Compatibility tests.
- Resource-limit tests.
- Failure and rollback behavior.
- Security tests for undeclared capability attempts.
- Reproducibility tests where extension output affects experiment state.
