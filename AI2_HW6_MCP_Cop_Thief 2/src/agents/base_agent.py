from __future__ import annotations

import random
from abc import ABC, abstractmethod

from src.constants import AgentRole
from src.models import Action, Observation


class BaseAgent(ABC):
    """Abstract base for Cop and Thief agents (local deterministic AI strategy)."""

    def __init__(self, role: AgentRole, seed: int = 42) -> None:
        self.role = role
        self.rng = random.Random(seed)

    @abstractmethod
    def decide(self, obs: Observation) -> Action:
        """Choose an action given a partial observation."""

    @abstractmethod
    def generate_message(self, obs: Observation) -> str:
        """Generate a natural-language message for the opponent/log."""

    def receive_message(self, text: str) -> None:
        """Process an incoming message (optional hook for subclasses)."""
