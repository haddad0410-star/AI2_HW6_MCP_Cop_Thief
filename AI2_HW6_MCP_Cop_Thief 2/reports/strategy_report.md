# Strategy Report — AI2 HW6

## Cop Strategy (local deterministic AI-agent strategy)

### Algorithm
1. **Visible thief:** Predict thief's best escape move using 1-step lookahead (simulate thief's `max_distance + max_freedom` scoring). Move cop toward predicted next thief position.
2. **Hidden thief:** Track last-seen position. Apply NL hint (parsed directions) to adjust estimate. Fall back to systematic grid sweep.
3. **Barrier placement:** 30% probability when thief is visible and within range 2, and barrier budget remains.

### NL Integration
Parses thief messages for direction words (north/south/east/west), intent keywords (escape/feint), and deception signals. Uses these to adjust target estimate.

### Effectiveness
Won 2/6 sub-games. Effective when starting close to thief (sub-games 2, 4 where initial distance was 5 and 1 respectively).

## Thief Strategy (local deterministic AI-agent strategy)

### Algorithm
1. **Visible cop:** Score each move as `2 * manhattan_distance(move, cop) + freedom(move)`. Choose maximum.
2. **Hidden cop:** Parse cop message for direction hints. Penalise moves in hinted direction. Choose highest-freedom move.
3. **Deception:** Use "feint" and "diversionary" language templates to mislead cop's prediction.

### Effectiveness
Won 4/6 sub-games. Very effective at maintaining distance due to escape-freedom scoring.

## Q-Learning (Optional Skeleton)

Located in `src/strategies/q_learning_optional.py`. Not used in main game.

**Bellman Update:** Q(s,a) ← Q(s,a) + α·[r + γ·max_{a'} Q(s',a') − Q(s,a)]

State encoding: (cop_row, cop_col, thief_row, thief_col).
Action space: {up, down, left, right, stay, barrier}.
Would require thousands of training episodes to converge.
