"""Tests for Gmail reporter (dry-run mode only — no credentials required)."""
import json
from pathlib import Path

import pytest

from src.gmail_reporter import send_report

SAMPLE_BODY = {
    "group_name": "Edward-Donia-HW6",
    "sub_games": [],
    "totals": {"cop": 0, "thief": 0},
}


def test_dry_run_writes_json(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    (tmp_path / "reports").mkdir()
    result = send_report(SAMPLE_BODY, "test@example.com", dry_run=True)
    assert result["status"] == "dry_run"
    assert Path("outputs/email_report_body.json").exists()


def test_dry_run_body_is_valid_json(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    (tmp_path / "reports").mkdir()
    send_report(SAMPLE_BODY, "test@example.com", dry_run=True)
    body = json.loads(Path("outputs/email_report_body.json").read_text())
    assert "group_name" in body


def test_dry_run_does_not_require_credentials(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("GOOGLE_CREDENTIALS_DIR", raising=False)
    (tmp_path / "outputs").mkdir()
    (tmp_path / "reports").mkdir()
    result = send_report(SAMPLE_BODY, "test@example.com", dry_run=True)
    assert result["status"] == "dry_run"


def test_dry_run_writes_gmail_report(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    (tmp_path / "outputs").mkdir()
    (tmp_path / "reports").mkdir()
    send_report(SAMPLE_BODY, "test@example.com", dry_run=True)
    assert Path("reports/gmail_report.md").exists()
    content = Path("reports/gmail_report.md").read_text()
    assert "DRY RUN" in content


def test_real_send_fails_without_credentials(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    monkeypatch.delenv("GOOGLE_CREDENTIALS_DIR", raising=False)
    (tmp_path / "outputs").mkdir()
    (tmp_path / "reports").mkdir()
    with pytest.raises(EnvironmentError, match="GOOGLE_CREDENTIALS_DIR"):
        send_report(SAMPLE_BODY, "test@example.com", dry_run=False, draft=False)
