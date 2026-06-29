from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from src.constants import ActionType, AgentRole


@dataclass
class Position:
    row: int
    col: int

    def __eq__(self, other: object) -> bool:
        if not isinstance(other, Position):
            return NotImplemented
        return self.row == other.row and self.col == other.col

    def __hash__(self) -> int:
        return hash((self.row, self.col))

    def manhattan(self, other: Position) -> int:
        return abs(self.row - other.row) + abs(self.col - other.col)

    def as_tuple(self) -> tuple[int, int]:
        return (self.row, self.col)

    def to_dict(self) -> dict[str, int]:
        return {"row": self.row, "col": self.col}


@dataclass
class Action:
    action_type: ActionType
    agent: AgentRole
    reason: str = ""

    def to_dict(self) -> dict[str, str]:
        return {"action": self.action_type.value, "agent": self.agent.value, "reason": self.reason}


@dataclass
class Message:
    sender: AgentRole
    text: str
    turn: int = 0

    def to_dict(self) -> dict[str, Any]:
        return {"sender": self.sender.value, "text": self.text, "turn": self.turn}


@dataclass
class Observation:
    role: AgentRole
    own_position: Position
    visible_cells: list[Position]
    visible_barriers: list[Position]
    opponent_visible: bool
    opponent_position: Position | None
    opponent_direction_hint: str
    last_messages: list[Message]
    move_number: int
    remaining_barriers: int
    grid_rows: int
    grid_cols: int

    def to_dict(self) -> dict[str, Any]:
        return {
            "role": self.role.value,
            "own_position": self.own_position.to_dict(),
            "visible_cells": [p.to_dict() for p in self.visible_cells],
            "visible_barriers": [p.to_dict() for p in self.visible_barriers],
            "opponent_visible": self.opponent_visible,
            "opponent_position": self.opponent_position.to_dict() if self.opponent_position else None,
            "opponent_direction_hint": self.opponent_direction_hint,
            "last_messages": [m.to_dict() for m in self.last_messages],
            "move_number": self.move_number,
            "remaining_barriers": self.remaining_barriers,
            "grid_rows": self.grid_rows,
            "grid_cols": self.grid_cols,
        }


@dataclass
class GameState:
    cop_pos: Position
    thief_pos: Position
    barriers: list[Position] = field(default_factory=list)
    barriers_placed: int = 0
    move_number: int = 0
    messages: list[Message] = field(default_factory=list)
    done: bool = False
    winner: AgentRole | None = None

    def to_dict(self) -> dict[str, Any]:
        return {
            "cop_pos": self.cop_pos.to_dict(),
            "thief_pos": self.thief_pos.to_dict(),
            "barriers": [p.to_dict() for p in self.barriers],
            "barriers_placed": self.barriers_placed,
            "move_number": self.move_number,
            "done": self.done,
            "winner": self.winner.value if self.winner else None,
        }
