"""
Send or draft the game report via Gmail API.

Usage:
    uv run python scripts/send_report_gmail.py            # DRY RUN (default)
    uv run python scripts/send_report_gmail.py --draft    # Create Gmail draft
    uv run python scripts/send_report_gmail.py --send     # REAL SEND (requires credentials)

Credentials must be in GOOGLE_CREDENTIALS_DIR (outside the project).
"""
import argparse
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent.parent))

import src.config_loader as cfg
from src.gmail_reporter import send_report

parser = argparse.ArgumentParser(description="Gmail reporter for AI2 HW6")
parser.add_argument("--send", action="store_true", help="Actually send the email")
parser.add_argument("--draft", action="store_true", help="Create a Gmail draft instead of sending")
args = parser.parse_args()

cfg.set_config_path("config/config.json")
config = cfg.load_config()
gmail_cfg = config["gmail"]
recipient = gmail_cfg["recipient"]

body_path = Path("outputs/email_report_body.json")
if not body_path.exists():
    print("outputs/email_report_body.json not found. Run the full game first:")
    print("  uv run python scripts/run_full_game.py")
    sys.exit(1)

body = json.loads(body_path.read_text())

dry_run = not (args.send or args.draft)
result = send_report(
    body=body,
    recipient=recipient,
    dry_run=dry_run,
    draft=args.draft,
)
print(f"Status: {result['status']}")
print(f"Body saved to: {result['body_path']}")
print("See reports/gmail_report.md for details.")
