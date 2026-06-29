from __future__ import annotations

from src.constants import DIRECTIONS, ActionType
from src.models import Position


def in_bounds(pos: Position, rows: int, cols: int) -> bool:
    return 0 <= pos.row < rows and 0 <= pos.col < cols


def neighbors(pos: Position, rows: int, cols: int, allow_diagonal: bool = False) -> list[Position]:
    candidates: list[Position] = []
    for action, (dr, dc) in DIRECTIONS.items():
        if action == ActionType.STAY:
            continue
        npos = Position(pos.row + dr, pos.col + dc)
        if in_bounds(npos, rows, cols):
            candidates.append(npos)
    return candidates


def valid_moves(
    pos: Position,
    rows: int,
    cols: int,
    barriers: list[Position],
    allow_diagonal: bool = False,
) -> list[Position]:
    barrier_set = set(b.as_tuple() for b in barriers)
    result = []
    for npos in neighbors(pos, rows, cols, allow_diagonal):
        if npos.as_tuple() not in barrier_set:
            result.append(npos)
    return result


def apply_move(pos: Position, action: ActionType) -> Position:
    if action == ActionType.PLACE_BARRIER:
        return pos
    dr, dc = DIRECTIONS.get(action, (0, 0))
    return Position(pos.row + dr, pos.col + dc)


def can_place_barrier(
    pos: Position,
    barriers: list[Position],
    max_barriers: int,
    barriers_placed: int,
) -> bool:
    if barriers_placed >= max_barriers:
        return False
    barrier_set = set(b.as_tuple() for b in barriers)
    return pos.as_tuple() not in barrier_set


def manhattan(a: Position, b: Position) -> int:
    return abs(a.row - b.row) + abs(a.col - b.col)
