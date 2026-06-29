"""
MCP Client — orchestrator-side interface.

Wraps LocalMCPTransport (or a real FastMCP HTTP client if available) so the
orchestrator always speaks the same call() interface regardless of transport.
"""
from __future__ import annotations

from typing import Any

from src.mcp_transport import LocalMCPTransport


class MCPClient:
    """Thin client over a LocalMCPTransport (or future HTTP transport)."""

    def __init__(self, transport: LocalMCPTransport) -> None:
        self._transport = transport

    @property
    def server_name(self) -> str:
        return self._transport.server_name

    def list_tools(self) -> list[dict[str, str]]:
        return self._transport.list_tools()

    def call(self, tool_name: str, **kwargs: Any) -> Any:
        return self._transport.call_tool(tool_name, **kwargs)

    def __repr__(self) -> str:
        return f"MCPClient({self._transport!r})"
