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
