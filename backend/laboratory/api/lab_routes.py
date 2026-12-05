"""Project, experiment, and bounded simulation endpoints."""
from __future__ import annotations

import json
import uuid
from datetime import datetime, timezone
from typing import Annotated, Any

from fastapi import APIRouter, Depends, HTTPException
from pydantic import BaseModel, ConfigDict, Field

from laboratory.api.routes import get_provider
from laboratory.providers.ollama import OllamaProvider, OllamaProviderError
from laboratory.simulation import ActionProposal, WorldState, parse_proposal
from laboratory.storage import decode_record, get_record, list_records, save_record

router = APIRouter(prefix="/api")
AgentProvider = Annotated[OllamaProvider, Depends(get_provider)]


def now() -> str:
    return datetime.now(timezone.utc).isoformat()


class ProjectInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=2000)


class ExperimentInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    name: str = Field(min_length=1, max_length=100)
    description: str = Field(default="", max_length=2000)
    project_id: str | None = None
    config: dict[str, Any] = Field(default_factory=dict)


class RunInput(BaseModel):
    model_config = ConfigDict(extra="forbid")
    seed: int = Field(default=1, ge=0, le=2**31 - 1)
    model: str = Field(min_length=1, max_length=200)
    max_turns: int = Field(default=10, ge=1, le=100)
    goal: str = Field(default="Explore the world, gather resources when possible, and preserve your energy.", min_length=1, max_length=1000)
    agents: list[dict[str, Any]] = Field(min_length=1, max_length=20)


@router.get("/projects", tags=["projects"])
async def projects() -> list[dict[str, Any]]:
    return [decode_record(x, ("config_json",)) for x in list_records("projects")]


@router.post("/projects", status_code=201, tags=["projects"])
async def create_project(body: ProjectInput) -> dict[str, Any]:
    timestamp, record_id = now(), str(uuid.uuid4())
    record = {"id": record_id, "name": body.name, "description": body.description,
              "config_json": "{}", "created_at": timestamp, "updated_at": timestamp}
    save_record("projects", record)
    return decode_record(record, ("config_json",))


@router.get("/experiments", tags=["experiments"])
async def experiments() -> list[dict[str, Any]]:
    return [decode_record(x, ("config_json",)) for x in list_records("experiments")]


@router.post("/experiments", status_code=201, tags=["experiments"])
async def create_experiment(body: ExperimentInput) -> dict[str, Any]:
    if body.project_id and not get_record("projects", body.project_id):
        raise HTTPException(404, "Project not found.")
    timestamp, record_id = now(), str(uuid.uuid4())
    config = body.config or {
        "world": {"width": 12, "height": 12, "resources": [{"x": 2, "y": 2, "amount": 5, "type": "food"}]},
        "simulation": {"max_turns": 10},
    }
    record = {"id": record_id, "project_id": body.project_id, "name": body.name,
              "description": body.description, "config_json": json.dumps(config),
              "created_at": timestamp, "updated_at": timestamp}
    save_record("experiments", record)
    return decode_record(record, ("config_json",))


@router.put("/experiments/{experiment_id}", tags=["experiments"])
async def update_experiment(experiment_id: str, body: ExperimentInput) -> dict[str, Any]:
    """Update a saved simulation/experiment definition without changing past runs."""
    existing = get_record("experiments", experiment_id)
    if not existing:
        raise HTTPException(404, "Experiment not found.")
    if body.project_id and not get_record("projects", body.project_id):
        raise HTTPException(404, "Project not found.")
    timestamp = now()
    config = body.config if body.config else json.loads(existing["config_json"])
    record = {
        "id": experiment_id,
        "project_id": body.project_id,
        "name": body.name,
        "description": body.description,
        "config_json": json.dumps(config, ensure_ascii=False),
        "created_at": existing["created_at"],
        "updated_at": timestamp,
    }
    save_record("experiments", record)
    return decode_record(record, ("config_json",))


@router.get("/experiments/{experiment_id}", tags=["experiments"])
async def get_experiment(experiment_id: str) -> dict[str, Any]:
    record = get_record("experiments", experiment_id)
    if not record:
        raise HTTPException(404, "Experiment not found.")
    return decode_record(record, ("config_json",))


@router.post("/experiments/{experiment_id}/runs", status_code=201, tags=["simulation"])
async def start_run(experiment_id: str, body: RunInput, provider: AgentProvider) -> dict[str, Any]:
    experiment = get_record("experiments", experiment_id)
    if not experiment:
        raise HTTPException(404, "Experiment not found.")
    config = json.loads(experiment["config_json"])
    world_config = config.get("world", {})
    world = WorldState(world_config, body.seed)
    for index, agent in enumerate(body.agents):
        agent_id = str(agent.get("id") or f"agent-{index + 1}")
        try:
            world.add_agent(agent_id, str(agent.get("name") or agent_id),
                            int(agent.get("x", index % world.width)),
                            int(agent.get("y", index // world.width)))
        except (ValueError, TypeError) as exc:
            raise HTTPException(422, str(exc)) from exc

    run_id = str(uuid.uuid4())
    world.emit("run_started", {"goal": body.goal, "model": body.model,
                              "agent_count": len(body.agents), "max_turns": body.max_turns})
    system_prompt = (
        "You are an inhabitant of a closed grid-world simulation. Choose exactly one "
        "action from the supplied catalog. Return ONLY JSON with keys action and arguments. "
        "Never request or describe external tools, code execution, files, shell, or network. "
        "Those capabilities do not exist. Decide from the observation and your goal. " 
        "Manage your needs intelligently: eat only when food_inventory is available and hunger matters; " 
        "rest when energy is low. Gather food to survive, but remember that materials are not edible. " 
        "Consider nearby agents and your private memories when deciding whether to communicate."
    )
    for _turn in range(body.max_turns):
        for agent_id, agent in list(world.agents.items()):
            if agent["energy"] <= 0:
                continue
            observation = world.observe(agent_id)
            agent_config = next((item for item in body.agents if str(item.get("id") or "") == agent_id), {})
            goal = str(agent_config.get("task") or body.goal).strip()[:1000]
            profile = str(agent_config.get("profile") or "Independent inhabitant").strip()[:500]
            context = str(agent_config.get("context") or "").strip()[:2000]
            agent_model = str(agent_config.get("model") or body.model).strip()[:200]
            agent_system_prompt = system_prompt + f" Your identity/profile: {profile}. Stay consistent with this identity."
            prompt = json.dumps({"name": agent.get("name"), "task": goal, "context": context,
                                 "observation": observation}, ensure_ascii=False)
            try:
                response = await provider.chat(
                    model=agent_model,
                    messages=[{"role": "system", "content": agent_system_prompt},
                              {"role": "user", "content": prompt}],
                    options={"temperature": 0.2, "num_predict": 160},
                )
                content = response.get("message", {}).get("content", "")
                proposal = parse_proposal(content)
                world.emit("agent_decision_context", {"agent_id": agent_id, "profile": profile,
                                                       "task": goal, "model": agent_model})
                world.emit("action_proposed", {"agent_id": agent_id,
                                               "action": proposal.action,
                                               "arguments": proposal.arguments})
                world.apply(agent_id, proposal)
            except OllamaProviderError as exc:
                world.emit("agent_error", {"agent_id": agent_id, "error": str(exc)})
                raise HTTPException(502, str(exc)) from exc
            except ValueError as exc:
                world.emit("agent_error", {"agent_id": agent_id, "error": str(exc)})
                world.reject(agent_id, "invalid_output", str(exc))
        world.advance()

    timestamp = now()
    record = {"id": run_id, "experiment_id": experiment_id, "status": "completed",
              "seed": body.seed, "state_json": json.dumps(world.snapshot()),
              "events_json": json.dumps(world.events), "created_at": timestamp,
              "updated_at": timestamp}
    save_record("runs", record)
    return {"id": run_id, "experiment_id": experiment_id, "status": "completed",
            "seed": body.seed, "state": world.snapshot(), "events": world.events}


@router.get("/runs", tags=["simulation"])
async def runs() -> list[dict[str, Any]]:
    return [decode_record(x, ("state_json", "events_json")) for x in list_records("runs")]


@router.get("/runs/{run_id}", tags=["simulation"])
async def get_run(run_id: str) -> dict[str, Any]:
    record = get_record("runs", run_id)
    if not record:
        raise HTTPException(404, "Run not found.")
    return decode_record(record, ("state_json", "events_json"))
