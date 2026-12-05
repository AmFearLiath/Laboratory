"""Deterministic, closed-world simulation primitives.

This module deliberately has no filesystem, process, network, or generic tool
execution interface. Agent proposals are data and can only invoke this finite
catalog of world actions.
"""
from __future__ import annotations

import random
from typing import Any

from pydantic import BaseModel, ConfigDict, Field, ValidationError


class ActionProposal(BaseModel):
    """Strictly validated model output representing one simulation action."""
    model_config = ConfigDict(extra="forbid")
    action: str = Field(min_length=1, max_length=40)
    arguments: dict[str, Any] = Field(default_factory=dict)


ACTION_CATALOG = {
    "move": "Move one cell in a cardinal direction.",
    "gather": "Collect a resource from the current cell.",
    "rest": "Recover energy at the current position.",
    "eat": "Consume one food item from your food inventory to reduce hunger.",
    "gather": "Collect the resource at your current location. Food can be eaten; materials cannot.", 
    "say": "Send a short in-world message to nearby agents.",
    "wait": "Do nothing for this turn.",
}
DIRECTIONS = {"north": (0, -1), "south": (0, 1), "east": (1, 0), "west": (-1, 0)}


class WorldState:
    """Mutable authoritative grid state owned only by the simulation engine."""

    def __init__(self, config: dict[str, Any], seed: int = 1) -> None:
        self.width = max(3, min(int(config.get("width", 12)), 100))
        self.height = max(3, min(int(config.get("height", 12)), 100))
        self.rng = random.Random(seed)
        self.tick = 0
        self.resources: dict[str, int] = {}
        self.resource_types: dict[str, str] = {}
        for item in config.get("resources", []):
            x = int(item.get("x", 0))
            y = int(item.get("y", 0))
            if self.in_bounds(x, y):
                key = f"{x},{y}"
                self.resources[key] = max(0, min(int(item.get("amount", 1)), 999))
                resource_type = str(item.get("type", "food")).strip().lower()
                self.resource_types[key] = resource_type if resource_type in {"food", "material"} else "material"
        self.agents: dict[str, dict[str, Any]] = {}
        self.memories: dict[str, list[dict[str, Any]]] = {}
        self.relationships: dict[str, dict[str, dict[str, int]]] = {}
        self.events: list[dict[str, Any]] = []

    def in_bounds(self, x: int, y: int) -> bool:
        return 0 <= x < self.width and 0 <= y < self.height

    def _remember(self, agent_id: str, kind: str, detail: dict[str, Any]) -> None:
        """Append a bounded memory only to the experiencing agent namespace."""
        memory = self.memories.setdefault(agent_id, [])
        memory.append({"tick": self.tick, "kind": kind, "detail": detail})
        if len(memory) > 40:
            del memory[:-40]

    def add_agent(self, agent_id: str, name: str, x: int, y: int) -> None:
        """Create a bounded simulated inhabitant."""
        if not self.in_bounds(x, y):
            raise ValueError("Agent spawn is outside the world.")
        if agent_id in self.agents:
            raise ValueError("Agent id already exists.")
        self.agents[agent_id] = {
            "id": agent_id, "name": name[:60], "x": x, "y": y,
            "energy": 100, "hunger": 0, "social": 50,
            "inventory": 0, "food_inventory": 0, "material_inventory": 0,
            "status": "active",
        }
        self.memories[agent_id] = []
        self.relationships[agent_id] = {}
        self._remember(agent_id, "birth", {"message": "I entered this world.", "position": [x, y]})
        self.emit("agent_spawned", {"agent_id": agent_id, "name": name[:60], "x": x, "y": y})

    def observe(self, agent_id: str) -> dict[str, Any]:
        """Return a compact local observation, not the complete application state."""
        agent = self.agents[agent_id]
        key = f"{agent['x']},{agent['y']}"
        return {
            "tick": self.tick,
            "self": dict(agent),
            "needs": {"energy": agent["energy"], "hunger": agent["hunger"], "social": agent["social"]},
            "private_memories": list(self.memories.get(agent_id, [])[-12:]),
            "relationships": self.relationships.get(agent_id, {}),
            "cell": {"resource_amount": self.resources.get(key, 0),
                     "resource_type": self.resource_types.get(key, "food") if self.resources.get(key, 0) > 0 else None},
            "nearby_agents": [
                {"id": other["id"], "name": other["name"], "x": other["x"], "y": other["y"]}
                for other in self.agents.values()
                if other["id"] != agent_id
                and abs(other["x"] - agent["x"]) + abs(other["y"] - agent["y"]) <= 2
            ],
            "available_actions": ACTION_CATALOG,
        }

    def apply(self, agent_id: str, proposal: ActionProposal) -> dict[str, Any]:
        """Validate and apply exactly one action from the closed simulation catalog."""
        agent = self.agents[agent_id]
        name, args = proposal.action, proposal.arguments
        if name not in ACTION_CATALOG:
            return self.reject(agent_id, name, "Unknown simulation action.")
        if agent["status"] != "active":
            return self.reject(agent_id, name, "Agent is not active.")
        if name == "move":
            if set(args) != {"direction"} or args["direction"] not in DIRECTIONS:
                return self.reject(agent_id, name, "Expected one cardinal direction.")
            dx, dy = DIRECTIONS[args["direction"]]
            nx, ny = agent["x"] + dx, agent["y"] + dy
            if not self.in_bounds(nx, ny):
                return self.reject(agent_id, name, "World boundary reached.")
            agent["x"], agent["y"] = nx, ny
            agent["energy"] = max(0, agent["energy"] - 2)
            result = {"x": nx, "y": ny}
        elif name == "gather":
            if args:
                return self.reject(agent_id, name, "Gather accepts no arguments.")
            key = f"{agent['x']},{agent['y']}"
            amount = self.resources.get(key, 0)
            if amount <= 0:
                return self.reject(agent_id, name, "No resource is available here.")
            self.resources[key] = amount - 1
            agent["inventory"] += 1
            resource_type = self.resource_types.get(key, "food")
            inventory_key = "food_inventory" if resource_type == "food" else "material_inventory"
            agent[inventory_key] += 1
            result = {"inventory": agent["inventory"], inventory_key: agent[inventory_key],
                      "resource_type": resource_type, "remaining": amount - 1}
        elif name == "rest":
            if args:
                return self.reject(agent_id, name, "Rest accepts no arguments.")
            agent["energy"] = min(100, agent["energy"] + 15)
            result = {"energy": agent["energy"]}
        elif name == "eat":
            if args:
                return self.reject(agent_id, name, "Eat accepts no arguments.")
            if agent["food_inventory"] <= 0:
                return self.reject(agent_id, name, "There is no food in your inventory.")
            agent["food_inventory"] -= 1
            agent["inventory"] -= 1
            agent["hunger"] = max(0, agent["hunger"] - 35)
            result = {"inventory": agent["inventory"], "food_inventory": agent["food_inventory"],
                      "hunger": agent["hunger"]}
        elif name == "say":
            if set(args) != {"message"} or not isinstance(args["message"], str):
                return self.reject(agent_id, name, "Expected a message string.")
            message = args["message"].strip()
            if not message or len(message) > 240:
                return self.reject(agent_id, name, "Message must contain 1–240 characters.")
            recipients = [other for other in self.agents.values() if other["id"] != agent_id
                          and abs(other["x"] - agent["x"]) + abs(other["y"] - agent["y"]) <= 2]
            recipient_ids = [other["id"] for other in recipients]
            for other in recipients:
                relation = self.relationships[agent_id].setdefault(other["id"], {"familiarity": 0, "trust": 0})
                relation["familiarity"] = min(100, relation["familiarity"] + 2)
                reverse = self.relationships[other["id"]].setdefault(agent_id, {"familiarity": 0, "trust": 0})
                reverse["familiarity"] = min(100, reverse["familiarity"] + 2)
                self._remember(other["id"], "conversation", {"from_agent": agent_id, "from_name": agent["name"], "message": message})
                other["social"] = max(0, other["social"] - 8)
            agent["social"] = max(0, agent["social"] - (8 if recipients else 1))
            self._remember(agent_id, "conversation", {"recipients": recipient_ids, "message": message})
            result = {"message": message, "recipients": recipient_ids}
            self.emit("communication", {"from_agent": agent_id, "from_name": agent["name"], "recipients": recipient_ids, "message": message})
        else:
            if args:
                return self.reject(agent_id, name, "Wait accepts no arguments.")
            result = {"waited": True}
        agent["energy"] = max(0, agent["energy"])
        self._remember(agent_id, "action", {"action": name, "result": result})
        self.emit("action_applied", {"agent_id": agent_id, "action": name, "result": result})
        return {"accepted": True, "action": name, "result": result}

    def reject(self, agent_id: str, action: str, reason: str) -> dict[str, Any]:
        """Record a rejected proposal without mutating world state."""
        self.emit("action_rejected", {"agent_id": agent_id, "action": action, "reason": reason})
        if agent_id in self.agents:
            self._remember(agent_id, "rejected_action", {"action": action, "reason": reason})
        return {"accepted": False, "action": action, "reason": reason}

    def emit(self, event_type: str, payload: dict[str, Any]) -> None:
        self.events.append({"tick": self.tick, "type": event_type, "payload": payload})

    def advance(self) -> None:
        """Advance needs for every active inhabitant and record the world tick."""
        self.tick += 1
        for agent_id, agent in self.agents.items():
            if agent["status"] != "active":
                continue
            agent["hunger"] = min(100, agent["hunger"] + 3)
            agent["social"] = min(100, agent["social"] + 1)
            agent["energy"] = max(0, agent["energy"] - 1)
            if agent["hunger"] >= 100:
                agent["status"] = "starving"
                self.emit("agent_starving", {"agent_id": agent_id})
            elif agent["energy"] <= 0:
                agent["status"] = "exhausted"
                self.emit("agent_exhausted", {"agent_id": agent_id})
        self.emit("world_tick", {"tick": self.tick})

    def snapshot(self) -> dict[str, Any]:
        """Return JSON-safe state for persistence and rendering."""
        return {
            "width": self.width, "height": self.height, "tick": self.tick,
            "resources": [{"x": int(k.split(",")[0]), "y": int(k.split(",")[1]), "amount": v,
                           "type": self.resource_types.get(k, "food")}
                          for k, v in self.resources.items()],
            "agents": [dict(agent) for agent in self.agents.values()],
            "agent_memories": {agent_id: list(entries) for agent_id, entries in self.memories.items()},
            "relationships": self.relationships,
        }


def parse_proposal(content: str) -> ActionProposal:
    """Parse model output as strict JSON; never evaluate or execute text."""
    import json
    try:
        payload = json.loads(content)
        return ActionProposal.model_validate(payload)
    except (json.JSONDecodeError, ValidationError, TypeError) as exc:
        raise ValueError(f"Model did not return a valid action proposal: {exc}") from exc
