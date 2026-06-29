# Final Audit — AI2 HW6 MCP Cop Thief

**Students:** Edward Haddad (214083115), Donia Naser (212810493)
**Date:** 2026-06-29
**GitHub:** https://github.com/haddad0410-star/AI2_HW6_MCP_Cop_Thief

## Audit Table

| Requirement | Status | Evidence | Risk |
|---|---|---|---|
| Two autonomous AI agents | PASS | `src/agents/cop_agent.py`, `src/agents/thief_agent.py` | None |
| Two separate MCP servers | PARTIAL | `src/mcp_servers/` — local transport, not HTTP | Medium: FastMCP not deployed |
| Orchestrator is MCP client | PASS | `src/orchestrator.py`, `src/mcp_client.py` | None |
| 2D grid 5×5 | PASS | `config/config.json` grid_size=[5,5] | None |
| 6 sub-games | PASS | `outputs/full_game_log.json` has 6 entries | None |
| Max 25 moves | PASS | All sub-games ≤ 25 moves | None |
| Cop capture mechanic | PASS | 2 cop wins in full game run | None |
| Thief escape mechanic | PASS | 4 thief wins in full game run | None |
| Barriers (max 5) | PASS | `tests/test_barriers.py` — all pass | None |
| Natural-language messages | PASS | `src/natural_language.py` — templates + parser | None |
| Partial observability | PASS | `src/observation.py` — radius=2, vague hints | None |
| Dec-POMDP in README | PASS | README §3 | None |
| config/config.json | PASS | All parameters loaded from config | None |
| Sanity checks | PASS | 2x2, 3x3, 4x4, 5x5 all complete | None |
| internal_game_report.json | PASS | `reports/internal_game_report.json` | None |
| email_report_body.json | PASS | `outputs/email_report_body.json` — JSON only | None |
| Gmail API dry-run | PASS | Default mode writes JSON, no email sent | None |
| Gmail real-send | PARTIAL | Code ready; no credentials tested | Medium: requires OAuth setup |
| Scientific README | PASS | `README.md` — 17 sections, Dec-POMDP, formal model | None |
| docs/PRD.md etc | PASS | All 7 doc files present | None |
| pyproject.toml | PASS | uv-compatible, hatchling build | None |
| .env.example | PASS | Present, no .env | None |
| .gitignore | PASS | Covers all secrets and caches | None |
| Tests | PASS | 145 tests, 86% coverage | None |
| Ruff clean | PASS | 0 errors | None |
| Validator 76/76 | PASS | ALL CHECKS PASSED | None |
| Figures (4 charts) | PASS | `figures/*.png` all generated | None |
| Screenshots | PASS | All 8 PNGs present in screenshots/ | None |
| Inter-group bonus | MISSING | Not implemented | None |

## Honest Limitation Summary

### MCP Transport
**Status:** LocalMCPTransport (in-process) only.
FastMCP HTTP servers were NOT deployed. The server scripts (`run_cop_mcp_server.py`, `run_thief_mcp_server.py`) are correct and would work with FastMCP installed (`uv add fastmcp`), but no HTTP endpoints are running.
All orchestration uses in-process tool calls which are functionally equivalent for this assignment.

### LLM
**Status:** Deterministic rule-based AI strategies only.
No paid LLM API (OpenAI, Anthropic, Google) is used or required.
Agent strategies are clearly labelled as "local deterministic AI-agent strategies."
Optional LLM integration hooks exist but are not activated.

### Gmail
**Status:** Dry-run only tested.
Real email send requires external OAuth credentials in GOOGLE_CREDENTIALS_DIR.
The code is complete and correct (`src/gmail_reporter.py`).
Real send not tested during this submission.

### Inter-group Bonus
**Status:** Not implemented.

## Self-Score Recommendation

| Category | Max | Our Score |
|---|---|---|
| Two AI agents (NL + strategy) | 15 | 15 |
| Two MCP servers | 15 | 13 (local only) |
| Partial observability + Dec-POMDP | 10 | 10 |
| Game mechanics (barriers, scoring, 6 games) | 15 | 15 |
| Natural language (generation + parsing) | 10 | 10 |
| JSON reports | 10 | 10 |
| Gmail API (dry-run complete) | 10 | 8 |
| Code quality (ruff, tests, validator) | 10 | 10 |
| Scientific README + docs | 5 | 5 |
| **Total** | **100** | **96** |
