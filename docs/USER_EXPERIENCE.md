# User Experience Principles

Laboratory is designed to be approachable for people who are new to AI research tools while remaining useful for experienced users.

## Core principles

1. **Start simple.** The default path exposes only the information needed for the current task.
2. **Progressive disclosure.** Advanced settings are available when needed, but remain collapsed by default.
3. **Group by purpose.** Navigation and settings are organized around the user's workflow, not internal implementation details.
4. **Explain in context.** Short explanations appear beside unfamiliar settings and actions.
5. **Sensible defaults.** A first experiment should be possible without understanding every simulation parameter.
6. **Visible consequences.** Before starting a run, users can see which experiment, model, and agent count they selected.
7. **No false affordances.** Planned capabilities must not appear as if they are already implemented.

## Main navigation

- **Workspace:** Overview, Projects
- **Models & Agents:** Model Laboratory, Playground, Agent Laboratory
- **Experiments:** Experiment Studio, Run History

Future sections such as Simulation Environments, Analysis, Memory, Extensions and Settings should be introduced when their underlying workflows are usable. Do not add empty navigation destinations merely to advertise roadmap items.

## Beginner-first workflows

### First experiment

1. Create a project (optional).
2. Create an experiment with a name and optional research question.
3. Keep the starter world defaults or expand the optional world settings.
4. Open Agent Laboratory, select an experiment and model, define an agent goal and start an autonomous run.
5. Inspect the resulting world snapshot and event timeline.

### Model exploration

1. Open Model Laboratory to see locally installed Ollama models.
2. Open Playground to select a model and have a multi-turn test conversation.
3. Use a model in a simulation only after confirming it responds as expected.

## Advanced settings

Advanced controls should be grouped in collapsible sections and use clear labels, bounded inputs and safe defaults. Never expose a setting that weakens the closed simulation security boundary.

## Visual language

Retain the existing dark, restrained visual identity, compact cards, clear hierarchy and subtle bronze accent. Prefer readable labels and explanatory text over decorative complexity. Responsive layouts must keep navigation and primary actions usable on narrow screens.
