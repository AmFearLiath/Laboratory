# 3D World and World Editor

## Product direction

Laboratory is a configurable simulated habitat for AI agents. Agents do not merely exchange chat messages: they inhabit a visual 3D world, receive observations from that world, and interact with it only through a finite set of simulation actions.

The first visual style is deliberately primitive-first: colored polygons and basic geometric solids are enough. No external assets, detailed models, or textures are required for the simulation to work. Clear silhouettes, readable terrain, agent states, and useful inspection overlays matter more than visual fidelity.

The renderer must support two interchangeable presentation levels:

1. **Primitive mode (default):** procedural geometry such as boxes, capsules, cylinders, spheres, planes, and low-poly meshes, using configurable colors and simple materials. Every agent, resource, structure, and terrain feature must have a usable primitive representation.
2. **Asset-enhanced mode (optional):** users may assign models, materials, textures, animations, particles, and lighting presets to existing world and agent types. Assets enrich presentation only; they never define simulation behavior or become required dependencies.

A stable visual descriptor / asset mapping layer connects simulation entity types to renderer representations. Missing, invalid, or unloaded assets always fall back to a primitive representation. Switching visual mode or replacing an asset must not change entity identity, rules, coordinates, collision logic, or experiment results.

## 1. World Editor

The World Editor is a first-class part of the application. Users must be able to create, configure, save, clone, and version worlds before running an experiment.

### World layout
- World dimensions and playable boundaries.
- Terrain generation mode: flat, heightmap, noise-based, hand-edited, or assembled from presets.
- Terrain height, slope, walkability, and movement cost.
- Biomes and biome distribution.
- Land/water ratio, water bodies, rivers, coastlines, and elevation.
- Spawn zones, safe zones, restricted zones, and points of interest.
- Navigation and collision settings.
- Optional world symmetry and deterministic random seed.

### Objects and structures
- Place, move, rotate, resize, duplicate, and remove approved world objects.
- Configure object categories, interaction types, collision, durability, and resource contents.
- Place vegetation, rocks, food sources, water sources, shelters, and decorative objects.
- Define object respawn, growth, decay, depletion, and regeneration rules.
- Save reusable object and structure presets.

### Environment and conditions
- Day/night cycle and configurable duration.
- Time progression: paused, turn-based, real-time, or accelerated.
- Temperature, humidity, weather, wind, and seasonal changes where enabled.
- Resource availability, replenishment, scarcity, and distribution.
- Environmental hazards and their intensity/frequency.
- Visibility, lighting, and sensory ranges.
- Environmental changes may be deterministic or seeded-random.

Every category must be independently switchable. A world can be intentionally minimal: for example, no weather, no hunger, no seasons, and no resource regeneration.

## 2. Population and agent placement

World configuration controls:
- Minimum, maximum, and initial agent population.
- Agent spawn locations or spawn-zone rules.
- Whether agents start together, separately, or in groups.
- Initial needs, health, energy, inventory, knowledge, and relationships.
- Agent species/types or capability profiles, if the experiment uses them.
- Population growth, reproduction, arrival, departure, aging, and death rules, each independently enabled.
- Whether new agents may be introduced during a run and under what explicit experiment rule.

Agent count is not just a visual setting. It must be validated against model scheduling, context budgets, hardware capacity, and experiment limits. The UI should show an estimated workload before starting.

## 3. Simulation rules

Users can configure world rules by domain:
- Movement and navigation.
- Perception and visibility.
- Object interaction.
- Resource gathering and consumption.
- Needs and status changes.
- Health, injury, recovery, and death.
- Communication and social relationships.
- Ownership, cooperation, conflict, and group behavior.
- Time, event, and environmental effects.

Rules are explicit, inspectable, and versioned. A rule can be enabled, disabled, or configured with bounded parameters. The first release should implement a small, well-defined rule set rather than pretending every imaginable life simulation feature already exists.

## 4. Agent perception and actions

The 3D renderer is not the agent's direct sensory interface. The simulation computes an observation for each agent according to its configured senses and visibility rules.

Possible observation channels:
- Visual: nearby entities, terrain, object appearance, visible state cues.
- Spatial: position, direction, distance, traversable paths.
- Auditory: configured sound events and coarse direction/distance.
- Internal: needs, health, energy, inventory, and memory.
- Social: visible agents, known relationships, received messages.

Observation detail and range are configurable per agent type. The runtime converts observations into bounded, structured model context.

Actions are finite and environment-defined, for example:
- move_to / move_direction
- look / inspect_nearby
- gather / consume
- interact_with_object
- rest
- communicate
- build_from_approved_blueprint (only if enabled)

The environment validates preconditions, range, cost, cooldown, and consequences. The model cannot write coordinates directly into world state or invoke arbitrary code.

## 5. Simulation time and scheduling

Keep model decision time distinct from world simulation time:
- One agent turn may advance zero, one, or a configured number of simulation ticks.
- The scheduler decides which agents receive a decision opportunity.
- The simulation engine applies validated actions and advances world systems in a controlled order.
- The UI can pause, single-step, accelerate, or slow down a run.
- A deterministic seed and ordered event log support repeatable simulation where model output permits it.

For the initial implementation, use a sequential scheduler and discrete simulation ticks. Real-time and parallel scheduling are later extensions.

## 6. 3D visualization

The 3D client is a view of authoritative backend simulation state, not the owner of that state.

Recommended initial frontend direction:
- Three.js for rendering and camera controls.
- Low-poly procedural geometry and simple material colors.
- Orthographic and perspective camera modes.
- Orbit, pan, zoom, focus-agent, and top-down controls.
- Selection and inspection of agents, objects, terrain tiles, and zones.
- Overlays for navigation, perception range, resources, biome, spawn zones, and rule effects.
- Optional debug view for coordinates, collision, paths, and simulation ticks.

The renderer must not decide whether an action is valid. It only visualizes state and sends user editor commands or run-control commands to the API.

## 7. World Editor UX

Suggested workspace layout:
- Main area: interactive 3D viewport.
- Left panel: world hierarchy and object palette.
- Right panel: context-sensitive properties for selected world/terrain/object/zone.
- Bottom panel: timeline, simulation events, and validation messages.
- Top toolbar: edit/play mode, save, undo/redo, camera, grid, and run controls.

Separate **Edit Mode** from **Simulation Mode**. Editing a world during a run is disabled by default; live interventions must be explicit, logged experiment controls.

## 8. World validation and reproducibility

Before a run starts, validate:
- World boundaries and terrain data.
- Spawn zones and available space.
- Agent count and placement.
- Resource availability and required dependencies.
- Rule parameter ranges and incompatible combinations.
- Estimated model requests, turns, context, and run budgets.

Persist the world definition, asset/preset identifiers, generator version, seed, rule configuration, and a resolved immutable world snapshot with each run.
