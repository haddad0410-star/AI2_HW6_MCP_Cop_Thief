# HW6 Requirements Checklist

| Requirement | Source | Implementation Plan | Evidence Path | Status |
|---|---|---|---|---|
| Two autonomous AI agents (Cop, Thief) | Assignment spec §1 | `src/agents/cop_agent.py`, `src/agents/thief_agent.py` | `src/agents/` | ✅ |
| Two separate MCP servers | Assignment spec §2 | `src/mcp_servers/cop_server.py`, `src/mcp_servers/thief_server.py` | `src/mcp_servers/` | ✅ |
| Orchestrator is MCP client | Assignment spec §3 | `src/orchestrator.py`, `src/mcp_client.py` | `src/orchestrator.py` | ✅ |
| 2D grid, default 5×5 | Assignment spec §4 | `src/grid.py`, `config/config.json` | `config/config.json` | ✅ |
| Full game = 6 sub-games | Assignment spec §4 | `src/game_engine.py` | `outputs/full_game_log.json` | ✅ |
| Each sub-game = up to 25 moves | Assignment spec §4 | `config/config.json` `max_moves: 25` | `config/config.json` | ✅ |
| Cop wins on exact-square capture | Assignment spec §4 | `src/game_engine.py::detect_capture` | `tests/test_game_engine.py` | ✅ |
| Thief wins on max_moves survival | Assignment spec §4 | `src/game_engine.py::run_subgame` | `tests/test_game_engine.py` | ✅ |
| Cop may place barriers (max 5) | Assignment spec §4 | `src/game_engine.py::place_barrier` | `tests/test_barriers.py` | ✅ |
| Barriers block movement | Assignment spec §4 | `src/grid.py::valid_moves` | `tests/test_barriers.py` | ✅ |
| Thief cannot place barriers | Assignment spec §4 | Enforced in `game_engine.py` | `tests/test_barriers.py` | ✅ |
| Scoring: cop_win=20, thief_loss=5 | Assignment spec §5 | `config/config.json`, `src/scoring.py` | `tests/test_scoring.py` | ✅ |
| Scoring: thief_win=10, cop_loss=5 | Assignment spec §5 | `config/config.json`, `src/scoring.py` | `tests/test_scoring.py` | ✅ |
| Natural-language communication | Assignment spec §6 | `src/natural_language.py` | `tests/test_natural_language.py` | ✅ |
| Messages not only raw coordinates | Assignment spec §6 | NL generator uses intent/strategy text | `tests/test_natural_language.py` | ✅ |
| Partial observability (radius=2) | Assignment spec §7 | `src/observation.py` | `tests/test_observation.py` | ✅ |
| Dec-POMDP tuple in README | Assignment spec §7 | README.md §5 | `README.md` | ✅ |
| config/config.json (no hardcoded params) | Assignment spec §8 | `src/config_loader.py` used everywhere | `config/config.json` | ✅ |
| Sanity checks 2×2, 3×3, 4×4, 5×5 | Assignment spec §9 | `scripts/run_sanity_*.py` | `outputs/sanity_*.json` | ✅ |
| internal_game_report.json | Assignment spec §10 | `src/report_builder.py` | `reports/internal_game_report.json` | ✅ |
| email_report_body.json (JSON only) | Assignment spec §10 | `src/report_builder.py` | `outputs/email_report_body.json` | ✅ |
| Gmail API dry-run default | Assignment spec §11 | `src/gmail_reporter.py` | `tests/test_gmail_dry_run.py` | ✅ |
| Gmail real-send mode (--send flag) | Assignment spec §11 | `scripts/send_report_gmail.py --send` | `reports/gmail_report.md` | ✅ |
| Credentials outside project | Assignment spec §11 | `.env.example`, `GOOGLE_CREDENTIALS_DIR` env var | `.env.example` | ✅ |
| Scientific README with Dec-POMDP | Assignment spec §12 | `README.md` | `README.md` | ✅ |
| docs/PRD.md, PLAN.md, TODO.md | Assignment spec §13 | `docs/` directory | `docs/` | ✅ |
| pyproject.toml (uv) | Assignment spec §13 | `pyproject.toml` | `pyproject.toml` | ✅ |
| .env.example (no .env) | Assignment spec §13 | `.env.example` | `.env.example` | ✅ |
| .gitignore | Assignment spec §13 | `.gitignore` | `.gitignore` | ✅ |
| Tests (≥85% coverage target) | Assignment spec §13 | `tests/` directory | `tests/` | ✅ |
| ruff linting clean | Assignment spec §13 | `ruff check src tests scripts` | CI / manual | ✅ |
| No secrets/credentials in repo | Assignment spec §13 | `test_security_clean.py`, `.gitignore` | `tests/test_security_clean.py` | ✅ |
| Figures (4 charts) | Assignment spec §11 | `scripts/make_figures.py` | `figures/*.png` | ✅ |
| Validator passes all checks | Assignment spec §14 | `src/validator.py` | Terminal output | ✅ |
| Screenshots README.md | Assignment spec §15 | `screenshots/README.md` | `screenshots/README.md` | ✅ |
| MCP architecture documented | Assignment spec §7 | `docs/PRD_mcp_protocol.md` | `docs/PRD_mcp_protocol.md` | ✅ |
| Final audit report | Assignment spec §18 | `reports/final_audit.md`, `outputs/final_audit.json` | `reports/final_audit.md` | ✅ |

## Notes

- **MCP Servers**: Implemented with `FastMCP` if available; falls back to local MCP-compatible transport (`src/mcp_transport.py`).
- **LLM**: Deterministic rule-based agents used by default; optional LLM integration if API keys present.
- **Gmail**: Dry-run by default; real send requires external credentials and explicit `--send` flag.
- **Inter-group bonus**: Not implemented.
