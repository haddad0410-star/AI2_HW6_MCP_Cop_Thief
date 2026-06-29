"""
Launch the Thief MCP Server.

Attempts to start a real FastMCP HTTP server on port 8002.
Falls back to printing the local transport tool list if FastMCP is unavailable.

Usage:
    uv run python scripts/run_thief_mcp_server.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.mcp_servers.thief_server import build_thief_server

transport = build_thief_server()
print(f"Thief MCP Server — {transport.server_name}")
print("URL (if FastMCP running): http://localhost:8002/mcp")
print("Available tools:")
for tool in transport.list_tools():
    print(f"  - {tool['name']}: {tool['description']}")

try:
    from fastmcp import FastMCP

    import src.config_loader as cfg

    cfg.set_config_path("config/config.json")
    mcp = FastMCP("thief-mcp-server")

    for tool in transport.list_tools():
        name = tool["name"]
        fn = transport._tools[name].fn
        mcp.tool(fn, name=name)

    print("\nStarting FastMCP HTTP server on port 8002...")
    mcp.run(port=8002)
except ImportError:
    print(
        "\nNote: FastMCP not installed. Running in local-transport mode only.\n"
        "Install with: uv add fastmcp\n"
        "This is a known limitation — see reports/final_audit.md"
    )
