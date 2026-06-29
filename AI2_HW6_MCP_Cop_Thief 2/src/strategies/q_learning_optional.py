"""
Optional Q-learning skeleton — not used in the main game loop.

Bellman update (Q-learning off-policy):
    Q(s, a) ← Q(s, a) + α · [r + γ · max_{a'} Q(s', a') − Q(s, a)]

Where:
    s     = current state (encoded grid observation)
    a     = chosen action
    r     = immediate reward
    s'    = next state
    α     = learning rate (e.g. 0.1)
    γ     = discount factor (e.g. 0.95)
"""
from __future__ import annotations

from collections import defaultdict
from typing import Any


class QLearningAgent:
    """Minimal tabular Q-learning agent (demonstration only)."""

    def __init__(self, alpha: float = 0.1, gamma: float = 0.95, epsilon: float = 0.2) -> None:
        self.alpha = alpha
        self.gamma = gamma
        self.epsilon = epsilon
        self.q_table: dict[tuple[Any, ...], dict[str, float]] = defaultdict(lambda: defaultdict(float))

    def _state_key(self, obs: dict[str, Any]) -> tuple[Any, ...]:
        own = obs.get("own_position", {})
        opp = obs.get("opponent_position") or {}
        return (own.get("row"), own.get("col"), opp.get("row"), opp.get("col"))

    def select_action(self, obs: dict[str, Any], actions: list[str], rng: Any) -> str:
        if rng.random() < self.epsilon:
            return rng.choice(actions)
        key = self._state_key(obs)
        q_vals = self.q_table[key]
        return max(actions, key=lambda a: q_vals[a])

    def update(self, obs: dict[str, Any], action: str, reward: float, next_obs: dict[str, Any], done: bool) -> None:
        key = self._state_key(obs)
        next_key = self._state_key(next_obs)
        max_next = max(self.q_table[next_key].values(), default=0.0) if not done else 0.0
        old_q = self.q_table[key][action]
        self.q_table[key][action] = old_q + self.alpha * (reward + self.gamma * max_next - old_q)
