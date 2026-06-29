"""Cop strategy helpers — BFS-based pathfinding and barrier placement heuristics."""
from __future__ import annotations

from collections import deque

from src.grid import valid_moves
from src.models import Position


def bfs_next_step(
    start: Position,
    target: Position,
    rows: int,
    cols: int,
    barriers: list[Position],
) -> Position | None:
    """Return the first step toward target via BFS, or None if unreachable."""
    if start == target:
        return start
    queue: deque[tuple[Position, list[Position]]] = deque([(start, [])])
    visited = {start.as_tuple()}
    while queue:
        pos, path = queue.popleft()
        for npos in valid_moves(pos, rows, cols, barriers):
            if npos.as_tuple() in visited:
                continue
            visited.add(npos.as_tuple())
            new_path = path + [npos]
            if npos == target:
                return new_path[0] if new_path else start
            queue.append((npos, new_path))
    return None


def barrier_utility(pos: Position, thief_pos: Position, rows: int, cols: int) -> float:
    """Simple heuristic: higher score = better barrier placement candidate."""
    dist = pos.manhattan(thief_pos)
    if dist == 0:
        return -1.0
    centrality = 1.0 - (abs(pos.row - rows // 2) + abs(pos.col - cols // 2)) / (rows + cols)
    return centrality / (dist + 1)
