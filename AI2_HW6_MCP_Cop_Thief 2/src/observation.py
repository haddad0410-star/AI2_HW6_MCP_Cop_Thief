from __future__ import annotations

import src.config_loader as cfg
from src.constants import AgentRole
from src.grid import in_bounds, manhattan
from src.models import GameState, Message, Observation, Position


def _direction_hint(own: Position, target: Position) -> str:
    dr = target.row - own.row
    dc = target.col - own.col
    parts = []
    if dr < 0:
        parts.append("north")
    elif dr > 0:
        parts.append("south")
    if dc < 0:
        parts.append("west")
    elif dc > 0:
        parts.append("east")
    return "-".join(parts) if parts else "same cell"


def _visible_cells(pos: Position, radius: int, rows: int, cols: int) -> list[Position]:
    cells = []
    for r in range(pos.row - radius, pos.row + radius + 1):
        for c in range(pos.col - radius, pos.col + radius + 1):
            p = Position(r, c)
            if in_bounds(p, rows, cols) and manhattan(pos, p) <= radius:
                cells.append(p)
    return cells


def build_observation(
    role: AgentRole,
    state: GameState,
    rows: int,
    cols: int,
    radius: int | None = None,
    recent_messages: list[Message] | None = None,
) -> Observation:
    if radius is None:
        radius = int(cfg.get("observation_radius", 2))
    own_pos = state.cop_pos if role == AgentRole.COP else state.thief_pos
    opp_pos = state.thief_pos if role == AgentRole.COP else state.cop_pos

    visible = _visible_cells(own_pos, radius, rows, cols)
    vis_barriers = [b for b in state.barriers if b in visible]

    dist = manhattan(own_pos, opp_pos)
    opp_visible = dist <= radius

    hint = "unknown"
    visible_opp = None
    if opp_visible:
        visible_opp = opp_pos
        hint = "visible"
    elif dist <= radius * 2:
        hint = f"possibly {_direction_hint(own_pos, opp_pos)}"
    else:
        hint = f"not visible — last seen approximately {_direction_hint(own_pos, opp_pos)}"

    msgs = recent_messages or state.messages[-4:]
    remaining = cfg.get("max_barriers", 5) - state.barriers_placed

    return Observation(
        role=role,
        own_position=own_pos,
        visible_cells=visible,
        visible_barriers=vis_barriers,
        opponent_visible=opp_visible,
        opponent_position=visible_opp,
        opponent_direction_hint=hint,
        last_messages=msgs,
        move_number=state.move_number,
        remaining_barriers=remaining,
        grid_rows=rows,
        grid_cols=cols,
    )
