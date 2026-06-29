"""Tests for the orchestrator (integration-level)."""
import json
from pathlib import Path

import pytest

import src.config_loader as cfg
from src.orchestrator import run_sanity


@pytest.fixture(autouse=True)
def reset():
    cfg.reset_cache()
    yield
    cfg.reset_cache()


def test_run_sanity_2x2(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "config").mkdir()
    import shutil
    shutil.copy(
        str(Path(__file__).parent.parent / "config/config.json"),
        str(tmp_path / "config/config.json"),
    )
    (tmp_path / "outputs").mkdir()
    cfg.set_config_path("config/config.json")
    results = run_sanity((2, 2), "2x2", "outputs/sanity_2x2.json")
    assert len(results) == 1
    assert results[0].winner is not None


def test_run_sanity_3x3(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "config").mkdir()
    import shutil
    shutil.copy(
        str(Path(__file__).parent.parent / "config/config.json"),
        str(tmp_path / "config/config.json"),
    )
    (tmp_path / "outputs").mkdir()
    cfg.set_config_path("config/config.json")
    results = run_sanity((3, 3), "3x3", "outputs/sanity_3x3.json")
    assert len(results) == 1
    assert results[0].sub_game_id == 1


def test_sanity_output_is_json(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "config").mkdir()
    import shutil
    shutil.copy(
        str(Path(__file__).parent.parent / "config/config.json"),
        str(tmp_path / "config/config.json"),
    )
    (tmp_path / "outputs").mkdir()
    cfg.set_config_path("config/config.json")
    run_sanity((2, 2), "2x2", "outputs/sanity_2x2.json")
    data = json.loads(Path("outputs/sanity_2x2.json").read_text())
    assert "winner" in data
    assert "moves" in data
