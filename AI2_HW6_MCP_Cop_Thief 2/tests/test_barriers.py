"""Tests for barrier mechanics."""
import pytest

import src.config_loader as cfg
from src.agents.cop_agent import CopAgent
from src.agents.thief_agent import ThiefAgent
from src.constants import ActionType, AgentRole
from src.game_engine import place_barrier, run_full_game
from src.grid import valid_moves
from src.models import GameState, Position


def pos(r, c):
    return Position(r, c)


def make_state():
    return GameState(cop_pos=pos(0, 0), thief_pos=pos(4, 4))


@pytest.fixture(autouse=True)
def reset_cfg():
    cfg.reset_cache()
    yield
    cfg.reset_cache()


def test_cop_can_place_barrier():
    state = make_state()
    ok = place_barrier(state, pos(0, 0), max_barriers=5)
    assert ok
    assert len(state.barriers) == 1
    assert state.barriers_placed == 1


def test_barrier_budget_exhausted():
    state = make_state()
    for i in range(5):
        place_barrier(state, pos(i, 0), max_barriers=5)
    ok = place_barrier(state, pos(0, 4), max_barriers=5)
    assert not ok
    assert state.barriers_placed == 5


def test_movement_blocked_by_barrier():
    barriers = [pos(1, 2)]
    moves = valid_moves(pos(2, 2), 5, 5, barriers)
    assert pos(1, 2) not in moves


def test_barrier_not_duplicated():
    state = make_state()
    place_barrier(state, pos(1, 1), max_barriers=5)
    ok = place_barrier(state, pos(1, 1), max_barriers=5)
    assert not ok
    assert state.barriers_placed == 1


def test_thief_cannot_place_barrier():
    from src.agents.thief_agent import ThiefAgent
    from src.models import Observation
    thief = ThiefAgent(seed=42)
    obs = Observation(
        role=AgentRole.THIEF,
        own_position=pos(2, 2),
        visible_cells=[pos(2, 2)],
        visible_barriers=[],
        opponent_visible=False,
        opponent_position=None,
        opponent_direction_hint="unknown",
        last_messages=[],
        move_number=1,
        remaining_barriers=5,
        grid_rows=5,
        grid_cols=5,
    )
    action = thief.decide(obs)
    assert action.action_type != ActionType.PLACE_BARRIER


def test_barriers_block_cop_movement():
    barriers = [pos(0, 1), pos(1, 0)]
    moves = valid_moves(pos(0, 0), 5, 5, barriers)
    assert len(moves) == 0


def test_max_barriers_from_config():
    config = cfg.load_config()
    assert config["max_barriers"] == 5


def test_total_barriers_in_game():
    cop = CopAgent(seed=42)
    thief = ThiefAgent(seed=43)
    results = run_full_game(cop, thief)
    for r in results:
        assert len(r.barriers) <= cfg.load_config()["max_barriers"]
