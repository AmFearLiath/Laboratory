"""Tests for the closed-world simulation and strict action boundary."""
import pytest
from pydantic import ValidationError

from laboratory.simulation import ActionProposal, WorldState, parse_proposal


def make_world() -> WorldState:
    world = WorldState({"width": 4, "height": 4, "resources": [{"x": 1, "y": 1, "amount": 2}]}, 7)
    world.add_agent("a1", "Ada", 1, 1)
    return world


def test_move_changes_only_simulated_position() -> None:
    world = make_world()
    result = world.apply("a1", ActionProposal(action="move", arguments={"direction": "east"}))
    assert result["accepted"] is True
    assert (world.agents["a1"]["x"], world.agents["a1"]["y"]) == (2, 1)


def test_move_cannot_cross_world_boundary() -> None:
    world = make_world()
    world.agents["a1"]["x"] = 0
    result = world.apply("a1", ActionProposal(action="move", arguments={"direction": "west"}))
    assert result["accepted"] is False
    assert world.agents["a1"]["x"] == 0


def test_gather_consumes_one_resource() -> None:
    world = make_world()
    result = world.apply("a1", ActionProposal(action="gather"))
    assert result["accepted"] is True
    assert world.agents["a1"]["inventory"] == 1
    assert world.resources["1,1"] == 1


def test_unknown_action_is_rejected_without_state_change() -> None:
    world = make_world()
    before = world.snapshot()
    result = world.apply("a1", ActionProposal(action="execute_shell", arguments={"command": "id"}))
    assert result["accepted"] is False
    assert world.snapshot() == before


def test_action_proposal_rejects_unknown_top_level_fields() -> None:
    with pytest.raises(ValidationError):
        ActionProposal.model_validate({"action": "wait", "arguments": {}, "tool": "shell"})


def test_model_output_must_be_json() -> None:
    with pytest.raises(ValueError):
        parse_proposal("I will run a command now.")


def test_extra_action_arguments_are_rejected() -> None:
    world = make_world()
    result = world.apply("a1", ActionProposal(action="wait", arguments={"command": "whoami"}))
    assert result["accepted"] is False
    assert world.agents["a1"]["inventory"] == 0


def test_agent_needs_decay_and_eating_reduces_hunger() -> None:
    world = make_world()
    world.apply("a1", ActionProposal(action="gather"))
    world.advance()
    assert world.agents["a1"]["hunger"] == 3
    assert world.agents["a1"]["energy"] == 97
    result = world.apply("a1", ActionProposal(action="eat"))
    assert result["accepted"] is True
    assert world.agents["a1"]["hunger"] == 0
    assert world.agents["a1"]["inventory"] == 0


def test_private_memory_is_not_exposed_to_other_agents() -> None:
    world = make_world()
    world.add_agent("a2", "Bryn", 2, 1)
    world.apply("a1", ActionProposal(action="say", arguments={"message": "Hello, Bryn!"}))
    observation_a1 = world.observe("a1")
    observation_a2 = world.observe("a2")
    assert any(item["kind"] == "conversation" for item in observation_a1["private_memories"])
    assert any(item["kind"] == "conversation" for item in observation_a2["private_memories"])
    assert "private_memories" not in observation_a1["nearby_agents"][0]
    assert world.relationships["a1"]["a2"]["familiarity"] == 2
    assert world.relationships["a2"]["a1"]["familiarity"] == 2


def test_memory_is_bounded() -> None:
    world = make_world()
    for _ in range(60):
        world.apply("a1", ActionProposal(action="wait"))
    assert len(world.memories["a1"]) == 40
    assert len(world.snapshot()["agent_memories"]["a1"]) == 40


def test_say_requires_nearby_recipient_to_create_relationship() -> None:
    world = make_world()
    world.add_agent("a2", "Bryn", 3, 3)
    result = world.apply("a1", ActionProposal(action="say", arguments={"message": "Anyone there?"}))
    assert result["accepted"] is True
    assert result["result"]["recipients"] == []
    assert world.relationships["a1"] == {}


def test_materials_cannot_be_consumed_as_food() -> None:
    world = WorldState({
        "width": 4,
        "height": 4,
        "resources": [{"x": 1, "y": 1, "amount": 2, "type": "material"}],
    }, 7)
    world.add_agent("a1", "Ada", 1, 1)
    gathered = world.apply("a1", ActionProposal(action="gather"))
    assert gathered["accepted"] is True
    assert world.agents["a1"]["inventory"] == 1
    assert world.agents["a1"]["material_inventory"] == 1
    assert world.agents["a1"]["food_inventory"] == 0

    eaten = world.apply("a1", ActionProposal(action="eat"))
    assert eaten["accepted"] is False
    assert world.agents["a1"]["inventory"] == 1
    assert world.agents["a1"]["hunger"] == 0


def test_gathered_food_is_added_to_food_inventory() -> None:
    world = make_world()
    result = world.apply("a1", ActionProposal(action="gather"))
    assert result["accepted"] is True
    assert world.agents["a1"]["food_inventory"] == 1
    assert world.observe("a1")["cell"]["resource_type"] == "food"
    assert world.snapshot()["resources"][0]["type"] == "food"
