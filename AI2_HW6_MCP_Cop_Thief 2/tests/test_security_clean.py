"""Security checks — ensure no secrets or bad files exist in the project."""
import re
from pathlib import Path

import pytest

ROOT = Path(".")

FORBIDDEN_FILES = [".env", "credentials.json", "token.json"]
FORBIDDEN_PATTERNS = [
    r"AIza[0-9A-Za-z\-_]{35}",
    r"ya29\.[0-9A-Za-z\-_]+",
    r"sk-[A-Za-z0-9]{20,}",
    r"AKIA[0-9A-Z]{16}",
]


def test_no_dot_env():
    assert not (ROOT / ".env").exists()


def test_no_credentials_json():
    assert not (ROOT / "credentials.json").exists()


def test_no_token_json():
    assert not (ROOT / "token.json").exists()


def test_gitignore_covers_pycache():
    gi = Path(".gitignore")
    assert gi.exists(), ".gitignore must exist"
    content = gi.read_text()
    assert "__pycache__" in content, ".gitignore must cover __pycache__"
    assert "*.pyc" in content or "*.py[cod]" in content, ".gitignore must cover .pyc files"
    assert ".venv" in content, ".gitignore must cover .venv"


def test_gitignore_covers_secrets():
    gi = Path(".gitignore")
    content = gi.read_text()
    assert ".env" in content
    assert "credentials.json" in content
    assert "token.json" in content


def test_no_ds_store():
    ds = list(ROOT.rglob(".DS_Store"))
    assert len(ds) == 0, f".DS_Store found: {ds}"


def test_no_api_keys_in_python():
    hits = []
    for py in ROOT.rglob("*.py"):
        if ".venv" in str(py) or "venv" in str(py) or ".pytest_cache" in str(py):
            continue
        try:
            text = py.read_text(errors="ignore")
        except Exception:
            continue
        for pat in FORBIDDEN_PATTERNS:
            if re.search(pat, text):
                hits.append(str(py))
    assert len(hits) == 0, f"API key patterns found in: {hits}"


def test_no_api_keys_in_config():
    for cfg_file in ROOT.glob("config/*.json"):
        text = cfg_file.read_text(errors="ignore")
        for pat in FORBIDDEN_PATTERNS:
            assert not re.search(pat, text), f"API key pattern in {cfg_file}"


@pytest.mark.parametrize("max_lines,file_path", [
    (150, "src/models.py"),
    (150, "src/models_results.py"),
    (150, "src/game_engine.py"),
    (150, "src/orchestrator.py"),
    (150, "src/gmail_reporter.py"),
    (150, "src/natural_language.py"),
])
def test_file_length_limit(max_lines, file_path):
    p = Path(file_path)
    if not p.exists():
        pytest.skip(f"{file_path} does not exist")
    non_empty_non_comment = [
        ln for ln in p.read_text().splitlines()
        if ln.strip()
        and not ln.strip().startswith("#")
        and not ln.strip().startswith('"""')
        and ln.strip() != '"""'
    ]
    count = len(non_empty_non_comment)
    assert count <= max_lines, (
        f"{file_path} has {count} non-empty non-comment lines (limit {max_lines})"
    )
