from __future__ import annotations

from dataclasses import dataclass
from typing import Any

from src.constants import AgentRole
from src.models import Position


@dataclass
class TurnRecord:
    turn: int
    cop_pos: Position
    thief_pos: Position
    barriers: list[Position]
    cop_action: str
    thief_action: str
    cop_message: str
    thief_message: str
    distance: int
    capture: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "turn": self.turn,
            "cop_pos": self.cop_pos.to_dict(),
            "thief_pos": self.thief_pos.to_dict(),
            "barriers": [p.to_dict() for p in self.barriers],
            "cop_action": self.cop_action,
            "thief_action": self.thief_action,
            "cop_message": self.cop_message,
            "thief_message": self.thief_message,
            "distance": self.distance,
            "capture": self.capture,
        }


@dataclass
class SubGameResult:
    sub_game_id: int
    grid_size: tuple[int, int]
    winner: AgentRole
    moves: int
    capture: bool
    cop_score: int
    thief_score: int
    initial_cop: Position
    initial_thief: Position
    final_cop: Position
    final_thief: Position
    barriers: list[Position]
    turns: list[TurnRecord]

    def to_dict(self) -> dict[str, Any]:
        return {
            "sub_game_id": self.sub_game_id,
            "grid_size": list(self.grid_size),
            "winner": self.winner.value,
            "moves": self.moves,
            "capture": self.capture,
            "cop_score": self.cop_score,
            "thief_score": self.thief_score,
            "initial_positions": {
                "cop": self.initial_cop.to_dict(),
                "thief": self.initial_thief.to_dict(),
            },
            "final_positions": {
                "cop": self.final_cop.to_dict(),
                "thief": self.final_thief.to_dict(),
            },
            "barriers": [p.to_dict() for p in self.barriers],
            "turns": [t.to_dict() for t in self.turns],
        }


@dataclass
class FullGameReport:
    group_name: str
    students: list[dict[str, str]]
    github_repo: str
    cop_mcp_url: str
    thief_mcp_url: str
    timezone: str
    config: dict[str, Any]
    sub_games: list[SubGameResult]

    @property
    def cop_total(self) -> int:
        return sum(g.cop_score for g in self.sub_games)

    @property
    def thief_total(self) -> int:
        return sum(g.thief_score for g in self.sub_games)

    def to_dict(self) -> dict[str, Any]:
        return {
            "group_name": self.group_name,
            "students": self.students,
            "github_repo": self.github_repo,
            "cop_mcp_url": self.cop_mcp_url,
            "thief_mcp_url": self.thief_mcp_url,
            "timezone": self.timezone,
            "config": self.config,
            "sub_games": [g.to_dict() for g in self.sub_games],
            "totals": {"cop": self.cop_total, "thief": self.thief_total},
            "evidence": {
                "run_log": "outputs/run_log.txt",
                "mcp_log": "reports/mcp_run_log.md",
                "figures": [
                    "figures/score_by_subgame.png",
                    "figures/distance_over_time.png",
                    "figures/game_paths.png",
                    "figures/barrier_map.png",
                ],
            },
        }
