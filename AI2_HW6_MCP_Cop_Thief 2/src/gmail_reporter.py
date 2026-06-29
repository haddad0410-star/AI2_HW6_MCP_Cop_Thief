"""
Gmail Reporter — dry-run by default.

Default mode: writes outputs/email_report_body.json and reports/gmail_report.md.
Real send: only if caller explicitly passes send=True AND credentials exist.

Credentials must live OUTSIDE the project in GOOGLE_CREDENTIALS_DIR.
Token is saved/loaded from the same external directory.
"""
from __future__ import annotations

import base64
import json
import os
from email.mime.text import MIMEText
from pathlib import Path
from typing import Any

_SCOPES = [
    "https://www.googleapis.com/auth/gmail.modify",
    "https://www.googleapis.com/auth/calendar",
]


def _load_credentials(creds_dir: str) -> Any:
    try:
        from google.auth.transport.requests import Request as GRequest
        from google.oauth2.credentials import Credentials
        from google_auth_oauthlib.flow import InstalledAppFlow
    except ImportError as e:
        raise RuntimeError("google-auth packages not installed") from e

    token_path = Path(creds_dir) / "token.json"
    creds_file = Path(creds_dir) / "credentials.json"

    creds = None
    if token_path.exists():
        creds = Credentials.from_authorized_user_file(str(token_path), _SCOPES)
    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            creds.refresh(GRequest())
        else:
            if not creds_file.exists():
                raise FileNotFoundError(
                    f"credentials.json not found in {creds_dir}.\n"
                    "Run OAuth flow first: place your credentials.json in GOOGLE_CREDENTIALS_DIR."
                )
            flow = InstalledAppFlow.from_client_secrets_file(str(creds_file), _SCOPES)
            creds = flow.run_local_server(port=0)
        with open(token_path, "w") as f:
            f.write(creds.to_json())
    return creds


def _build_message(recipient: str, subject: str, body_json: dict[str, Any]) -> dict[str, str]:
    body_text = json.dumps(body_json, indent=2)
    msg = MIMEText(body_text, "plain", "utf-8")
    msg["To"] = recipient
    msg["Subject"] = subject
    raw = base64.urlsafe_b64encode(msg.as_bytes()).decode()
    return {"raw": raw}


def send_report(
    body: dict[str, Any],
    recipient: str,
    subject: str = "AI2 HW6 MCP Cop Thief Report — Edward Donia",
    dry_run: bool = True,
    draft: bool = False,
) -> dict[str, Any]:
    Path("outputs").mkdir(exist_ok=True)
    Path("reports").mkdir(exist_ok=True)

    with open("outputs/email_report_body.json", "w") as f:
        json.dump(body, f, indent=2)

    report_lines = [
        "# Gmail Report\n\n",
        f"Recipient: {recipient}\n",
        f"Subject: {subject}\n",
        f"Mode: {'DRY RUN' if dry_run else ('DRAFT' if draft else 'REAL SEND')}\n",
        "Body: outputs/email_report_body.json\n",
    ]

    if dry_run:
        report_lines.append("\nStatus: DRY RUN — no email sent.\n")
        with open("reports/gmail_report.md", "w") as f:
            f.writelines(report_lines)
        return {"status": "dry_run", "body_path": "outputs/email_report_body.json"}

    creds_dir = os.environ.get("GOOGLE_CREDENTIALS_DIR", "")
    if not creds_dir:
        msg = "GOOGLE_CREDENTIALS_DIR env var not set. Cannot send email."
        report_lines.append(f"\nStatus: ERROR — {msg}\n")
        with open("reports/gmail_report.md", "w") as f:
            f.writelines(report_lines)
        raise OSError(msg)

    try:
        creds = _load_credentials(creds_dir)
        from googleapiclient.discovery import build as gbuild

        service = gbuild("gmail", "v1", credentials=creds)
        message = _build_message(recipient, subject, body)

        if draft:
            result = service.users().drafts().create(userId="me", body={"message": message}).execute()
            report_lines.append(f"\nStatus: DRAFT created — id={result.get('id')}\n")
            status = "draft"
        else:
            result = service.users().messages().send(userId="me", body=message).execute()
            report_lines.append(f"\nStatus: SENT — message id={result.get('id')}\n")
            status = "sent"
    except Exception as exc:
        report_lines.append(f"\nStatus: ERROR — {exc}\n")
        with open("reports/gmail_report.md", "w") as f:
            f.writelines(report_lines)
        raise

    with open("reports/gmail_report.md", "w") as f:
        f.writelines(report_lines)

    return {"status": status, "body_path": "outputs/email_report_body.json"}
