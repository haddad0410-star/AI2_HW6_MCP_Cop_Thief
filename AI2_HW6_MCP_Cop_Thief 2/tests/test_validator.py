"""Tests for the project validator logic."""
import json
from pathlib import Path

from src.validator import results as _results
from src.validator import run_checks


def test_validator_runs_without_crash():
    run_checks()
    assert len(_results) > 0


def test_no_forbidden_files():
    for fname in [".env", "credentials.json", "token.json"]:
        assert not Path(fname).exists(), f"Forbidden file present: {fname}"


def test_readme_exists():
    assert Path("README.md").exists()


def test_config_parseable():
    cfg_path = Path("config/config.json")
    assert cfg_path.exists()
    data = json.loads(cfg_path.read_text())
    assert "grid_size" in data
