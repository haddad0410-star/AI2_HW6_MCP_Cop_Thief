"""
Local MCP-compatible transport.

FastMCP/MCP cloud packages are optional. This module provides a deterministic
local in-process transport that implements the same tool/resource API contract.
All tests and the orchestrator use this transport by default.

LIMITATION: This is NOT a networked MCP server. It executes tools in-process.
The server scripts (run_cop_mcp_server.py, run_thief_mcp_server.py) show how
to launch the real FastMCP HTTP servers if the package is installed.
"""
from __future__ import annotations

from collections.abc import Callable
from typing import Any


class ToolDefinition:
    def __init__(self, name: str, description: str, fn: Callable[..., Any]) -> None:
        self.name = name
        self.description = description
        self.fn = fn


class LocalMCPTransport:
    """In-process MCP-compatible tool registry and caller."""

    def __init__(self, server_name: str) -> None:
        self.server_name = server_name
        self._tools: dict[str, ToolDefinition] = {}

    def register_tool(self, name: str, description: str, fn: Callable[..., Any]) -> None:
        self._tools[name] = ToolDefinition(name, description, fn)

    def list_tools(self) -> list[dict[str, str]]:
        return [{"name": t.name, "description": t.description} for t in self._tools.values()]

    def call_tool(self, name: str, **kwargs: Any) -> Any:
        if name not in self._tools:
            raise ValueError(f"Tool '{name}' not found in server '{self.server_name}'")
        return self._tools[name].fn(**kwargs)

    def __repr__(self) -> str:
        return f"LocalMCPTransport(server={self.server_name!r}, tools={list(self._tools)})"
