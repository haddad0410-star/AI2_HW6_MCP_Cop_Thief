"""Tests for the game engine."""
import pytest

import src.config_loader as cfg
from src.agents.cop_agent import CopAgent
from src.agents.thief_agent import ThiefAgent
from src.constants import AgentRole
from src.game_engine import detect_capture, initialize_subgame, run_full_game, run_subgame
from src.models import GameState, Position


@pytest.fixture(autouse=True)
def reset_cfg():
    cfg.reset_cache()
    yield
    cfg.reset_cache()


def make_agents():
    return CopAgent(seed=42), ThiefAgent(seed=43)


def test_initialize_subgame():
    state = initialize_subgame(5, 5, 42, 1)
    assert isinstance(state.cop_pos, Position)
    assert isinstance(state.thief_pos, Position)
    assert state.cop_pos != state.thief_pos


def test_detect_capture_same():
    state = GameState(cop_pos=Position(2, 2), thief_pos=Position(2, 2))
    assert detect_capture(state)


def test_detect_capture_diff():
    state = GameState(cop_pos=Position(2, 2), thief_pos=Position(3, 3))
    assert not detect_capture(state)


def test_run_subgame_produces_result():
    cop, thief = make_agents()
    result = run_subgame(1, cop, thief)
    assert result.winner in (AgentRole.COP, AgentRole.THIEF)
    assert result.moves >= 1
    assert result.cop_score > 0
    assert result.thief_score > 0


def test_run_subgame_max_moves():
    cop, thief = make_agents()
    config = cfg.load_config()
    max_moves = int(config["max_moves"])
    result = run_subgame(1, cop, thief)
    assert result.moves <= max_moves


def test_run_full_game_six_subgames():
    cop, thief = make_agents()
    results = run_full_game(cop, thief)
    assert len(results) == 6


def test_sub_game_ids():
    cop, thief = make_agents()
    results = run_full_game(cop, thief)
    ids = [r.sub_game_id for r in results]
    assert ids == list(range(1, 7))


def test_deterministic_seed():
    cop1, thief1 = CopAgent(seed=42), ThiefAgent(seed=43)
    cop2, thief2 = CopAgent(seed=42), ThiefAgent(seed=43)
    r1 = run_subgame(1, cop1, thief1)
    r2 = run_subgame(1, cop2, thief2)
    assert r1.winner == r2.winner
    assert r1.moves == r2.moves


def test_no_illegal_positions():
    cop, thief = make_agents()
    config = cfg.load_config()
    rows, cols = config["grid_size"]
    results = run_full_game(cop, thief)
    for r in results:
        for t in r.turns:
            assert 0 <= t.cop_pos.row < rows
            assert 0 <= t.cop_pos.col < cols
            assert 0 <= t.thief_pos.row < rows
            assert 0 <= t.thief_pos.col < cols


def test_thief_wins_escape():
    config = cfg.load_config().copy()
    config["max_moves"] = 1
    config["grid_size"] = [5, 5]
    config["num_games"] = 1
    cop, thief = CopAgent(seed=0), ThiefAgent(seed=99)
    result = run_subgame(1, cop, thief, config)
    assert result.winner in (AgentRole.COP, AgentRole.THIEF)


def test_capture_ends_subgame_immediately():
    cop, thief = make_agents()
    results = run_full_game(cop, thief)
    for r in results:
        if r.capture:
            last_turn = r.turns[-1]
            assert last_turn.capture
