"""Tests for config loading and required fields."""
from pathlib import Path

import pytest

import src.config_loader as cfg


@pytest.fixture(autouse=True)
def reset():
    cfg.reset_cache()
    yield
    cfg.reset_cache()


def test_config_exists():
    assert Path("config/config.json").exists()


def test_required_fields():
    c = cfg.load_config()
    for field in ["grid_size", "max_moves", "num_games", "max_barriers", "scoring", "gmail"]:
        assert field in c, f"Missing field: {field}"


def test_scoring_values():
    s = cfg.get_scoring()
    assert s["cop_win"] == 20
    assert s["thief_win"] == 10
    assert s["cop_loss"] == 5
    assert s["thief_loss"] == 5


def test_grid_size_from_config():
    rows, cols = cfg.get_grid_size()
    assert rows == 5
    assert cols == 5


def test_num_games():
    assert cfg.get("num_games") == 6


def test_max_moves():
    assert cfg.get("max_moves") == 25


def test_gmail_config():
    g = cfg.get_gmail_config()
    assert "recipient" in g
    assert g["dry_run"] is True


def test_students_field():
    c = cfg.load_config()
    students = c.get("students", [])
    assert len(students) == 2
    names = [s["name"] for s in students]
    assert "Edward Haddad" in names
    assert "Donia Naser" in names


def test_no_hardcoded_grid_in_logic():
    grid_py = Path("src/grid.py").read_text()
    assert "5, 5" not in grid_py
    assert "[5, 5]" not in grid_py


def test_cache():
    c1 = cfg.load_config()
    c2 = cfg.load_config()
    assert c1 is c2
