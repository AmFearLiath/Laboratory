# Configuration model

Configuration is a first-class product feature. All meaningful experiment behavior must be controllable through validated settings, with sensible defaults and clear UI controls.

The examples below describe conceptual domains. Concrete versioned schemas will be introduced with implementation.

## 1. Experiment

An experiment includes:
- Identity: id, name, description, tags, schema version.
- Provider and model assignments.
- World definition and world configuration.
- Agent population and individual agent instances.
- Simulation rules and environment systems.
- Scheduler, simulation time, and communication policies.
- Run limits, stop conditions, evaluation, and reproducibility settings.

## 2. Agent configuration

Each agent can independently configure:

| Group | Settings |
|---|---|
| Identity | Name, description, avatar/color, profile |
| Model | Provider, model, model residency preference |
| Generation | Temperature, top_p, top_k, repeat penalty, seed, context and output limits |
| Instructions | System prompt, role, persona, constraints, language |
| Goals | Primary goal, subgoals, priorities, success criteria |
| Autonomy | Initiative, planning horizon, decision cadence, action budget |
| Senses | Visual/spatial/auditory channels, range, detail, visibility |
| Needs/state | Enabled needs, initial values, thresholds, decay/recovery |
| Capabilities | Enabled simulation action categories and per-action limits |
| Memory | Working, episodic, semantic, shared memory; retrieval and retention |
| Social | Communication channels, trust/relationship model, group permissions |
| Limits | Max turns, token budget, provider requests, error budget |
| Evaluation | Custom metrics and success/failure conditions |

## 3. Population configuration

- Initial, minimum, and maximum population.
- Spawn zones, spawn positions, and placement strategy.
- Initial groups, relationships, and knowledge.
- Initial needs, health, energy, inventory, and capabilities.
- Optional population dynamics: birth/reproduction, aging, death, arrival, departure.
- Rules for introducing new agents during a run.

Each population feature is independently enabled. Agent count is checked against hard safety ceilings and an estimated model workload before a run starts.

## 4. World layout and terrain

- World dimensions, boundaries, and topology.
- Terrain generation: flat, seeded noise, heightmap, hand-edited, or preset.
- Height, slope, walkability, movement cost, and collision.
- Biomes and their distribution.
- Land/water ratio, rivers, lakes, coastlines, and elevation.
- Spawn zones, safe/restricted zones, and points of interest.
- Navigation grid/resolution and pathfinding parameters.
- Random seed and generator version.

## 5. Objects and resources

- Object categories and object presets.
- Placement, rotation, scale, collision, and interaction range.
- Resource type, amount, quality, availability, and scarcity.
- Gathering/consumption costs and cooldowns.
- Regeneration, growth, decay, depletion, and respawn rules.
- Object durability, state transitions, and ownership if enabled.

## 6. Environment conditions

Each system can be independently enabled or disabled:
- Day/night cycle and duration.
- Simulation time mode and speed.
- Temperature, humidity, weather, wind, and seasons.
- Visibility, lighting, and sensory conditions.
- Environmental hazards and event frequency.
- Resource replenishment and environmental recovery.

A deliberately simple world must be possible: no weather, no hunger, no seasons, static resources, and no population growth.

## 7. Simulation rules

Rules are explicit, inspectable, versioned, and bounded:
- Movement and navigation.
- Perception and visibility.
- Object interaction.
- Resource gathering and consumption.
- Needs, health, injury, recovery, and death.
- Communication and social relationships.
- Cooperation, ownership, conflict, and group behavior.
- Time, weather, and event effects.

Each rule can be enabled, disabled, or configured within validated bounds. Unsupported rules are not implied to exist merely because a setting appears in the UI.

## 8. Agent autonomy and action policy

Autonomy is not one opaque slider. Configure:
- Initiative: reactive to proactive.
- Planning: no explicit plan, short horizon, configurable long horizon.
- Action selection: model proposes only from the active simulation action catalog.
- Decision cadence and maximum consecutive turns.
- Human observation/intervention controls.
- Memory read/write policy.
- Per-action enablement, cost, range, cooldown, and frequency limits.

**There is no host access mode.** No experiment or agent profile can enable shell, filesystem, process, arbitrary code, browser, database, or arbitrary network actions. The only possible agent actions affect the simulated world through validated simulation rules.

## 9. Scheduler and simulation time

- Sequential round-robin or fixed turn order.
- Event-triggered activation (later).
- Simulation ticks per agent decision.
- Paused, turn-based, real-time, or accelerated simulation clock.
- Maximum turns, ticks, provider requests, generated tokens, and wall-clock duration.

Initial implementation uses sequential scheduling and discrete ticks to keep state transitions understandable and reproducible.

## 10. Communication

- Disabled / isolated agents.
- Direct messages.
- Group channels.
- Broadcast.
- Shared bulletin board.
- Optional structured negotiation or voting.

Access is configured per agent and channel. Message delivery and outcomes are visible in the event timeline.

## 11. World Editor and visual configuration

The 3D World Editor provides:
- Low-poly polygonal terrain and object visualization.
- Terrain, biome, water, zone, and object editing.
- Object palette and reusable presets.
- Agent spawn placement and population preview.
- Context-sensitive property inspector.
- Navigation, perception, resource, and rule overlays.
- Undo/redo, save, clone, version history, and validation.
- Separate Edit Mode and Simulation Mode.

The renderer is a visualization client. It never owns authoritative simulation state and cannot bypass backend validation.

## 12. Profiles, presets, and inheritance

Reusable presets include:
- Agent personas and capability profiles.
- Model parameter sets.
- Memory and communication policies.
- World templates and terrain presets.
- Object/resource collections.
- Environment and simulation rule sets.
- Scheduler and evaluation suites.

Support inheritance with explicit overrides. At run start, resolve all inheritance into an immutable effective configuration snapshot.

## 13. Configuration UX

- Basic and advanced modes; advanced settings remain discoverable.
- Explain defaults and effects.
- Validate values inline and show compatibility warnings.
- Import/export, clone, reset-to-default, and version history.
- Never silently coerce invalid or unsupported values.
- Separate reusable profiles from experiment-specific overrides.
- Show a preflight summary with world preview, population, enabled rules, resource estimates, and run limits.
