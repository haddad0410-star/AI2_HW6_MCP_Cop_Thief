"""
Thief MCP Server.

Exposes tools that the orchestrator (MCP client) calls to drive the thief agent.
Agent decision logic lives in the ORCHESTRATOR, not here.

Tool list:
  get_thief_observation, receive_cop_message, send_thief_message,
  propose_thief_action, get_game_rules
"""
from __future__ import annotations

from typing import Any

import src.config_loader as cfg
from src.mcp_transport import LocalMCPTransport

_THIEF_STATE: dict[str, Any] = {
    "observation": {},
    "last_cop_message": "",
    "last_thief_message": "",
    "proposed_action": "stay",
}


def _get_thief_observation(**kwargs: Any) -> dict[str, Any]:
    return _THIEF_STATE["observation"]


def _receive_cop_message(text: str = "", **kwargs: Any) -> dict[str, str]:
    _THIEF_STATE["last_cop_message"] = text
    return {"status": "received", "text": text}


def _send_thief_message(text: str = "", **kwargs: Any) -> dict[str, str]:
    _THIEF_STATE["last_thief_message"] = text
    return {"status": "sent", "text": text}


def _propose_thief_action(action: str = "stay", reason: str = "", **kwargs: Any) -> dict[str, str]:
    _THIEF_STATE["proposed_action"] = action
    return {"action": action, "reason": reason}


def _get_game_rules(**kwargs: Any) -> dict[str, Any]:
    config = cfg.load_config()
    return {
        "grid_size": config["grid_size"],
        "max_moves": config["max_moves"],
        "scoring": config["scoring"],
        "allow_diagonal": config.get("allow_diagonal", False),
    }


def set_thief_observation(obs: dict[str, Any]) -> None:
    _THIEF_STATE["observation"] = obs


def get_proposed_thief_action() -> str:
    return str(_THIEF_STATE["proposed_action"])


def reset_thief_state() -> None:
    _THIEF_STATE.update({
        "observation": {},
        "last_cop_message": "",
        "last_thief_message": "",
        "proposed_action": "stay",
    })


def build_thief_server() -> LocalMCPTransport:
    transport = LocalMCPTransport("thief-mcp-server")
    transport.register_tool("get_thief_observation", "Return current thief observation", _get_thief_observation)
    transport.register_tool("receive_cop_message", "Store cop's NL message", _receive_cop_message)
    transport.register_tool("send_thief_message", "Send thief NL message", _send_thief_message)
    transport.register_tool("propose_thief_action", "Record thief's proposed action", _propose_thief_action)
    transport.register_tool("get_game_rules", "Return game configuration rules", _get_game_rules)
    return transport
