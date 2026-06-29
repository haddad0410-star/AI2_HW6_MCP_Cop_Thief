#!/usr/bin/env bash
# Create a clean ZIP of the project excluding secrets, caches, and materials
set -e
ZIPNAME="AI2_HW6_MCP_Cop_Thief_READY.zip"
cd "$(dirname "$0")/.."
zip -r "../$ZIPNAME" . \
  --exclude "*.DS_Store" \
  --exclude "*/__pycache__/*" \
  --exclude "*/.pytest_cache/*" \
  --exclude "*/.ruff_cache/*" \
  --exclude "*.pyc" \
  --exclude "*/.venv/*" \
  --exclude "*/venv/*" \
  --exclude "*/.env" \
  --exclude "*/credentials.json" \
  --exclude "*/token.json" \
  --exclude "*/client_secret*.json" \
  --exclude "*/assignment_materials/*" \
  --exclude "*/__MACOSX/*" \
  --exclude "*.zip"
echo "Created: ../$ZIPNAME"
