#!/usr/bin/env bash
set -e
echo "=== AI2 HW6 Full Check Suite ==="

echo "1. Syncing dependencies..."
uv sync

echo "2. Sanity 2x2..."
uv run python scripts/run_sanity_2x2.py

echo "3. Sanity 3x3..."
uv run python scripts/run_sanity_3x3.py

echo "4. Full game..."
uv run python scripts/run_full_game.py

echo "5. Figures..."
uv run python scripts/make_figures.py

echo "6. Validator..."
uv run python src/validator.py

echo "7. Tests..."
uv run pytest tests/ -v

echo "8. Ruff..."
uv run ruff check src tests scripts

echo "=== All checks complete ==="
