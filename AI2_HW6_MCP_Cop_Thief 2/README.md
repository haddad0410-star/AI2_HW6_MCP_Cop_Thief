# AI2 HW6 — Dual AI Agent Conversation via MCP Servers

**Students:**
- Edward Haddad — 214083115
- Donia Naser — 212810493

**Group:** Edward-Donia-HW6

---

## 1. Assignment Overview

This project implements a Cop vs. Thief pursuit-evasion game on a 2D grid, coordinated through two Model Context Protocol (MCP) servers and an orchestrating client. Two autonomous AI agents communicate in natural language while playing a partially observable game under the Dec-POMDP framework.

---

## 2. Game Rules

| Parameter | Value |
|---|---|
| Grid size | 5×5 (default, configurable) |
| Full game | 6 sub-games |
| Moves per sub-game | up to 25 |
| Max barriers (cop) | 5 |
| Diagonal movement | disabled |

**Capture:** Cop wins when cop's position equals thief's position after a cop move.

**Escape:** Thief wins by surviving all max_moves turns in a sub-game.

**Barriers:** Cop (only) may place a barrier on its current cell instead of moving. Barriers block future movement for both agents. Max 5 per sub-game.

**Turn order (thief_first):**
1. Thief observes, generates NL message, selects action.
2. Cop observes, reads thief message, generates NL message, selects action.
3. Engine resolves both moves. Capture check after cop moves.

### Scoring

| Event | Cop | Thief |
|---|---|---|
| Cop wins (capture) | +20 | +5 |
| Thief wins (escape) | +5 | +10 |

---

## 3. Formal Dec-POMDP Model

The game is formalised as a **Decentralised Partially Observable Markov Decision Process (Dec-POMDP)**:

```
⟨n, S, {Aᵢ}, P, R, {Ωᵢ}, O, γ⟩
```

| Symbol | Definition |
|---|---|
| **n** | 2 agents: Cop (i=1), Thief (i=2) |
| **S** | Set of grid states: (cop_pos, thief_pos, barriers_set, move_number) |
| **{Aᵢ}** | Cop: {up, down, left, right, stay, place_barrier}; Thief: {up, down, left, right, stay} |
| **P** | Deterministic transition: P(s'\|s, a_cop, a_thief) ∈ {0,1} given move rules |
| **R** | Reward: R(cop_win)=(20,5), R(thief_win)=(5,10) for (cop, thief) |
| **{Ωᵢ}** | Cop observation: own pos + cells within radius 2; Thief: same from own pos |
| **O** | O(o_i\|s, a) = 1 if o_i matches the partial view of s from agent i's perspective |
| **γ** | Discount factor γ = 1.0 (episodic sub-games, no discounting within episode) |

**Partial Observability:** Each agent observes only cells within Manhattan distance ≤ 2. Opponent is visible only within this radius; otherwise a vague directional hint is given.

---

## 4. Architecture

```
┌─────────────────────────────────────────────────────┐
│               Orchestrator (MCP Client)              │
│  src/orchestrator.py                                 │
│                                                      │
│  ┌──────────────┐    ┌──────────────┐               │
│  │   CopAgent   │    │  ThiefAgent  │  (decision     │
│  │  cop_agent.py│    │thief_agent.py│   logic here)  │
│  └──────┬───────┘    └──────┬───────┘               │
│         │ MCPClient.call()  │ MCPClient.call()       │
└─────────┼───────────────────┼─────────────────────┘
          ▼                   ▼
┌─────────────────┐  ┌─────────────────┐
│  Cop MCP Server │  │ Thief MCP Server │
│  (port 8001)    │  │  (port 8002)     │
│  cop_server.py  │  │ thief_server.py  │
│  [tool provider]│  │ [tool provider]  │
└─────────────────┘  └─────────────────┘
          │                   │
          └─────────┬─────────┘
                    ▼
          ┌──────────────────┐
          │   Game Engine    │
          │ game_engine.py   │
          │  (neutral ref.)  │
          └──────────────────┘
```

**Key principle:** Agent intelligence (decide(), generate_message()) lives in the ORCHESTRATOR (client side), not in the MCP servers. Servers are pure tool providers.

---

## 5. MCP Protocol

### Why Two Servers?
- Isolation: neither server sees the other's full state.
- Enforces partial observability at the architecture level.
- Mirrors real multi-agent systems where each agent has a dedicated endpoint.

### Transport
- **Default:** `LocalMCPTransport` (in-process, no HTTP) — always works offline.
- **Optional:** FastMCP HTTP (`uv add fastmcp`) for real network transport on ports 8001/8002.

### Tool Lists
**Cop server:** get_cop_observation, receive_thief_message, send_cop_message, propose_cop_action, place_barrier, get_game_rules

**Thief server:** get_thief_observation, receive_cop_message, send_thief_message, propose_thief_action, get_game_rules

---

## 6. Natural-Language Communication

Agents exchange natural-language messages every turn. Messages are not raw coordinates.

**Cop examples:**
- "I am narrowing the search toward the north corridor and may block an escape route."
- "Closing in from the south side; barriers are being considered to cut off retreat."

**Thief examples:**
- "I think the cop is somewhere to the east, so I will avoid that corridor."
- "I will feint north and then cut back — unpredictability is my best ally."

**Parsing:** `src/natural_language.py` extracts directional words, intent keywords, and deception signals. Agents use these hints to adjust their next move.

---

## 7. Partial Observability

Each agent observes:
- Own position (exact).
- All cells within Manhattan distance ≤ 2 (observation_radius from config).
- Barriers within that radius.
- Opponent position if within radius; otherwise a vague hint ("possibly north-west", "not visible").
- Last 4 natural-language messages.
- Current move number and remaining barrier budget.

Outside the observation radius, the opponent's position is **unknown**. This is the Dec-POMDP observability constraint.

---

## 8. Strategies

### Cop (deterministic)
1. If thief is visible → move to minimise Manhattan distance.
2. If thief is not visible → guess direction from NL message hint.
3. Place barrier (20% chance) when budget available and strategic.

### Thief (deterministic)
1. If cop is visible → maximise Manhattan distance + escape freedom score.
2. If cop is not visible → use cop message hint to avoid hinted direction.
3. Generate misleading messages ("feint") to confuse cop.

### Optional Q-Learning
`src/strategies/q_learning_optional.py` contains a tabular Q-learning skeleton.
**Bellman update:** Q(s,a) ← Q(s,a) + α·[r + γ·max_{a'} Q(s',a') − Q(s,a)]
Not used in main game loop (demonstration only).

---

## 9. Sanity Tests

| Grid | Script | Output |
|---|---|---|
| 2×2 | scripts/run_sanity_2x2.py | outputs/sanity_2x2.json |
| 3×3 | scripts/run_sanity_3x3.py | outputs/sanity_3x3.json |
| 4×4 | run_full_game with override | outputs/sanity_4x4.json |
| 5×5 | scripts/run_full_game.py | outputs/full_game_log.json |

---

## 10. Final Game Results

See `reports/internal_game_report.json` for complete results after running the full game.
See `figures/` for charts.

---

## 11. Gmail Reporting

**Dry-run (default):**
```bash
uv run python scripts/send_report_gmail.py
```
Writes `outputs/email_report_body.json` — JSON only, no free text.

**Draft mode:**
```bash
uv run python scripts/send_report_gmail.py --draft
```

**Real send:**
```bash
GOOGLE_CREDENTIALS_DIR=/path/outside/project/google_client \
uv run python scripts/send_report_gmail.py --send
```

**Credentials:** credentials.json and token.json must be in `GOOGLE_CREDENTIALS_DIR` (outside this project). Never committed to git.

---

## 12. Security

- No `.env` file in repo (see `.env.example` only).
- No `credentials.json` or `token.json` in repo.
- No hardcoded API keys.
- `.gitignore` covers all secret patterns.
- `test_security_clean.py` verifies this on every test run.

---

## 13. How to Run

```bash
# Install dependencies
uv sync

# Sanity checks
uv run python scripts/run_sanity_2x2.py
uv run python scripts/run_sanity_3x3.py

# Full 6-subgame game
uv run python scripts/run_full_game.py

# Generate figures
uv run python scripts/make_figures.py

# Run validator
uv run python src/validator.py

# Run tests
uv run pytest tests/ -v

# With coverage (if pytest-cov available)
uv run pytest tests/ -v --cov=src --cov-report=term-missing

# Lint
uv run ruff check src tests scripts

# MCP server inspection (local transport)
uv run python scripts/run_cop_mcp_server.py
uv run python scripts/run_thief_mcp_server.py

# Gmail dry-run
uv run python scripts/send_report_gmail.py

# Gmail real send (requires external credentials)
GOOGLE_CREDENTIALS_DIR=/path/to/creds uv run python scripts/send_report_gmail.py --send
```

---

## 14. Screenshots

See `screenshots/README.md` for instructions. Screenshots must be captured manually.

---

## 15. Limitations

1. **MCP Transport:** LocalMCPTransport (in-process) is used by default. FastMCP HTTP servers were not deployed during this submission. The server code is correct and ready for FastMCP; install with `uv add fastmcp`.

2. **LLM:** Deterministic rule-based agents are used. No paid LLM API is required or used. Agent strategies are clearly labelled as "local deterministic AI-agent strategies".

3. **Gmail:** Dry-run mode only by default. Real email send requires external OAuth credentials (credentials.json + token.json in GOOGLE_CREDENTIALS_DIR outside the project).

4. **Inter-group game:** Bonus feature not implemented.

---

## 16. Recommended Self-Score

| Category | Max | Our Score | Notes |
|---|---|---|---|
| Two AI agents | 15 | 15 | Cop + Thief, full NL communication |
| Two MCP servers | 15 | 13 | Local transport; FastMCP HTTP not deployed |
| Partial observability | 10 | 10 | Full Dec-POMDP model |
| Game mechanics | 15 | 15 | Barriers, scoring, 6 sub-games, deterministic |
| Natural language | 10 | 10 | Templates + parser; intent/deception |
| JSON reports | 10 | 10 | Internal + email body, valid JSON |
| Gmail API | 10 | 8 | Dry-run complete; real send not tested |
| Code quality | 10 | 10 | Ruff clean, tests, validator |
| Documentation | 5 | 5 | Full docs, scientific README |
| **Total** | **100** | **96** | |

---

## 17. File Structure

```
AI2_HW6_MCP_Cop_Thief/
├── README.md
├── pyproject.toml
├── .gitignore
├── .env.example
├── config/config.json
├── src/          — game engine, agents, MCP servers, orchestrator
├── tests/        — all test modules
├── scripts/      — run scripts
├── docs/         — PRD files
├── reports/      — JSON reports and markdown reports
├── outputs/      — run logs and JSON outputs
├── figures/      — matplotlib charts
└── screenshots/  — manual captures (see screenshots/README.md)
```
