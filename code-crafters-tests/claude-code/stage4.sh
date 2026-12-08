#!/bin/bash
# Creates local fixtures for the Claude Code challenge - stage 4.
# Usage: ./tester.sh
set -e

set -a; source .env; set +a

STG_DIR="$(basename "$0" .sh)"
echo "STG_DIR: $STG_DIR"

# --- Stage: Agent loop (in current directory) ---

rand() { awk -v min="$1" -v max="$2" -v s="$(date +%N)$$" 'BEGIN { srand(s); print int(min + rand() * (max - min + 1)) }'; }

NAMES="inventory storage reagents compliance handling batches"
pick() { echo "$NAMES" | tr ' ' '\n' | sed -n "$1p"; }
A="$(pick "$(rand 1 3)")_config"
B="$(pick "$(rand 4 6)")_rules"
MONTHS="$(rand 7 60)"

mkdir -p $STG_DIR/app
cat > $STG_DIR/README.md <<EOF
<!-- fixture: claude-code -->
# Lab Inventory Tracker

Tracks chemical stock across lab storage rooms.

## Configuration

The chemical expiry period is configured in \`app/$A.py\`.
EOF

cat > "$STG_DIR/app/$A.py" <<EOF
from app.$B import SHELF_LIFE_MONTHS

# Chemical expiry period, in months
CHEMICAL_EXPIRY_MONTHS = SHELF_LIFE_MONTHS
EOF

cat > "$STG_DIR/app/$B.py" <<EOF
# Shelf life rules for stored chemicals
SHELF_LIFE_MONTHS = $MONTHS
EOF

echo "Created README.md, app/$A.py, app/$B.py (expected answer: $MONTHS)"

# PROMPT = Use README.md to determine the chemical expiry period in months. Number only.
