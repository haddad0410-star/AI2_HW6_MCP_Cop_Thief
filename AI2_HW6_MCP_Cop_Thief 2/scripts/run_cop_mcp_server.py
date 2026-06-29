"""
Launch the Cop MCP Server.

Attempts to start a real FastMCP HTTP server on port 8001.
Falls back to printing the local transport tool list if FastMCP is unavailable.

Usage:
    uv run python scripts/run_cop_mcp_server.py
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

from src.mcp_servers.cop_server import build_cop_server

transport = build_cop_server()
print(f"Cop MCP Server — {transport.server_name}")
print("URL (if FastMCP running): http://localhost:8001/mcp")
print("Available tools:")
for tool in transport.list_tools():
    print(f"  - {tool['name']}: {tool['description']}")

try:
    from fastmcp import FastMCP

    import src.config_loader as cfg

    cfg.set_config_path("config/config.json")
    mcp = FastMCP("cop-mcp-server")

    for tool in transport.list_tools():
        name = tool["name"]
        fn = transport._tools[name].fn
        mcp.tool(fn, name=name)

    print("\nStarting FastMCP HTTP server on port 8001...")
    mcp.run(port=8001)
except ImportError:
    print(
        "\nNote: FastMCP not installed. Running in local-transport mode only.\n"
        "Install with: uv add fastmcp\n"
        "This is a known limitation — see reports/final_audit.md"
    )
