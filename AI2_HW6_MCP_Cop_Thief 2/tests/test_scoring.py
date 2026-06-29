"""Tests for scoring logic."""
import pytest

import src.config_loader as cfg
from src.constants import AgentRole
from src.scoring import compute_scores, compute_totals


@pytest.fixture(autouse=True)
def reset():
    cfg.reset_cache()
    yield
    cfg.reset_cache()


def test_cop_win_scores():
    cop_s, thief_s = compute_scores(AgentRole.COP)
    assert cop_s == 20
    assert thief_s == 5


def test_thief_win_scores():
    cop_s, thief_s = compute_scores(AgentRole.THIEF)
    assert cop_s == 5
    assert thief_s == 10


def test_totals_computed():
    pairs = [(20, 5), (5, 10), (20, 5), (5, 10), (20, 5), (20, 5)]
    cop_total, thief_total = compute_totals(pairs)
    assert cop_total == 90
    assert thief_total == 40


def test_six_game_totals():
    from src.agents.cop_agent import CopAgent
    from src.agents.thief_agent import ThiefAgent
    from src.constants import AgentRole
    from src.game_engine import run_full_game
    cop = CopAgent(seed=42)
    thief = ThiefAgent(seed=43)
    results = run_full_game(cop, thief)
    assert len(results) == 6
    for r in results:
        if r.winner == AgentRole.COP:
            assert r.cop_score == 20
            assert r.thief_score == 5
        else:
            assert r.cop_score == 5
            assert r.thief_score == 10


def test_scores_are_positive():
    for winner in [AgentRole.COP, AgentRole.THIEF]:
        c, t = compute_scores(winner)
        assert c > 0
        assert t > 0
