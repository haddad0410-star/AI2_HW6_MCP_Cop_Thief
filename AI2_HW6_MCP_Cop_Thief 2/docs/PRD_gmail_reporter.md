# PRD — Gmail Reporter

## Default Mode: DRY RUN
- No credentials required.
- Writes `outputs/email_report_body.json` (JSON only, no free text).
- Writes `reports/gmail_report.md` with status.

## Draft Mode
`uv run python scripts/send_report_gmail.py --draft`
- Creates a Gmail draft.
- Requires GOOGLE_CREDENTIALS_DIR set to external credentials folder.

## Real Send Mode
`uv run python scripts/send_report_gmail.py --send`
- Sends to rmisegal+uoh26b@gmail.com.
- Subject: AI2 HW6 MCP Cop Thief Report — Edward Donia
- Body: JSON only.
- Requires GOOGLE_CREDENTIALS_DIR.

## Credentials
- credentials.json and token.json MUST live outside the project in GOOGLE_CREDENTIALS_DIR.
- Never committed to version control.
- .gitignore covers credentials.json, token.json, .env.

## OAuth Scopes
- https://www.googleapis.com/auth/gmail.modify
- https://www.googleapis.com/auth/calendar
