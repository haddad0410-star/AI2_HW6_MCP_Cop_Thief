"""Tests for partial observability."""
import pytest

import src.config_loader as cfg
from src.constants import AgentRole
from src.models import GameState, Position
from src.observation import build_observation


@pytest.fixture(autouse=True)
def reset():
    cfg.reset_cache()
    yield
    cfg.reset_cache()


def make_state(cop_r, cop_c, thief_r, thief_c):
    return GameState(cop_pos=Position(cop_r, cop_c), thief_pos=Position(thief_r, thief_c))


def test_cop_sees_own_position():
    state = make_state(2, 2, 4, 4)
    obs = build_observation(AgentRole.COP, state, 5, 5, radius=2)
    assert obs.own_position == Position(2, 2)


def test_thief_sees_own_position():
    state = make_state(2, 2, 4, 4)
    obs = build_observation(AgentRole.THIEF, state, 5, 5, radius=2)
    assert obs.own_position == Position(4, 4)


def test_visible_opponent_within_radius():
    state = make_state(2, 2, 2, 3)
    obs = build_observation(AgentRole.COP, state, 5, 5, radius=2)
    assert obs.opponent_visible
    assert obs.opponent_position == Position(2, 3)


def test_hidden_opponent_outside_radius():
    state = make_state(0, 0, 4, 4)
    obs = build_observation(AgentRole.COP, state, 5, 5, radius=1)
    assert not obs.opponent_visible
    assert obs.opponent_position is None


def test_vague_direction_hint_outside_radius():
    state = make_state(0, 0, 4, 4)
    obs = build_observation(AgentRole.COP, state, 5, 5, radius=1)
    assert obs.opponent_direction_hint != "visible"
    assert len(obs.opponent_direction_hint) > 0


def test_visible_barriers_within_radius():
    state = make_state(2, 2, 4, 4)
    state.barriers = [Position(2, 3), Position(4, 4)]
    obs = build_observation(AgentRole.COP, state, 5, 5, radius=2)
    vis_barrier_positions = obs.visible_barriers
    assert Position(2, 3) in vis_barrier_positions


def test_observation_has_grid_dims():
    state = make_state(0, 0, 4, 4)
    obs = build_observation(AgentRole.COP, state, 5, 5, radius=2)
    assert obs.grid_rows == 5
    assert obs.grid_cols == 5


def test_observation_has_move_number():
    state = make_state(0, 0, 4, 4)
    state.move_number = 7
    obs = build_observation(AgentRole.COP, state, 5, 5, radius=2)
    assert obs.move_number == 7


def test_observation_to_dict():
    state = make_state(2, 2, 3, 3)
    obs = build_observation(AgentRole.COP, state, 5, 5, radius=2)
    d = obs.to_dict()
    assert "own_position" in d
    assert "opponent_visible" in d
    assert "move_number" in d
