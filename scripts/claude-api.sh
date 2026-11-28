#!/usr/bin/env bash
# Start Claude Code in this repo, billed to ANTHROPIC_API_KEY from .env.
set -euo pipefail
cd "$(dirname "$0")/.."
[ -f .env ] || { echo "missing .env" >&2; exit 1; }
set -a; . ./.env; set +a
[ -n "${ANTHROPIC_API_KEY:-}" ] || { echo ".env has no ANTHROPIC_API_KEY" >&2; exit 1; }
exec claude "$@"
