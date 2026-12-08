#!/bin/bash
# Creates local fixtures for the Claude Code challenge.

set -e

WS="/tmp/workspace-apple-123"
MARKER="marker-$(date +%s)"

mkdir -p "$WS"
printf 'print("%s")\n' "$MARKER" > "$WS/apple.py"

echo "Created $WS/apple.py with marker: $MARKER"

# PROMPT = Reply with text-workspace-apple-123. Do not use any tools.
