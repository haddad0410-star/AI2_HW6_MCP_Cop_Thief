# PRD — Game Engine

## Grid
- Rows × Cols, default 5×5, read from config.
- No diagonal movement by default.
- Barriers block movement for both agents.

## Turn Order (thief_first)
1. Thief observes (partial), sends NL message, selects action.
2. Cop observes (partial), reads thief message, sends NL message, selects action.
3. Engine resolves both moves simultaneously.
4. Capture check after cop moves.

## Winning Conditions
- Cop win: cop position == thief position after cop move.
- Thief win: thief survives all max_moves turns.

## Barriers
- Cop only, max 5 per sub-game.
- Barrier is placed on cop's current cell.
- Cannot duplicate barriers.
- Both agents cannot traverse a barrier cell.

## Sub-game / Full Game
- Full game = 6 sub-games.
- Each sub-game resets grid state; barriers start fresh.
- Deterministic starting positions via seed + sub_game_id.
