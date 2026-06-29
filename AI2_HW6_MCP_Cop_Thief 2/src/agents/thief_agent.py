from __future__ import annotations

import src.config_loader as cfg
from src.agents.base_agent import BaseAgent
from src.constants import ActionType, AgentRole
from src.grid import manhattan, valid_moves
from src.models import Action, Observation, Position
from src.natural_language import convert_message_to_strategy_hint, generate_thief_message


class ThiefAgent(BaseAgent):
    """
    Local deterministic thief strategy:
    - Flee from cop using Manhattan-distance maximisation.
    - Prefer cells with more escape routes (open neighbours).
    - Generate misleading natural-language messages.
    - Use cop message hints to anticipate pursuit direction.
    """

    def __init__(self, seed: int = 42) -> None:
        super().__init__(AgentRole.THIEF, seed)
        self._last_hint: dict[str, object] = {}

    def receive_message(self, text: str) -> None:
        self._last_hint = convert_message_to_strategy_hint(text, AgentRole.THIEF)

    def decide(self, obs: Observation) -> Action:
        config = cfg.load_config()
        rows, cols = obs.grid_rows, obs.grid_cols
        allow_diag = bool(config.get("allow_diagonal", False))
        barriers = obs.visible_barriers

        moves = valid_moves(obs.own_position, rows, cols, barriers, allow_diag)

        if not moves:
            return Action(ActionType.STAY, AgentRole.THIEF, reason="no legal moves available")

        if obs.opponent_visible and obs.opponent_position:
            cop_pos = obs.opponent_position
            best = self._flee(obs.own_position, cop_pos, moves, rows, cols, barriers)
            return Action(
                self._pos_to_action(obs.own_position, best),
                AgentRole.THIEF,
                reason=f"fleeing cop visible at {cop_pos.as_tuple()}",
            )

        hint_dirs = self._last_hint.get("directions_mentioned", [])
        best = self._escape_by_hint(obs.own_position, moves, rows, cols, barriers, hint_dirs)
        return Action(
            self._pos_to_action(obs.own_position, best),
            AgentRole.THIEF,
            reason="evading based on cop message hint",
        )

    def _flee(
        self,
        own: Position,
        cop: Position,
        moves: list[Position],
        rows: int,
        cols: int,
        barriers: list[Position],
    ) -> Position:
        def score(p: Position) -> tuple[int, int]:
            dist = manhattan(p, cop)
            freedom = len(valid_moves(p, rows, cols, barriers))
            return (dist, freedom)

        return max(moves, key=score)

    def _escape_by_hint(
        self,
        own: Position,
        moves: list[Position],
        rows: int,
        cols: int,
        barriers: list[Position],
        hint_dirs: list[str],
    ) -> Position:
        def freedom(p: Position) -> int:
            return len(valid_moves(p, rows, cols, barriers))

        penalised: list[tuple[int, int, Position]] = []
        for p in moves:
            dr = p.row - own.row
            dc = p.col - own.col
            penalty = 0
            if "north" in hint_dirs and dr < 0:
                penalty += 1
            if "south" in hint_dirs and dr > 0:
                penalty += 1
            if "east" in hint_dirs and dc > 0:
                penalty += 1
            if "west" in hint_dirs and dc < 0:
                penalty += 1
            penalised.append((-penalty, freedom(p), p))

        penalised.sort(key=lambda x: (x[0], x[1]), reverse=True)
        return penalised[0][2]

    def _pos_to_action(self, src: Position, dst: Position) -> ActionType:
        dr = dst.row - src.row
        dc = dst.col - src.col
        if dr < 0:
            return ActionType.MOVE_UP
        if dr > 0:
            return ActionType.MOVE_DOWN
        if dc < 0:
            return ActionType.MOVE_LEFT
        if dc > 0:
            return ActionType.MOVE_RIGHT
        return ActionType.STAY

    def generate_message(self, obs: Observation) -> str:
        return generate_thief_message(obs, self.rng)
