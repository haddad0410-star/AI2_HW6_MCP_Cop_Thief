"""Tests for report generation and JSON structure."""
import json
from pathlib import Path

import pytest

import src.config_loader as cfg
from src.agents.cop_agent import CopAgent
from src.agents.thief_agent import ThiefAgent
from src.game_engine import run_full_game
from src.report_builder import build_email_body, build_full_report, save_reports


@pytest.fixture(autouse=True)
def reset():
    cfg.reset_cache()
    yield
    cfg.reset_cache()


@pytest.fixture
def full_report():
    cop = CopAgent(seed=42)
    thief = ThiefAgent(seed=43)
    config = cfg.load_config()
    results = run_full_game(cop, thief, config)
    return build_full_report(results, config)


def test_report_has_six_subgames(full_report):
    assert len(full_report.sub_games) == 6


def test_totals_match_subgames(full_report):
    cop_total = sum(g.cop_score for g in full_report.sub_games)
    thief_total = sum(g.thief_score for g in full_report.sub_games)
    assert full_report.cop_total == cop_total
    assert full_report.thief_total == thief_total


def test_report_to_dict_has_required_keys(full_report):
    d = full_report.to_dict()
    for key in ["group_name", "students", "sub_games", "totals", "evidence"]:
        assert key in d


def test_email_body_is_valid_json(full_report):
    body = build_email_body(full_report)
    serialized = json.dumps(body)
    parsed = json.loads(serialized)
    assert "sub_games" in parsed


def test_email_body_no_turns_detail(full_report):
    body = build_email_body(full_report)
    for sg in body["sub_games"]:
        assert "turns" not in sg


def test_email_body_has_six_subgames(full_report):
    body = build_email_body(full_report)
    assert len(body["sub_games"]) == 6


def test_save_reports_creates_files(tmp_path, monkeypatch, full_report):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "reports").mkdir()
    (tmp_path / "outputs").mkdir()
    paths = save_reports(full_report)
    for p in paths.values():
        assert Path(p).exists()


def test_internal_report_totals_consistent(full_report):
    d = full_report.to_dict()
    subs = d["sub_games"]
    cop_sum = sum(s["cop_score"] for s in subs)
    thief_sum = sum(s["thief_score"] for s in subs)
    assert d["totals"]["cop"] == cop_sum
    assert d["totals"]["thief"] == thief_sum


def test_subgame_result_fields(full_report):
    for sg in full_report.sub_games:
        d = sg.to_dict()
        for key in ["sub_game_id", "grid_size", "winner", "moves", "capture",
                    "cop_score", "thief_score", "initial_positions", "final_positions",
                    "barriers", "turns"]:
            assert key in d, f"Missing key: {key}"
