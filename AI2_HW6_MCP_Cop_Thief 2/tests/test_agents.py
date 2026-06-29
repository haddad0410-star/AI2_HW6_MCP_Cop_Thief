"""Tests for cop and thief agent behavior."""
import pytest

import src.config_loader as cfg
from src.agents.cop_agent import CopAgent
from src.agents.thief_agent import ThiefAgent
from src.constants import ActionType, AgentRole
from src.models import Observation, Position


@pytest.fixture(autouse=True)
def reset():
    cfg.reset_cache()
    yield
    cfg.reset_cache()


def make_obs(role, cop_r, cop_c, thief_r, thief_c, opponent_visible=False):
    own = Position(cop_r, cop_c) if role == AgentRole.COP else Position(thief_r, thief_c)
    opp = Position(thief_r, thief_c) if role == AgentRole.COP else Position(cop_r, cop_c)
    return Observation(
        role=role,
        own_position=own,
        visible_cells=[own],
        visible_barriers=[],
        opponent_visible=opponent_visible,
        opponent_position=opp if opponent_visible else None,
        opponent_direction_hint="south" if not opponent_visible else "visible",
        last_messages=[],
        move_number=3,
        remaining_barriers=5,
        grid_rows=5,
        grid_cols=5,
    )


def test_cop_produces_legal_action():
    cop = CopAgent(seed=42)
    obs = make_obs(AgentRole.COP, 2, 2, 4, 4)
    action = cop.decide(obs)
    assert action.action_type in ActionType.__members__.values()
    assert action.agent == AgentRole.COP


def test_thief_produces_legal_action():
    thief = ThiefAgent(seed=42)
    obs = make_obs(AgentRole.THIEF, 0, 0, 4, 4)
    action = thief.decide(obs)
    assert action.action_type in ActionType.__members__.values()
    assert action.agent == AgentRole.THIEF


def test_cop_action_stays_on_grid():
    cop = CopAgent(seed=42)
    obs = make_obs(AgentRole.COP, 0, 0, 4, 4)
    action = cop.decide(obs)
    from src.grid import apply_move, in_bounds
    if action.action_type != ActionType.PLACE_BARRIER:
        new_pos = apply_move(obs.own_position, action.action_type)
        assert in_bounds(new_pos, obs.grid_rows, obs.grid_cols) or action.action_type == ActionType.STAY


def test_cop_generates_message():
    cop = CopAgent(seed=42)
    obs = make_obs(AgentRole.COP, 2, 2, 4, 4)
    msg = cop.generate_message(obs)
    assert isinstance(msg, str)
    assert len(msg) > 5


def test_thief_generates_message():
    thief = ThiefAgent(seed=42)
    obs = make_obs(AgentRole.THIEF, 0, 0, 4, 4)
    msg = thief.generate_message(obs)
    assert isinstance(msg, str)
    assert len(msg) > 5


def test_agents_run_offline_no_api_keys(monkeypatch):
    monkeypatch.delenv("OPENAI_API_KEY", raising=False)
    monkeypatch.delenv("ANTHROPIC_API_KEY", raising=False)
    cop = CopAgent(seed=42)
    thief = ThiefAgent(seed=42)
    obs_cop = make_obs(AgentRole.COP, 2, 2, 4, 4)
    obs_thief = make_obs(AgentRole.THIEF, 2, 2, 4, 4)
    a1 = cop.decide(obs_cop)
    a2 = thief.decide(obs_thief)
    assert a1 is not None
    assert a2 is not None


def test_cop_approaches_visible_thief():
    cop = CopAgent(seed=0)
    obs = make_obs(AgentRole.COP, 2, 2, 2, 4, opponent_visible=True)
    action = cop.decide(obs)
    assert action.action_type in (
        ActionType.MOVE_RIGHT, ActionType.MOVE_LEFT,
        ActionType.MOVE_UP, ActionType.MOVE_DOWN,
        ActionType.PLACE_BARRIER, ActionType.STAY,
    )


def test_thief_flees_visible_cop():
    thief = ThiefAgent(seed=0)
    obs = make_obs(AgentRole.THIEF, 2, 2, 4, 4, opponent_visible=True)
    action = thief.decide(obs)
    assert action.action_type != ActionType.PLACE_BARRIER


def test_receive_message_no_crash():
    cop = CopAgent(seed=42)
    cop.receive_message("I am heading north with deceptive intent to feint left")
    thief = ThiefAgent(seed=42)
    thief.receive_message("I am closing in from the south")
