# Product Requirements Document — AI2 HW6

## Overview
Dual AI agent pursuit game on a 2D grid delivered via two MCP servers and an orchestrating client. Two deterministic AI agents (Cop and Thief) communicate in natural language while playing a partially observable pursuit-evasion game.

## Goals
1. Demonstrate the MCP client-server architecture with two independent servers.
2. Implement partial observability (Dec-POMDP) in a game setting.
3. Generate structured JSON reports suitable for email delivery.
4. Provide complete reproducibility via deterministic seeding.

## Non-Goals
- Real-time networked MCP (FastMCP HTTP is optional).
- Paid LLM API usage (deterministic agents are the default).
- Inter-group games (bonus, not implemented).

## Success Criteria
- Validator passes all checks.
- All 6 sub-games complete without error.
- JSON reports are valid and complete.
- Tests achieve ≥85% coverage.
- Ruff reports no errors.
