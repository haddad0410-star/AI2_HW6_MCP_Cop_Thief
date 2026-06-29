"""Build and save internal game report and email body JSON."""
from __future__ import annotations

import json
from pathlib import Path
from typing import Any

from src.models_results import FullGameReport, SubGameResult


def build_full_report(results: list[SubGameResult], config: dict[str, Any]) -> FullGameReport:
    return FullGameReport(
        group_name=str(config.get("group_name", "")),
        students=list(config.get("students", [])),
        github_repo=str(config.get("github_repo", "")),
        cop_mcp_url=str(config.get("cop_mcp_url", "")),
        thief_mcp_url=str(config.get("thief_mcp_url", "")),
        timezone=str(config.get("timezone", "UTC")),
        config=config,
        sub_games=results,
    )


def build_email_body(report: FullGameReport) -> dict[str, Any]:
    d = report.to_dict()
    d.pop("config", None)
    sub_games_slim = []
    for sg in d.get("sub_games", []):
        slim = {k: v for k, v in sg.items() if k != "turns"}
        sub_games_slim.append(slim)
    d["sub_games"] = sub_games_slim
    return d


def save_reports(report: FullGameReport) -> dict[str, str]:
    Path("reports").mkdir(exist_ok=True)
    Path("outputs").mkdir(exist_ok=True)

    internal_path = "reports/internal_game_report.json"
    with open(internal_path, "w") as f:
        json.dump(report.to_dict(), f, indent=2)

    email_path = "outputs/email_report_body.json"
    with open(email_path, "w") as f:
        json.dump(build_email_body(report), f, indent=2)

    full_log_path = "outputs/full_game_log.json"
    with open(full_log_path, "w") as f:
        json.dump(report.to_dict(), f, indent=2)

    metrics = {
        "cop_total": report.cop_total,
        "thief_total": report.thief_total,
        "num_sub_games": len(report.sub_games),
        "cop_wins": sum(1 for g in report.sub_games if g.winner.value == "cop"),
        "thief_wins": sum(1 for g in report.sub_games if g.winner.value == "thief"),
        "avg_moves": (
            sum(g.moves for g in report.sub_games) / len(report.sub_games) if report.sub_games else 0
        ),
        "total_barriers": sum(len(g.barriers) for g in report.sub_games),
    }
    with open("outputs/metrics.json", "w") as f:
        json.dump(metrics, f, indent=2)

    return {
        "internal_report": internal_path,
        "email_body": email_path,
        "full_game_log": full_log_path,
        "metrics": "outputs/metrics.json",
    }
