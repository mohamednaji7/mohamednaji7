#!/bin/sh
# Creates local fixtures for the Claude Code challenge.
# Usage: ./claude-code-fixtures.sh
set -e

WS="/tmp/workspace-apple-123"
MARKER="marker-$(date +%s)"

mkdir -p "$WS"
printf 'print("%s")\n' "$MARKER" > "$WS/apple.py"

echo "Created $WS/apple.py"