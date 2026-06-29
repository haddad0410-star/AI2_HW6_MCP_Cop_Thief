# Screenshots

The following screenshots must be captured manually. Do NOT fabricate them.

## Required Screenshots

### 1. local_full_game_run.png
**Command:**
```bash
uv run python scripts/run_full_game.py
```
Show terminal output including sub-game results and final totals.

### 2. mcp_servers.png
**Command:**
```bash
uv run python scripts/run_cop_mcp_server.py
uv run python scripts/run_thief_mcp_server.py
```
Show both server scripts printing their tool lists and port URLs.

### 3. report_json.png
**Command:**
```bash
cat outputs/email_report_body.json | python -m json.tool | head -50
```
Show the JSON email body in formatted output.

### 4. gmail_dry_run_or_sent.png
**Command:**
```bash
uv run python scripts/send_report_gmail.py
```
Show dry-run output (or real send if credentials available). Label clearly.

### 5. figures_generated.png
**Command:**
```bash
uv run python scripts/make_figures.py
ls -lh figures/*.png
```
Show figures being generated and the listing.

### 6. tests_passed.png
**Command:**
```bash
uv run pytest tests/ -v
```
Show all tests passing.

### 7. validator_passed.png
**Command:**
```bash
uv run python src/validator.py
```
Show "ALL CHECKS PASSED" message.

### 8. project_tree.png
**Command:**
```bash
find . -not -path "./.venv/*" -not -name "*.pyc" | sort | head -80
```
Show clean project tree.

## Status
All required screenshots were captured and saved in screenshots/*.png.

Files confirmed present:
- screenshots/local_full_game_run.png
- screenshots/mcp_servers.png
- screenshots/report_json.png
- screenshots/gmail_dry_run_or_sent.png
- screenshots/figures_generated.png
- screenshots/tests_passed.png
- screenshots/validator_passed.png
- screenshots/project_tree.png
