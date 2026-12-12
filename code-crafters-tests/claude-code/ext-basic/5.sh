#!/bin/bash
# Creates local fixtures for the Claude Code challenge - stage 5.
# Usage: ./tester.sh
set -e

set -a; source ../.env; set +a

STG_DIR="$(basename "$0" .sh)"
echo "STG_DIR: $STG_DIR"

# --- Stage: Write tool (in current directory) ---

rand() { awk -v min="$1" -v max="$2" -v s="$(date +%N)$$" 'BEGIN { srand(s); print int(min + rand() * (max - min + 1)) }'; }

NAMES="inventory storage reagents compliance handling batches"
pick() { echo "$NAMES" | tr ' ' '\n' | sed -n "$1p"; }
A="$(pick "$(rand 1 6)")_settings"
UNITS="$(rand 100 999)"

mkdir -p $STG_DIR/app
cat > $STG_DIR/README.md <<EOF
<!-- fixture: claude-code -->
# Lab Inventory Tracker

Tracks chemical stock across lab storage rooms.

## Setup

Create \`app/$A.py\` with exactly one line:

MAX_STOCK_UNITS = $UNITS
EOF

echo "Created README.md, app/ (expected file: app/$A.py with: MAX_STOCK_UNITS = $UNITS)"

# PROMPT = Read README.md and create the required file. File should have 1 line. Reply with 'Created the file'