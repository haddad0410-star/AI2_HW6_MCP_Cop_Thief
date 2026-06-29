from __future__ import annotations

import random

import src.config_loader as cfg
from src.constants import ActionType, AgentRole
from src.grid import apply_move, can_place_barrier, in_bounds, manhattan
from src.models import Action, GameState, Position
from src.models_results import SubGameResult, TurnRecord
from src.observation import build_observation
from src.scoring import compute_scores


def _random_start(rows: int, cols: int, seed: int, game_idx: int) -> tuple[Position, Position]:
    rng = random.Random(seed + game_idx * 17)
    positions = [(r, c) for r in range(rows) for c in range(cols)]
    rng.shuffle(positions)
    cop = Position(*positions[0])
    thief = Position(*positions[1])
    return cop, thief


def initialize_subgame(
    rows: int,
    cols: int,
    seed: int,
    game_idx: int,
) -> GameState:
    cop_pos, thief_pos = _random_start(rows, cols, seed, game_idx)
    return GameState(cop_pos=cop_pos, thief_pos=thief_pos)


def detect_capture(state: GameState) -> bool:
    return state.cop_pos == state.thief_pos


def place_barrier(state: GameState, pos: Position, max_barriers: int) -> bool:
    if not can_place_barrier(pos, state.barriers, max_barriers, state.barriers_placed):
        return False
    state.barriers.append(pos)
    state.barriers_placed += 1
    return True


def _apply_agent_action(
    pos: Position,
    action: Action,
    rows: int,
    cols: int,
    barriers: list[Position],
    state: GameState,
    max_barriers: int,
    allow_diagonal: bool,
) -> Position:
    if action.action_type == ActionType.PLACE_BARRIER:
        place_barrier(state, pos, max_barriers)
        return pos

    if action.action_type == ActionType.STAY:
        return pos

    new_pos = apply_move(pos, action.action_type)
    if not in_bounds(new_pos, rows, cols):
        return pos
    barrier_set = {b.as_tuple() for b in barriers}
    if new_pos.as_tuple() in barrier_set:
        return pos
    return new_pos


def run_subgame(
    sub_game_id: int,
    cop_agent: object,
    thief_agent: object,
    config: dict | None = None,
) -> SubGameResult:
    if config is None:
        config = cfg.load_config()

    rows, cols = int(config["grid_size"][0]), int(config["grid_size"][1])
    max_moves = int(config["max_moves"])
    max_barriers = int(config["max_barriers"])
    seed = int(config["random_seed"])
    allow_diagonal = bool(config.get("allow_diagonal", False))
    obs_radius = int(config.get("observation_radius", 2))

    state = initialize_subgame(rows, cols, seed, sub_game_id)
    initial_cop = Position(state.cop_pos.row, state.cop_pos.col)
    initial_thief = Position(state.thief_pos.row, state.thief_pos.col)
    turns: list[TurnRecord] = []

    for move_num in range(1, max_moves + 1):
        state.move_number = move_num

        thief_obs = build_observation(AgentRole.THIEF, state, rows, cols, obs_radius)
        thief_msg = cop_agent.generate_message(  # type: ignore[attr-defined]
            build_observation(AgentRole.COP, state, rows, cols, obs_radius)
        )

        thief_agent.receive_message(thief_msg)  # type: ignore[attr-defined]
        thief_action: Action = thief_agent.decide(thief_obs)  # type: ignore[attr-defined]
        thief_msg_out = thief_agent.generate_message(thief_obs)  # type: ignore[attr-defined]

        cop_obs = build_observation(AgentRole.COP, state, rows, cols, obs_radius)
        cop_agent.receive_message(thief_msg_out)  # type: ignore[attr-defined]
        cop_action: Action = cop_agent.decide(cop_obs)  # type: ignore[attr-defined]
        cop_msg_out = cop_agent.generate_message(cop_obs)  # type: ignore[attr-defined]

        barriers_snapshot = list(state.barriers)

        new_thief = _apply_agent_action(
            state.thief_pos, thief_action, rows, cols, barriers_snapshot, state, max_barriers, allow_diagonal
        )
        new_cop = _apply_agent_action(
            state.cop_pos, cop_action, rows, cols, state.barriers, state, max_barriers, allow_diagonal
        )

        state.thief_pos = new_thief
        state.cop_pos = new_cop

        dist = manhattan(state.cop_pos, state.thief_pos)
        captured = detect_capture(state)

        turns.append(TurnRecord(
            turn=move_num,
            cop_pos=Position(state.cop_pos.row, state.cop_pos.col),
            thief_pos=Position(state.thief_pos.row, state.thief_pos.col),
            barriers=list(state.barriers),
            cop_action=cop_action.action_type.value,
            thief_action=thief_action.action_type.value,
            cop_message=cop_msg_out,
            thief_message=thief_msg_out,
            distance=dist,
            capture=captured,
        ))

        if captured:
            state.winner = AgentRole.COP
            state.done = True
            break

    if not state.done:
        state.winner = AgentRole.THIEF
        state.done = True

    cop_score, thief_score = compute_scores(state.winner)

    return SubGameResult(
        sub_game_id=sub_game_id,
        grid_size=(rows, cols),
        winner=state.winner,
        moves=len(turns),
        capture=(state.winner == AgentRole.COP),
        cop_score=cop_score,
        thief_score=thief_score,
        initial_cop=initial_cop,
        initial_thief=initial_thief,
        final_cop=state.cop_pos,
        final_thief=state.thief_pos,
        barriers=list(state.barriers),
        turns=turns,
    )


def run_full_game(cop_agent: object, thief_agent: object, config: dict | None = None) -> list[SubGameResult]:
    if config is None:
        config = cfg.load_config()
    num_games = int(config["num_games"])
    results = []
    for i in range(1, num_games + 1):
        result = run_subgame(i, cop_agent, thief_agent, config)
        results.append(result)
    return results
