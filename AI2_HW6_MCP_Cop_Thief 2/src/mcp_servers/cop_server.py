"""
Cop MCP Server.

Exposes tools that the orchestrator (MCP client) calls to drive the cop agent.
Agent decision logic lives in the ORCHESTRATOR, not here.
This server is a stateful tool provider only.

Tool list:
  get_cop_observation, receive_thief_message, send_cop_message,
  propose_cop_action, place_barrier, get_game_rules
"""
from __future__ import annotations

from typing import Any

import src.config_loader as cfg
from src.mcp_transport import LocalMCPTransport

_COP_STATE: dict[str, Any] = {
    "observation": {},
    "last_thief_message": "",
    "last_cop_message": "",
    "proposed_action": "stay",
    "barriers_placed": 0,
}


def _get_cop_observation(**kwargs: Any) -> dict[str, Any]:
    return _COP_STATE["observation"]


def _receive_thief_message(text: str = "", **kwargs: Any) -> dict[str, str]:
    _COP_STATE["last_thief_message"] = text
    return {"status": "received", "text": text}


def _send_cop_message(text: str = "", **kwargs: Any) -> dict[str, str]:
    _COP_STATE["last_cop_message"] = text
    return {"status": "sent", "text": text}


def _propose_cop_action(action: str = "stay", reason: str = "", **kwargs: Any) -> dict[str, str]:
    _COP_STATE["proposed_action"] = action
    return {"action": action, "reason": reason}


def _place_barrier(row: int = 0, col: int = 0, **kwargs: Any) -> dict[str, Any]:
    config = cfg.load_config()
    max_b = int(config.get("max_barriers", 5))
    if _COP_STATE["barriers_placed"] >= max_b:
        return {"success": False, "reason": "barrier budget exhausted"}
    _COP_STATE["barriers_placed"] += 1
    return {"success": True, "row": row, "col": col, "total": _COP_STATE["barriers_placed"]}


def _get_game_rules(**kwargs: Any) -> dict[str, Any]:
    config = cfg.load_config()
    return {
        "grid_size": config["grid_size"],
        "max_moves": config["max_moves"],
        "max_barriers": config["max_barriers"],
        "scoring": config["scoring"],
        "allow_diagonal": config.get("allow_diagonal", False),
    }


def set_cop_observation(obs: dict[str, Any]) -> None:
    _COP_STATE["observation"] = obs


def get_proposed_cop_action() -> str:
    return str(_COP_STATE["proposed_action"])


def reset_cop_state() -> None:
    _COP_STATE.update({
        "observation": {},
        "last_thief_message": "",
        "last_cop_message": "",
        "proposed_action": "stay",
        "barriers_placed": 0,
    })


def build_cop_server() -> LocalMCPTransport:
    transport = LocalMCPTransport("cop-mcp-server")
    transport.register_tool("get_cop_observation", "Return current cop observation", _get_cop_observation)
    transport.register_tool("receive_thief_message", "Store thief's NL message", _receive_thief_message)
    transport.register_tool("send_cop_message", "Send cop NL message", _send_cop_message)
    transport.register_tool("propose_cop_action", "Record cop's proposed action", _propose_cop_action)
    transport.register_tool("place_barrier", "Place a barrier at a position", _place_barrier)
    transport.register_tool("get_game_rules", "Return game configuration rules", _get_game_rules)
    return transport
