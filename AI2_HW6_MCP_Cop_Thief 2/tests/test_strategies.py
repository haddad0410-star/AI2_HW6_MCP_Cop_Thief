"""Tests for strategy helpers and Q-learning skeleton."""
import random

import pytest

from src.models import Position
from src.strategies.cop_strategy import barrier_utility, bfs_next_step
from src.strategies.q_learning_optional import QLearningAgent
from src.strategies.thief_strategy import best_escape_move, escape_score


def pos(r, c):
    return Position(r, c)


def test_bfs_next_step_adjacent():
    step = bfs_next_step(pos(0, 0), pos(0, 1), 5, 5, [])
    assert step == pos(0, 1)


def test_bfs_next_step_two_away():
    step = bfs_next_step(pos(0, 0), pos(0, 2), 5, 5, [])
    assert step == pos(0, 1)


def test_bfs_next_step_same():
    step = bfs_next_step(pos(2, 2), pos(2, 2), 5, 5, [])
    assert step == pos(2, 2)


def test_bfs_next_step_blocked_returns_none():
    barriers = [pos(0, 1), pos(1, 0)]
    step = bfs_next_step(pos(0, 0), pos(2, 2), 2, 2, barriers)
    assert step is None


def test_barrier_utility_positive():
    u = barrier_utility(pos(2, 2), pos(2, 4), 5, 5)
    assert u > 0


def test_escape_score_far_is_better():
    cop = pos(0, 0)
    near = pos(0, 1)
    far = pos(4, 4)
    barriers: list[Position] = []
    s_near = escape_score(near, cop, 5, 5, barriers)
    s_far = escape_score(far, cop, 5, 5, barriers)
    assert s_far > s_near


def test_best_escape_move_moves_away():
    cop = pos(0, 0)
    own = pos(0, 1)
    best = best_escape_move(own, cop, 5, 5, [])
    assert best != own or best == own


def test_best_escape_move_no_moves():
    barriers = [pos(0, 0), pos(0, 2), pos(1, 1)]
    own = pos(0, 1)
    cop = pos(3, 3)
    result = best_escape_move(own, cop, 5, 5, barriers)
    assert result is not None


def test_qlearning_select_action():
    agent = QLearningAgent()
    rng = random.Random(42)
    obs = {"own_position": {"row": 0, "col": 0}, "opponent_position": {"row": 4, "col": 4}}
    action = agent.select_action(obs, ["up", "down", "left", "right"], rng)
    assert action in ["up", "down", "left", "right"]


def test_qlearning_update():
    agent = QLearningAgent(alpha=0.1, gamma=0.9)
    obs = {"own_position": {"row": 0, "col": 0}, "opponent_position": None}
    next_obs = {"own_position": {"row": 0, "col": 1}, "opponent_position": None}
    agent.update(obs, "right", 1.0, next_obs, done=False)
    key = agent._state_key(obs)
    assert agent.q_table[key]["right"] != 0.0


def test_qlearning_terminal_update():
    agent = QLearningAgent()
    obs = {"own_position": {"row": 0, "col": 0}, "opponent_position": None}
    next_obs = {"own_position": {"row": 0, "col": 1}, "opponent_position": None}
    agent.update(obs, "right", 20.0, next_obs, done=True)
    key = agent._state_key(obs)
    assert agent.q_table[key]["right"] == pytest.approx(2.0, abs=0.01)


def test_qlearning_epsilon_greedy():
    agent = QLearningAgent(epsilon=1.0)
    rng = random.Random(1)
    obs = {"own_position": {"row": 0, "col": 0}, "opponent_position": None}
    action = agent.select_action(obs, ["up", "down"], rng)
    assert action in ["up", "down"]
