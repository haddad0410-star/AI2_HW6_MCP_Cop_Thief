"""Thief strategy helpers — escape scoring and corridor analysis."""
from __future__ import annotations

from src.grid import manhattan, valid_moves
from src.models import Position


def escape_score(pos: Position, cop_pos: Position, rows: int, cols: int, barriers: list[Position]) -> float:
    """Higher score = better escape position (distance from cop + freedom)."""
    dist = manhattan(pos, cop_pos)
    freedom = len(valid_moves(pos, rows, cols, barriers))
    return float(dist * 2 + freedom)


def best_escape_move(
    own: Position,
    cop: Position,
    rows: int,
    cols: int,
    barriers: list[Position],
) -> Position:
    moves = valid_moves(own, rows, cols, barriers)
    if not moves:
        return own
    return max(moves, key=lambda p: escape_score(p, cop, rows, cols, barriers))
