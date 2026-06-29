# PRD — Agent Strategy

## Cop Strategy (local deterministic)
1. If thief is visible (within observation radius): move to minimise Manhattan distance using BFS.
2. If thief is not visible: use NL message hint to guess direction; move toward guessed position.
3. Barrier placement: probabilistic (20% chance when budget available and move > 3).

## Thief Strategy (local deterministic)
1. If cop is visible: maximise Manhattan distance + number of free neighbouring cells.
2. If cop is not visible: use cop NL message to avoid hinted direction.
3. Sometimes generate misleading messages (deception rate embedded in templates).

## Natural Language Integration
- CopAgent calls `receive_message(text)` on incoming thief messages.
- `convert_message_to_strategy_hint` extracts direction words, intents, deception flags.
- Agent adjusts `_guess_target` / penalised move list accordingly.

## Optional Q-Learning
See `src/strategies/q_learning_optional.py`.
Not used in the main game loop. Included for demonstration only.
Bellman update: Q(s,a) ← Q(s,a) + α·[r + γ·max Q(s',a') − Q(s,a)]
