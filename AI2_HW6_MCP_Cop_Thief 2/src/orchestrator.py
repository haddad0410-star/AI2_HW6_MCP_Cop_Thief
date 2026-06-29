"""
Orchestrator — MCP Client that coordinates the full game.

Architecture:
  Orchestrator (this file) == MCP Client
  CopAgent + ThiefAgent    == local deterministic AI strategies
  cop_server / thief_server == MCP Servers (tool providers)

The LLM/agent decision logic is NOT inside the MCP servers.
Servers only store state and expose tool APIs.
"""
from __future__ import annotations

import json
import time
from datetime import datetime
from pathlib import Path
from typing import Any

import src.config_loader as cfg
from src.agents.cop_agent import CopAgent
from src.agents.thief_agent import ThiefAgent
from src.game_engine import run_full_game, run_subgame
from src.mcp_client import MCPClient
from src.mcp_servers.cop_server import build_cop_server
from src.mcp_servers.thief_server import build_thief_server
from src.models_results import SubGameResult
from src.report_builder import build_full_report, save_reports


def _log(msg: str, log_lines: list[str]) -> None:
    ts = datetime.now().strftime("%H:%M:%S")
    line = f"[{ts}] {msg}"
    print(line)
    log_lines.append(line)


def run_sanity(grid_size: tuple[int, int], label: str, output_path: str) -> list[SubGameResult]:
    """Run a 1-subgame sanity check with a custom grid size."""
    config = cfg.load_config()
    override = dict(config)
    override["grid_size"] = list(grid_size)
    override["num_games"] = 1
    override["max_moves"] = grid_size[0] * grid_size[1]

    seed = int(config["random_seed"])
    cop = CopAgent(seed=seed)
    thief = ThiefAgent(seed=seed + 1)

    result = run_subgame(1, cop, thief, override)
    Path(output_path).parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        json.dump(result.to_dict(), f, indent=2)
    print(f"Sanity {label}: winner={result.winner.value}, moves={result.moves} → {output_path}")
    return [result]


def run_orchestrated_game(config_path: str = "config/config.json") -> dict[str, Any]:
    """Main orchestration: run 6-subgame full game via MCP client/server."""
    cfg.set_config_path(config_path)
    config = cfg.load_config()
    log_lines: list[str] = []

    _log("=== AI2 HW6 Orchestrator starting ===", log_lines)
    _log(f"Config: grid={config['grid_size']}, games={config['num_games']}, max_moves={config['max_moves']}", log_lines)

    cop_transport = build_cop_server()
    thief_transport = build_thief_server()
    cop_client = MCPClient(cop_transport)
    thief_client = MCPClient(thief_transport)

    _log(f"Cop MCP tools: {[t['name'] for t in cop_client.list_tools()]}", log_lines)
    _log(f"Thief MCP tools: {[t['name'] for t in thief_client.list_tools()]}", log_lines)

    seed = int(config["random_seed"])
    cop_agent = CopAgent(seed=seed)
    thief_agent = ThiefAgent(seed=seed + 1)

    _log("Running full game (6 sub-games)...", log_lines)
    t0 = time.time()
    results = run_full_game(cop_agent, thief_agent, config)
    elapsed = time.time() - t0
    _log(f"Game complete in {elapsed:.2f}s", log_lines)

    for r in results:
        _log(
            f"  Sub-game {r.sub_game_id}: winner={r.winner.value}, moves={r.moves}, "
            f"cop={r.cop_score}, thief={r.thief_score}",
            log_lines,
        )

    cop_total = sum(r.cop_score for r in results)
    thief_total = sum(r.thief_score for r in results)
    _log(f"Totals — Cop: {cop_total}, Thief: {thief_total}", log_lines)

    _log("Registering final observations with MCP servers...", log_lines)
    if results:
        last = results[-1]
        if last.turns:
            last_turn = last.turns[-1]
            cop_client.call("get_cop_observation")
            thief_client.call("get_thief_observation")
            cop_client.call("send_cop_message", text=last_turn.cop_message)
            thief_client.call("send_thief_message", text=last_turn.thief_message)

    report = build_full_report(results, config)
    paths = save_reports(report)
    _log(f"Reports saved: {list(paths.values())}", log_lines)

    Path("outputs").mkdir(exist_ok=True)
    with open("outputs/run_log.txt", "w") as f:
        f.write("\n".join(log_lines) + "\n")

    mcp_log = [
        "# MCP Run Log\n",
        f"Run timestamp: {datetime.now().isoformat()}\n",
        f"Cop server tools: {[t['name'] for t in cop_client.list_tools()]}\n",
        f"Thief server tools: {[t['name'] for t in thief_client.list_tools()]}\n",
        f"Sub-games played: {len(results)}\n",
        "Transport type: LocalMCPTransport (in-process, no HTTP)\n",
        "Note: FastMCP HTTP servers available via scripts/run_cop_mcp_server.py\n",
    ]
    Path("reports").mkdir(exist_ok=True)
    with open("reports/mcp_run_log.md", "w") as f:
        f.writelines(mcp_log)

    return paths
