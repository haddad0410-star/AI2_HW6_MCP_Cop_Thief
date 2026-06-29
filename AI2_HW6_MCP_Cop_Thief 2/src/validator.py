"""Project validator — run with: uv run python src/validator.py"""
from __future__ import annotations

import json
import re
import sys
from pathlib import Path

REQUIRED_FILES = [
    "README.md", "pyproject.toml", ".gitignore", ".env.example",
    "config/config.json", "config/rate_limits.json",
    "src/__init__.py", "src/constants.py", "src/models.py",
    "src/config_loader.py", "src/grid.py", "src/game_engine.py",
    "src/scoring.py", "src/observation.py", "src/natural_language.py",
    "src/orchestrator.py", "src/report_builder.py", "src/gmail_reporter.py",
    "src/mcp_client.py", "src/mcp_transport.py",
    "src/agents/base_agent.py", "src/agents/cop_agent.py", "src/agents/thief_agent.py",
    "src/mcp_servers/cop_server.py", "src/mcp_servers/thief_server.py",
    "src/strategies/cop_strategy.py", "src/strategies/thief_strategy.py",
    "src/strategies/q_learning_optional.py",
    "docs/PRD.md", "docs/PLAN.md", "docs/TODO.md",
    "docs/PRD_game_engine.md", "docs/PRD_mcp_protocol.md",
    "docs/PRD_agent_strategy.md", "docs/PRD_gmail_reporter.md",
    "screenshots/README.md",
    "reports/requirements_checklist.md",
]

REQUIRED_OUTPUTS = [
    "outputs/full_game_log.json",
    "reports/internal_game_report.json",
    "outputs/email_report_body.json",
]

REQUIRED_FIGURES = [
    "figures/score_by_subgame.png",
    "figures/distance_over_time.png",
    "figures/game_paths.png",
    "figures/barrier_map.png",
]

FORBIDDEN_FILES = [
    ".env", "credentials.json", "token.json",
    "client_secret.json",
]

FORBIDDEN_PATTERNS = [
    r'AIza[0-9A-Za-z\-_]{35}',
    r'ya29\.[0-9A-Za-z\-_]+',
    r'sk-[A-Za-z0-9]{20,}',
    r'AKIA[0-9A-Z]{16}',
]

results: list[tuple[str, bool, str]] = []


def check(desc: str, passed: bool, evidence: str = "") -> None:
    results.append((desc, passed, evidence))


def run_checks() -> None:
    root = Path(".")

    for f in REQUIRED_FILES:
        check(f"File exists: {f}", (root / f).exists(), f)

    for f in FORBIDDEN_FILES:
        check(f"Forbidden file absent: {f}", not (root / f).exists(), f)

    readme = (root / "README.md").read_text(errors="ignore") if (root / "README.md").exists() else ""
    check("README contains 'Edward Haddad'", "Edward Haddad" in readme, "README.md")
    check("README contains '214083115'", "214083115" in readme, "README.md")
    check("README contains 'Donia Naser'", "Donia Naser" in readme, "README.md")
    check("README contains '212810493'", "212810493" in readme, "README.md")
    check("README contains Dec-POMDP tuple", "Dec-POMDP" in readme, "README.md")

    cfg_path = root / "config/config.json"
    if cfg_path.exists():
        cfg = json.loads(cfg_path.read_text())
        for key in ["grid_size", "max_moves", "num_games", "max_barriers", "scoring", "gmail"]:
            check(f"Config has '{key}'", key in cfg, "config/config.json")
        check("Config scoring.cop_win==20", cfg.get("scoring", {}).get("cop_win") == 20, "config/config.json")
        check("Config scoring.thief_win==10", cfg.get("scoring", {}).get("thief_win") == 10, "config/config.json")
    else:
        check("config/config.json parseable", False, "config/config.json")

    for f in REQUIRED_OUTPUTS:
        check(f"Output exists: {f}", (root / f).exists(), f)

    email_path = root / "outputs/email_report_body.json"
    if email_path.exists():
        try:
            body = json.loads(email_path.read_text())
            check("email_report_body.json is valid JSON", True, str(email_path))
            check("email body has 'sub_games'", "sub_games" in body, str(email_path))
            check("email body has 6 sub-games", len(body.get("sub_games", [])) == 6, str(email_path))
        except json.JSONDecodeError:
            check("email_report_body.json is valid JSON", False, str(email_path))

    internal_path = root / "reports/internal_game_report.json"
    if internal_path.exists():
        try:
            report = json.loads(internal_path.read_text())
            subs = report.get("sub_games", [])
            check("internal report has 6 sub-games", len(subs) == 6, str(internal_path))
            cop_total = sum(g.get("cop_score", 0) for g in subs)
            thief_total = sum(g.get("thief_score", 0) for g in subs)
            totals = report.get("totals", {})
            check("totals.cop matches sum", totals.get("cop") == cop_total, str(internal_path))
            check("totals.thief matches sum", totals.get("thief") == thief_total, str(internal_path))
        except json.JSONDecodeError:
            check("internal_game_report.json parseable", False, str(internal_path))

    for f in REQUIRED_FIGURES:
        check(f"Figure exists: {f}", (root / f).exists(), f)

    gi_path = root / ".gitignore"
    gi_content = gi_path.read_text() if gi_path.exists() else ""
    check("gitignore covers __pycache__", "__pycache__" in gi_content, ".gitignore")
    check("gitignore covers .pyc", "*.pyc" in gi_content or "*.py[cod]" in gi_content, ".gitignore")
    check("gitignore covers .venv", ".venv" in gi_content, ".gitignore")
    no_ds = not any(root.rglob(".DS_Store"))
    check("No .DS_Store files", no_ds, "repo root")

    all_py = [
        py for py in root.rglob("*.py")
        if ".venv" not in str(py) and "venv" not in str(py) and ".pytest_cache" not in str(py)
    ]
    secret_hits = []
    for py in all_py:
        try:
            text = py.read_text(errors="ignore")
        except Exception:
            continue
        for pat in FORBIDDEN_PATTERNS:
            if re.search(pat, text):
                secret_hits.append(str(py))
    check("No API key patterns in Python files", len(secret_hits) == 0, str(secret_hits) or "clean")

    for d in ["docs", "tests", "src/agents", "src/mcp_servers"]:
        check(f"Directory exists: {d}", (root / d).is_dir(), d)


def main() -> None:
    print("=" * 50)
    print("PROJECT VALIDATOR — AI2 HW6")
    print("=" * 50)
    run_checks()

    passed = sum(1 for _, ok, _ in results if ok)
    total = len(results)

    for desc, ok, evidence in results:
        status = "✅" if ok else "❌"
        print(f"  {status} {desc}")

    print("=" * 50)
    print(f"Results: {passed}/{total} checks passed")
    if passed == total:
        print("ALL CHECKS PASSED ✅")
        sys.exit(0)
    else:
        print(f"FAILED: {total - passed} check(s) did not pass ❌")
        sys.exit(1)


if __name__ == "__main__":
    main()
