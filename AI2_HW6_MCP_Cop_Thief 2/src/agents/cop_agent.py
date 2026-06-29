from __future__ import annotations

import src.config_loader as cfg
from src.agents.base_agent import BaseAgent
from src.constants import ActionType, AgentRole
from src.grid import can_place_barrier, manhattan, valid_moves
from src.models import Action, Observation, Position
from src.natural_language import convert_message_to_strategy_hint, generate_cop_message


class CopAgent(BaseAgent):
    """
    Local deterministic cop strategy (label: local deterministic AI-agent strategy).

    Pursuit algorithm:
    1. When thief is VISIBLE: use 1-step predictive interception.
       Simulate thief's likely escape move, then move toward that predicted position.
    2. When thief is NOT VISIBLE: track last-seen position; fall back to systematic sweep.
    3. Barriers: place when thief is visible, adjacent, and budget allows — to corner.
    4. Parse thief NL messages for directional hints to refine estimates.
    """

    def __init__(self, seed: int = 42) -> None:
        super().__init__(AgentRole.COP, seed)
        self._last_hint: dict[str, object] = {}
        self._last_seen: Position | None = None
        self._sweep_idx: int = 0

    def receive_message(self, text: str) -> None:
        self._last_hint = convert_message_to_strategy_hint(text, AgentRole.COP)

    def decide(self, obs: Observation) -> Action:
        config = cfg.load_config()
        rows, cols = obs.grid_rows, obs.grid_cols
        allow_diag = bool(config.get("allow_diagonal", False))
        max_b = int(config.get("max_barriers", 5))
        barriers = obs.visible_barriers

        moves = valid_moves(obs.own_position, rows, cols, barriers, allow_diag)

        if obs.opponent_visible and obs.opponent_position:
            thief_pos = obs.opponent_position
            self._last_seen = thief_pos

            predicted_thief = self._predict_thief_move(
                obs.own_position, thief_pos, rows, cols, barriers
            )

            dist = manhattan(obs.own_position, thief_pos)
            should_barrier = (
                obs.remaining_barriers > 0
                and dist <= 2
                and self.rng.random() < 0.30
                and can_place_barrier(obs.own_position, barriers, max_b, max_b - obs.remaining_barriers)
            )
            if should_barrier:
                return Action(ActionType.PLACE_BARRIER, AgentRole.COP, reason="cornering thief")

            target = predicted_thief
        else:
            target = self._compute_fallback_target(obs, rows, cols)

        if not moves:
            return Action(ActionType.STAY, AgentRole.COP, reason="no legal moves")

        best = min(moves, key=lambda p: manhattan(p, target))
        action = self._pos_to_action(obs.own_position, best)
        return Action(action, AgentRole.COP, reason=f"intercepting at {target.as_tuple()}")

    def _predict_thief_move(
        self, cop: Position, thief: Position, rows: int, cols: int, barriers: list[Position]
    ) -> Position:
        thief_moves = valid_moves(thief, rows, cols, barriers)
        if not thief_moves:
            return thief

        def escape_score(p: Position) -> tuple[int, int]:
            d = manhattan(p, cop)
            freedom = len(valid_moves(p, rows, cols, barriers))
            return (d, freedom)

        predicted = max(thief_moves, key=escape_score)
        return predicted

    def _compute_fallback_target(self, obs: Observation, rows: int, cols: int) -> Position:
        if self._last_seen is not None:
            r, c = self._last_seen.row, self._last_seen.col
            hint_dirs = list(self._last_hint.get("directions_mentioned", []))
            if "north" in hint_dirs:
                r = max(0, r - 1)
            if "south" in hint_dirs:
                r = min(rows - 1, r + 1)
            if "east" in hint_dirs:
                c = min(cols - 1, c + 1)
            if "west" in hint_dirs:
                c = max(0, c - 1)
            return Position(r, c)

        all_cells = [(r, c) for r in range(rows) for c in range(cols)]
        n = len(all_cells)
        while True:
            if self._sweep_idx >= n:
                self._sweep_idx = 0
            target = Position(*all_cells[self._sweep_idx])
            if target != obs.own_position:
                break
            self._sweep_idx += 1
        if obs.own_position == target:
            self._sweep_idx = (self._sweep_idx + 1) % n
            target = Position(*all_cells[self._sweep_idx])
        return target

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
        return generate_cop_message(obs, self.rng)
