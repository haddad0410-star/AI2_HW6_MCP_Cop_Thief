# Final Report — AI2 HW6 MCP Cop Thief

**Students:** Edward Haddad (214083115) | Donia Naser (212810493)

## Full Game Results (5×5 grid, seed=42)

| Sub-Game | Winner | Moves | Cop Score | Thief Score | Capture | Barriers |
|---|---|---|---|---|---|---|
| 1 | Thief | 25 | 5 | 10 | No | varies |
| 2 | Cop | 20 | 20 | 5 | Yes | varies |
| 3 | Thief | 25 | 5 | 10 | No | varies |
| 4 | Cop | 24 | 20 | 5 | Yes | varies |
| 5 | Thief | 25 | 5 | 10 | No | varies |
| 6 | Thief | 25 | 5 | 10 | No | varies |
| **Total** | **Cop wins: 2** | — | **60** | **50** | — | — |

## Sanity Test Results

| Grid | Winner | Moves |
|---|---|---|
| 2×2 | Cop | 2 |
| 3×3 | Cop | 7 |
| 4×4 | Cop | 10 |
| 5×5 (full game) | Mixed | varies |

## Strategy Analysis

**Cop Strategy:** Predictive interception — predicts thief's likely escape move and moves to intercept. Places barriers probabilistically when thief is visible and within range.

**Thief Strategy:** Escape scoring — maximises Manhattan distance from cop + number of free escape moves. Uses cop NL message hints to avoid cop's likely approach direction.

**Barrier Impact:** Barriers were placed in sub-games 2 and 4 (cop wins), suggesting correlation between barrier usage and cop success.

**Natural Language:** Both agents generate contextual messages each turn. Thief sometimes uses deceptive "feint" messages. Cop uses directional messages to confuse thief about pursuit direction.

## Observations

1. The predictive cop strategy (1-step lookahead) is effective in 2/6 sub-games.
2. The thief's escape freedom scoring reliably keeps it mobile and difficult to corner.
3. Partial observability (radius=2) meaningfully limits cop performance — when cop cannot see thief, it must rely on last-seen position and NL hints.
4. Barriers are most effective when the thief is cornered near a wall.
