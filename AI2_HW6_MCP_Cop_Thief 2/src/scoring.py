from __future__ import annotations

from src.config_loader import get_scoring
from src.constants import AgentRole


def compute_scores(winner: AgentRole) -> tuple[int, int]:
    """Return (cop_score, thief_score) for a sub-game outcome."""
    s = get_scoring()
    if winner == AgentRole.COP:
        return int(s["cop_win"]), int(s["thief_loss"])
    else:
        return int(s["cop_loss"]), int(s["thief_win"])


def compute_totals(sub_game_scores: list[tuple[int, int]]) -> tuple[int, int]:
    cop_total = sum(c for c, _ in sub_game_scores)
    thief_total = sum(t for _, t in sub_game_scores)
    return cop_total, thief_total
