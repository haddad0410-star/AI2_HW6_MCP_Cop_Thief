# Implementation Plan — AI2 HW6

## Architecture

```
Orchestrator (src/orchestrator.py)  ← MCP Client
    ├── MCPClient → cop_server (LocalMCPTransport)
    ├── MCPClient → thief_server (LocalMCPTransport)
    ├── CopAgent  (decision logic, NOT in server)
    ├── ThiefAgent (decision logic, NOT in server)
    └── GameEngine (neutral referee)
```

## Phase Order
1. Config & models
2. Grid + game engine
3. Partial observation
4. Natural language
5. Agents & strategies
6. MCP servers & transport
7. Orchestrator
8. Reports & Gmail
9. Figures
10. Tests, validator, docs

## Key Design Decisions
- Agent logic lives in the ORCHESTRATOR (client-side), not in MCP servers.
- MCP servers are stateful tool providers only.
- FastMCP HTTP is optional; LocalMCPTransport is the always-available fallback.
- No paid LLM; deterministic rule-based strategies by default.
- All parameters come from config/config.json.
