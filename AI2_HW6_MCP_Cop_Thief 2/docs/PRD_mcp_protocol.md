# PRD — MCP Protocol

## Architecture Principle
The MCP client (orchestrator) contains the agent intelligence.
MCP servers are stateful tool providers — they do NOT contain the LLM or decision logic.

## Why Two Servers?
- Cop server and Thief server are logically isolated.
- Neither server knows the other's full state.
- This enforces partial observability at the architecture level.

## Cop Server Tools (port 8001)
| Tool | Description |
|---|---|
| get_cop_observation | Return stored cop observation dict |
| receive_thief_message | Store incoming thief NL message |
| send_cop_message | Record outgoing cop NL message |
| propose_cop_action | Store proposed action string |
| place_barrier | Attempt barrier placement |
| get_game_rules | Return game config |

## Thief Server Tools (port 8002)
| Tool | Description |
|---|---|
| get_thief_observation | Return stored thief observation dict |
| receive_cop_message | Store incoming cop NL message |
| send_thief_message | Record outgoing thief NL message |
| propose_thief_action | Store proposed action string |
| get_game_rules | Return game config |

## Transport
- Default: `LocalMCPTransport` (in-process, no HTTP).
- Optional: FastMCP HTTP (`uv add fastmcp`) for real network transport.
- Tests always use LocalMCPTransport — no network required.

## Limitation
Real FastMCP HTTP servers were not deployed during this submission.
Local in-process transport is used. See reports/final_audit.md.
