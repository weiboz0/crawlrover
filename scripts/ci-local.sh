#!/usr/bin/env bash
# Authoritative gate: run before every merge. GitHub CI runs this same script.
set -euo pipefail
cd "$(dirname "$0")/.."

step() { echo; echo "==> $*"; }

step "Dependencies match uv.lock"
uv sync --locked
step "Lint"
uv run ruff check
step "Format"
uv run ruff format --check
step "Tests"
uv run pytest -q
step "Repository guard"
python3 -I scripts/guard.py

echo
echo "ci-local: OK"
